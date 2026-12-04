-- Rodar uma vez no Supabase: SQL Editor → New query → colar → Run
create table if not exists public.buscas (
  id text primary key,
  data jsonb not null,
  criado timestamptz not null default now()
);
alter table public.buscas enable row level security;
create policy "ler estatisticas" on public.buscas for select using (true);
create policy "registrar busca" on public.buscas for insert with check (true);
create policy "atualizar busca" on public.buscas for update using (true) with check (true);
create policy "zerar (administrador)" on public.buscas for delete using (lower(auth.jwt()->>'email') = lower('thalesdmp@gmail.com'));

-- Permissões da API (necessárias em projetos novos)
grant usage on schema public to anon, authenticated;
grant select, insert, update, delete on public.buscas to anon, authenticated;
