-- Toegepast op GEO op 2026-12-06 (migratie website_mmm_datasets_bewerkingen).
alter table public.website_mmm_datasets add column if not exists bewerkingen text;
comment on column public.website_mmm_datasets.bewerkingen is 'Wat er met de data is gedaan voor het opslaan (gekozen kolommen, opgevulde gaten, kanaaltoewijzing), in gewone taal.';
