-- mmm-ai: optional Supabase storage for MMM project summaries.
-- /mmm-setup applies this file once to the user's own Supabase project (as a migration).
-- It is idempotent: running it again changes nothing. Only tables and functions named mmm_*.
--
-- What is stored per project: the client, the progress per step, the spec and, per run, the
-- checks and the results per channel. Raw data and model files (model.nc) stay local.
-- Row level security is on and no policy is added: only the service role (and the Supabase
-- connector in Claude) can read or write. The functions are not callable by anon/authenticated.

create table if not exists public.mmm_projecten (
  id uuid primary key default gen_random_uuid(),
  slug text not null unique,
  klant text not null,
  omschrijving text,
  soort_data text not null default 'onbekend' check (soort_data in ('fictief', 'demo', 'echt', 'onbekend')),
  bron_bestand text,
  stappen_klaar int not null default 0,
  laatste_stap int not null default 14,
  volgende_stap int,
  aangemaakt_op timestamptz not null default now(),
  bijgewerkt_op timestamptz not null default now()
);
comment on table public.mmm_projecten is 'mmm-ai: één MMM-project (model) per klant; lokaal in mmm-projecten/<slug>/.';

create table if not exists public.mmm_stappen (
  project_id uuid not null references public.mmm_projecten(id) on delete cascade,
  stap int not null check (stap between 0 and 14),
  status text not null check (status in ('akkoord', 'overgeslagen', 'geblokkeerd')),
  notitie text,
  bijgewerkt_op timestamptz not null default now(),
  primary key (project_id, stap)
);
comment on table public.mmm_stappen is 'mmm-ai: de poorten van /mmm-starten per project (akkoord, overgeslagen, geblokkeerd).';

create table if not exists public.mmm_specs (
  id uuid primary key default gen_random_uuid(),
  project_id uuid not null references public.mmm_projecten(id) on delete cascade,
  spec jsonb not null,
  aangemaakt_op timestamptz not null default now()
);
create index if not exists mmm_specs_project_idx on public.mmm_specs (project_id, aangemaakt_op desc);
comment on table public.mmm_specs is 'mmm-ai: elke versie van spec.yaml (de afspraken) per project.';

create table if not exists public.mmm_runs (
  id uuid primary key default gen_random_uuid(),
  project_id uuid not null references public.mmm_projecten(id) on delete cascade,
  run_id text not null,
  soort text not null default 'eindmodel' check (soort in ('eindmodel', 'holdout', 'andere')),
  framework text not null default 'onbekend',
  oordeel text,
  resultaten jsonb not null default '{}',
  diagnostiek jsonb,
  aangemaakt_op timestamptz not null default now(),
  unique (project_id, run_id)
);
comment on table public.mmm_runs is 'mmm-ai: samenvatting per doorgerekend model (geen reeksen, geen model.nc).';

create table if not exists public.mmm_kanaalresultaten (
  run_uuid uuid not null references public.mmm_runs(id) on delete cascade,
  kanaal text not null,
  besteding float8,
  aandeel_gem float8,
  roas_gem float8, roas_p05 float8, roas_p95 float8,
  mroas_gem float8, mroas_p05 float8, mroas_p95 float8,
  primary key (run_uuid, kanaal)
);
comment on table public.mmm_kanaalresultaten is 'mmm-ai: per run en kanaal de besteding, het aandeel en het rendement met 90%-interval.';

alter table public.mmm_projecten enable row level security;
alter table public.mmm_stappen enable row level security;
alter table public.mmm_specs enable row level security;
alter table public.mmm_runs enable row level security;
alter table public.mmm_kanaalresultaten enable row level security;

-- Opslaan: één bundel (lib/mmm_ai/projecten.py sql-opslaan) in één keer.
create or replace function public.mmm_opslaan(b jsonb) returns jsonb
language plpgsql set search_path = public as $$
declare
  pid uuid; rid uuid; r jsonb; k jsonb; n_runs int := 0;
begin
  insert into mmm_projecten (slug, klant, omschrijving, soort_data, bron_bestand, stappen_klaar, laatste_stap,
                             volgende_stap)
  values (b->'project'->>'slug', b->'project'->>'klant', b->'project'->>'omschrijving',
          coalesce(b->'project'->>'soort_data', 'onbekend'), b->'project'->>'bron_bestand',
          coalesce((b->'project'->>'stappen_klaar')::int, 0), coalesce((b->'project'->>'laatste_stap')::int, 14),
          (b->'project'->>'volgende_stap')::int)
  on conflict (slug) do update set klant = excluded.klant, omschrijving = excluded.omschrijving,
    soort_data = excluded.soort_data, bron_bestand = coalesce(excluded.bron_bestand, mmm_projecten.bron_bestand),
    stappen_klaar = excluded.stappen_klaar, laatste_stap = excluded.laatste_stap,
    volgende_stap = excluded.volgende_stap, bijgewerkt_op = now()
  returning id into pid;

  delete from mmm_stappen where project_id = pid
    and stap not in (select (x->>'stap')::int from jsonb_array_elements(coalesce(b->'stappen', '[]')) x);
  insert into mmm_stappen (project_id, stap, status, notitie, bijgewerkt_op)
  select pid, (x->>'stap')::int, x->>'status', x->>'notitie', coalesce((x->>'bijgewerkt_op')::timestamptz, now())
  from jsonb_array_elements(coalesce(b->'stappen', '[]')) x
  on conflict (project_id, stap) do update set status = excluded.status, notitie = excluded.notitie,
    bijgewerkt_op = excluded.bijgewerkt_op;

  if b ? 'spec' and b->'spec' <> '{}'::jsonb and coalesce((
       select s.spec from mmm_specs s where s.project_id = pid order by s.aangemaakt_op desc limit 1), 'null')
       <> b->'spec' then
    insert into mmm_specs (project_id, spec) values (pid, b->'spec');
  end if;

  for r in select * from jsonb_array_elements(coalesce(b->'runs', '[]')) loop
    insert into mmm_runs (project_id, run_id, soort, framework, oordeel, resultaten, diagnostiek)
    values (pid, r->>'run_id', coalesce(r->>'soort', 'eindmodel'), coalesce(r->>'framework', 'onbekend'),
            r->>'oordeel', coalesce(r->'resultaten', '{}'), r->'diagnostiek')
    on conflict (project_id, run_id) do update set soort = excluded.soort, framework = excluded.framework,
      oordeel = excluded.oordeel, resultaten = excluded.resultaten, diagnostiek = excluded.diagnostiek
    returning id into rid;
    delete from mmm_kanaalresultaten where run_uuid = rid;
    for k in select * from jsonb_array_elements(coalesce(r->'kanalen', '[]')) loop
      insert into mmm_kanaalresultaten (run_uuid, kanaal, besteding, aandeel_gem, roas_gem, roas_p05, roas_p95,
                                        mroas_gem, mroas_p05, mroas_p95)
      values (rid, k->>'kanaal', (k->>'besteding')::float8, (k->>'aandeel_gem')::float8,
              (k->>'roas_gem')::float8, (k->>'roas_p05')::float8, (k->>'roas_p95')::float8,
              (k->>'mroas_gem')::float8, (k->>'mroas_p05')::float8, (k->>'mroas_p95')::float8);
    end loop;
    n_runs := n_runs + 1;
  end loop;

  return jsonb_build_object('project', b->'project'->>'slug',
                            'stappen', jsonb_array_length(coalesce(b->'stappen', '[]')), 'runs', n_runs);
end $$;

-- Overzicht voor de start van een sessie.
create or replace function public.mmm_overzicht()
returns table (slug text, klant text, soort_data text, stappen_klaar int, laatste_stap int, volgende_stap int,
               aantal_runs bigint, bijgewerkt_op timestamptz)
language sql stable set search_path = public as $$
  select p.slug, p.klant, p.soort_data, p.stappen_klaar, p.laatste_stap, p.volgende_stap,
         (select count(*) from mmm_runs r where r.project_id = p.id), p.bijgewerkt_op
  from mmm_projecten p order by p.bijgewerkt_op desc
$$;

-- Ophalen: de bundel die lib/mmm_ai/projecten.py herstel weer uitpakt.
create or replace function public.mmm_ophalen(p_slug text) returns jsonb
language sql stable set search_path = public as $$
  select jsonb_build_object(
    'project', to_jsonb(p) - 'id',
    'spec', (select s.spec from mmm_specs s where s.project_id = p.id order by s.aangemaakt_op desc limit 1),
    'stappen', coalesce((select jsonb_agg(jsonb_build_object('stap', st.stap, 'status', st.status,
                 'notitie', st.notitie, 'bijgewerkt_op', st.bijgewerkt_op) order by st.stap)
               from mmm_stappen st where st.project_id = p.id), '[]'),
    'runs', coalesce((select jsonb_agg(jsonb_build_object('run_id', r.run_id, 'soort', r.soort,
                 'framework', r.framework, 'oordeel', r.oordeel, 'resultaten', r.resultaten,
                 'diagnostiek', r.diagnostiek,
                 'kanalen', coalesce((select jsonb_agg(to_jsonb(k) - 'run_uuid' order by k.kanaal)
                                      from mmm_kanaalresultaten k where k.run_uuid = r.id), '[]'))
                 order by r.aangemaakt_op)
               from mmm_runs r where r.project_id = p.id), '[]'))
  from mmm_projecten p
  where p.slug = p_slug
$$;

revoke all on function public.mmm_opslaan(jsonb) from public, anon, authenticated;
revoke all on function public.mmm_overzicht() from public, anon, authenticated;
revoke all on function public.mmm_ophalen(text) from public, anon, authenticated;
