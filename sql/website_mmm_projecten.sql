-- MMM-projecten per klant (Supabase-project GEO). WEBSITE-project, hoort niet bij ORBIT.
-- Toegepast als migratie "website_mmm_projecten". Alleen de service role (en de Supabase-connector)
-- gebruikt dit; anon en authenticated hebben geen toegang.

create table if not exists public.website_mmm_projecten (
  id uuid primary key default gen_random_uuid(),
  slug text not null unique,
  klant text not null,
  omschrijving text,
  soort_data text not null check (soort_data in ('fictief', 'demo', 'echt', 'onbekend')),
  stappen_klaar int not null default 0,
  laatste_stap int not null default 14,
  volgende_stap int,
  aangemaakt_op timestamptz not null default now(),
  bijgewerkt_op timestamptz not null default now()
);
comment on table public.website_mmm_projecten is
  'MMM: één project (model) per klant. Lokaal staat het in mmm-projecten/<slug>/. Samenvattingen hangen via website_mmm_datasets.project_id aan dit project. WEBSITE-project, hoort niet bij ORBIT.';
alter table public.website_mmm_projecten enable row level security;

alter table public.website_mmm_datasets
  add column if not exists project_id uuid references public.website_mmm_projecten(id) on delete cascade;
create unique index if not exists website_mmm_datasets_project_idx on public.website_mmm_datasets (project_id);

-- Status per stap: akkoord / overgeslagen / geblokkeerd komen uit de poorten van /mmm-starten
-- (projecten.py vertaalt passed/skipped/blocked). Runs: soort eindmodel of holdout; CV-folds blijven lokaal.
alter table public.website_mmm_stappen drop constraint if exists website_mmm_stappen_status_check;
alter table public.website_mmm_stappen add constraint website_mmm_stappen_status_check
  check (status in ('open', 'bezig', 'klaar', 'akkoord', 'overgeslagen', 'geblokkeerd'));

-- Opslaan: één bundel (gemaakt door lib/mmm_ai/projecten.py sql-opslaan) in één keer.
create or replace function public.website_mmm_opslaan(b jsonb) returns jsonb
language plpgsql set search_path = public as $$
declare
  pid uuid; did uuid; rid uuid; r jsonb; k jsonb; n_runs int := 0;
begin
  insert into website_mmm_projecten (slug, klant, omschrijving, soort_data, stappen_klaar, laatste_stap, volgende_stap)
  values (b->'project'->>'slug', b->'project'->>'klant', b->'project'->>'omschrijving',
          coalesce(b->'project'->>'soort_data', 'onbekend'),
          coalesce((b->'project'->>'stappen_klaar')::int, 0), coalesce((b->'project'->>'laatste_stap')::int, 14),
          (b->'project'->>'volgende_stap')::int)
  on conflict (slug) do update set klant = excluded.klant, omschrijving = excluded.omschrijving,
    soort_data = excluded.soort_data, stappen_klaar = excluded.stappen_klaar,
    laatste_stap = excluded.laatste_stap, volgende_stap = excluded.volgende_stap, bijgewerkt_op = now()
  returning id into pid;

  select id into did from website_mmm_datasets where project_id = pid;
  if did is null then
    insert into website_mmm_datasets (naam, bedrijf, granulariteit, bron_bestand, project_id)
    values (b->'dataset'->>'naam', b->'dataset'->>'bedrijf', coalesce(b->'dataset'->>'granulariteit', 'weekly'),
            b->'dataset'->>'bron_bestand', pid)
    returning id into did;
  else
    update website_mmm_datasets set naam = b->'dataset'->>'naam', bedrijf = b->'dataset'->>'bedrijf',
      granulariteit = coalesce(b->'dataset'->>'granulariteit', granulariteit),
      bron_bestand = b->'dataset'->>'bron_bestand'
    where id = did;
  end if;

  delete from website_mmm_stappen where dataset_id = did
    and stap not in (select x->>'stap' from jsonb_array_elements(coalesce(b->'stappen', '[]')) x);
  insert into website_mmm_stappen (dataset_id, stap, status, notitie, bijgewerkt_op)
  select did, x->>'stap', x->>'status', x->>'notitie', coalesce((x->>'bijgewerkt_op')::timestamptz, now())
  from jsonb_array_elements(coalesce(b->'stappen', '[]')) x
  on conflict (dataset_id, stap) do update set status = excluded.status, notitie = excluded.notitie,
    bijgewerkt_op = excluded.bijgewerkt_op;

  if b ? 'spec' and b->'spec' <> '{}'::jsonb and not exists (
       select 1 from website_mmm_specs s where s.dataset_id = did and s.spec = b->'spec'
         and s.aangemaakt_op = (select max(aangemaakt_op) from website_mmm_specs where dataset_id = did)) then
    insert into website_mmm_specs (dataset_id, spec) values (did, b->'spec');
  end if;

  for r in select * from jsonb_array_elements(coalesce(b->'runs', '[]')) loop
    insert into website_mmm_runs (dataset_id, run_id, soort, framework, oordeel, resultaten, diagnostiek)
    values (did, r->>'run_id', coalesce(r->>'soort', 'eindmodel'), coalesce(r->>'framework', 'onbekend'),
            r->>'oordeel', coalesce(r->'resultaten', '{}'), r->'diagnostiek')
    on conflict (dataset_id, run_id) do update set soort = excluded.soort, framework = excluded.framework,
      oordeel = excluded.oordeel, resultaten = excluded.resultaten, diagnostiek = excluded.diagnostiek
    returning id into rid;
    delete from website_mmm_kanaalresultaten where run_uuid = rid;
    for k in select * from jsonb_array_elements(coalesce(r->'kanalen', '[]')) loop
      insert into website_mmm_kanaalresultaten (run_uuid, kanaal, besteding, aandeel_gem, roas_gem, roas_p05,
        roas_p95, mroas_gem, mroas_p05, mroas_p95)
      values (rid, k->>'kanaal', (k->>'besteding')::float8, (k->>'aandeel_gem')::float8, (k->>'roas_gem')::float8,
        (k->>'roas_p05')::float8, (k->>'roas_p95')::float8, (k->>'mroas_gem')::float8,
        (k->>'mroas_p05')::float8, (k->>'mroas_p95')::float8);
    end loop;
    n_runs := n_runs + 1;
  end loop;

  return jsonb_build_object('project', b->'project'->>'slug', 'stappen', jsonb_array_length(coalesce(b->'stappen', '[]')),
                            'runs', n_runs);
end $$;

-- Overzicht voor de start van een sessie.
create or replace function public.website_mmm_overzicht()
returns table (slug text, klant text, soort_data text, stappen_klaar int, laatste_stap int, volgende_stap int,
               aantal_runs bigint, bijgewerkt_op timestamptz)
language sql stable set search_path = public as $$
  select p.slug, p.klant, p.soort_data, p.stappen_klaar, p.laatste_stap, p.volgende_stap,
         (select count(*) from website_mmm_runs r join website_mmm_datasets d on d.id = r.dataset_id
          where d.project_id = p.id),
         p.bijgewerkt_op
  from website_mmm_projecten p order by p.bijgewerkt_op desc
$$;

-- Ophalen: de bundel die lib/mmm_ai/projecten.py herstel weer uitpakt.
create or replace function public.website_mmm_ophalen(p_slug text) returns jsonb
language sql stable set search_path = public as $$
  select jsonb_build_object(
    'project', to_jsonb(p) - 'id',
    'spec', (select s.spec from website_mmm_specs s where s.dataset_id = d.id order by s.aangemaakt_op desc limit 1),
    'stappen', coalesce((select jsonb_agg(jsonb_build_object('stap', st.stap, 'status', st.status,
                 'notitie', st.notitie, 'bijgewerkt_op', st.bijgewerkt_op) order by st.stap::int)
               from website_mmm_stappen st where st.dataset_id = d.id), '[]'),
    'runs', coalesce((select jsonb_agg(jsonb_build_object('run_id', r.run_id, 'soort', r.soort,
                 'framework', r.framework, 'oordeel', r.oordeel, 'resultaten', r.resultaten,
                 'diagnostiek', r.diagnostiek) order by r.aangemaakt_op)
               from website_mmm_runs r where r.dataset_id = d.id), '[]'))
  from website_mmm_projecten p left join website_mmm_datasets d on d.project_id = p.id
  where p.slug = p_slug
$$;

revoke all on function public.website_mmm_opslaan(jsonb) from public, anon, authenticated;
revoke all on function public.website_mmm_overzicht() from public, anon, authenticated;
revoke all on function public.website_mmm_ophalen(text) from public, anon, authenticated;
