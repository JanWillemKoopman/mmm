-- MMM-tabellen. Sjabloon: website_mmm_ wordt het voorvoegsel (bijvoorbeeld mmm_ of website_mmm_).
-- Render met: .venv-mmm/bin/python -I scripts/supabase_sql.py --prefix mmm_
--
-- Toegang: alleen via de service role (je eigen sleutel in SUPABASE_SERVICE_KEY). Rijbeveiliging (RLS) staat aan en er zijn
-- bewust geen policies, zodat anon en ingelogde gebruikers van andere apps in hetzelfde project hier niets kunnen lezen.

create table if not exists public.website_mmm_datasets (
  id uuid primary key default gen_random_uuid(),
  naam text not null,
  bedrijf text,
  granulariteit text not null default 'weekly',
  bron_bestand text,
  aangemaakt_op timestamptz not null default now()
);
comment on table public.website_mmm_datasets is 'MMM: een dataset (bijvoorbeeld de weekdata van een bedrijf). De waarden staan in website_mmm_datapunten.';

create table if not exists public.website_mmm_datapunten (
  dataset_id uuid not null references public.website_mmm_datasets(id) on delete cascade,
  periode date not null,
  kolom text not null,
  waarde double precision,
  primary key (dataset_id, periode, kolom)
);
comment on table public.website_mmm_datapunten is 'MMM: de waarden van een dataset in lang formaat (periode, kolom, waarde). Zo past elke kolomindeling zonder tabelwijziging.';

create table if not exists public.website_mmm_specs (
  id uuid primary key default gen_random_uuid(),
  dataset_id uuid not null references public.website_mmm_datasets(id) on delete cascade,
  spec jsonb not null,
  aangemaakt_op timestamptz not null default now()
);
comment on table public.website_mmm_specs is 'MMM: de spec (kanalen, controles, doel) die bij een dataset hoort, per versie.';
create index if not exists website_mmm_specs_dataset_idx on public.website_mmm_specs(dataset_id);

create table if not exists public.website_mmm_runs (
  id uuid primary key default gen_random_uuid(),
  dataset_id uuid not null references public.website_mmm_datasets(id) on delete cascade,
  run_id text not null,
  soort text not null default 'eindmodel' check (soort in ('eindmodel','holdout','cv_fold','andere')),
  framework text not null,
  oordeel text,
  resultaten jsonb not null,
  diagnostiek jsonb,
  aangemaakt_op timestamptz not null default now(),
  unique (dataset_id, run_id)
);
comment on table public.website_mmm_runs is 'MMM: een modelrun. resultaten = results.json, diagnostiek = diagnostics.json. Modelbestanden (.nc) staan hier niet in.';
create index if not exists website_mmm_runs_dataset_idx on public.website_mmm_runs(dataset_id);

create table if not exists public.website_mmm_kanaalresultaten (
  run_uuid uuid not null references public.website_mmm_runs(id) on delete cascade,
  kanaal text not null,
  besteding double precision,
  aandeel_gem double precision,
  roas_gem double precision,
  roas_p05 double precision,
  roas_p95 double precision,
  mroas_gem double precision,
  mroas_p05 double precision,
  mroas_p95 double precision,
  primary key (run_uuid, kanaal)
);
comment on table public.website_mmm_kanaalresultaten is 'MMM: samenvatting per kanaal en run, met het 90%-interval (p05 tot p95) van de ROAS.';

create table if not exists public.website_mmm_budgetplannen (
  id uuid primary key default gen_random_uuid(),
  run_uuid uuid not null references public.website_mmm_runs(id) on delete cascade,
  plan jsonb not null,
  aangemaakt_op timestamptz not null default now()
);
comment on table public.website_mmm_budgetplannen is 'MMM: budgetscenario''s (scenarios.json) bij een run.';
create index if not exists website_mmm_budgetplannen_run_idx on public.website_mmm_budgetplannen(run_uuid);

create table if not exists public.website_mmm_rapporten (
  id uuid primary key default gen_random_uuid(),
  run_uuid uuid not null references public.website_mmm_runs(id) on delete cascade,
  soort text not null,
  inhoud text not null,
  aangemaakt_op timestamptz not null default now()
);
comment on table public.website_mmm_rapporten is 'MMM: opgeslagen rapporten (bijvoorbeeld soort rapport_nl = het Nederlandse HTML-rapport, experimentplan = roadmap.json).';
create index if not exists website_mmm_rapporten_run_idx on public.website_mmm_rapporten(run_uuid);

create table if not exists public.website_mmm_stappen (
  id uuid primary key default gen_random_uuid(),
  dataset_id uuid not null references public.website_mmm_datasets(id) on delete cascade,
  stap text not null,
  status text not null default 'open' check (status in ('open','bezig','klaar','akkoord')),
  notitie text,
  bijgewerkt_op timestamptz not null default now(),
  unique (dataset_id, stap)
);
comment on table public.website_mmm_stappen is 'MMM: voortgang per stap van /mmm-run, zodat een nieuwe sessie weet waar je was gebleven.';

alter table public.website_mmm_datasets enable row level security;
alter table public.website_mmm_datapunten enable row level security;
alter table public.website_mmm_specs enable row level security;
alter table public.website_mmm_runs enable row level security;
alter table public.website_mmm_kanaalresultaten enable row level security;
alter table public.website_mmm_budgetplannen enable row level security;
alter table public.website_mmm_rapporten enable row level security;
alter table public.website_mmm_stappen enable row level security;

revoke all on table public.website_mmm_datasets, public.website_mmm_datapunten, public.website_mmm_specs, public.website_mmm_runs,
  public.website_mmm_kanaalresultaten, public.website_mmm_budgetplannen, public.website_mmm_rapporten, public.website_mmm_stappen
  from anon, authenticated;
