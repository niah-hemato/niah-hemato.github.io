-- NIAH: estatísticas só para o administrador + registro de encaminhamentos e desfechos
-- Rodar uma vez no Supabase: SQL Editor → New query → colar tudo → Run

-- 1) Buscas: só o administrador lê; o site grava por uma função
drop policy if exists "ler estatisticas" on public.buscas;
drop policy if exists "registrar busca" on public.buscas;
drop policy if exists "atualizar busca" on public.buscas;
drop policy if exists "admin le buscas" on public.buscas;
create policy "admin le buscas" on public.buscas for select using (lower(auth.jwt()->>'email') = 'thalesdmp@gmail.com');
revoke insert, update on public.buscas from anon, authenticated;

create or replace function public.registrar_busca(p_id text, p_data jsonb) returns void
language sql security definer set search_path = public as $$
  insert into buscas(id, data) values (p_id, p_data)
  on conflict (id) do update set data = buscas.data || excluded.data;
$$;
grant execute on function public.registrar_busca(text, jsonb) to anon, authenticated;

-- 2) Encaminhamentos (médico, CRM e centro que encaminha; nenhum dado do paciente)
create table if not exists public.encaminhamentos (
  codigo text primary key,
  criado timestamptz not null default now(),
  estudo_id text, estudo text, centro_destino text,
  medico_nome text, medico_crm text, centro_origem text,
  desfecho text, motivo text, desfecho_em timestamptz
);
alter table public.encaminhamentos enable row level security;
drop policy if exists "admin le encaminhamentos" on public.encaminhamentos;
drop policy if exists "admin apaga encaminhamentos" on public.encaminhamentos;
create policy "admin le encaminhamentos" on public.encaminhamentos for select using (lower(auth.jwt()->>'email') = 'thalesdmp@gmail.com');
create policy "admin apaga encaminhamentos" on public.encaminhamentos for delete using (lower(auth.jwt()->>'email') = 'thalesdmp@gmail.com');
revoke insert, update on public.encaminhamentos from anon, authenticated;
grant select, delete on public.encaminhamentos to authenticated;

create or replace function public.registrar_encaminhamento(p_codigo text, p_estudo_id text, p_estudo text, p_centro_destino text,
  p_medico_nome text, p_medico_crm text, p_centro_origem text) returns void
language sql security definer set search_path = public as $$
  insert into encaminhamentos(codigo, estudo_id, estudo, centro_destino, medico_nome, medico_crm, centro_origem)
  values (left(p_codigo,20), left(p_estudo_id,80), left(p_estudo,300), left(p_centro_destino,200),
          left(p_medico_nome,150), left(p_medico_crm,30), left(p_centro_origem,200))
  on conflict (codigo) do nothing;
$$;
grant execute on function public.registrar_encaminhamento(text,text,text,text,text,text,text) to anon, authenticated;

-- O centro de pesquisa vê só o estudo e o centro do código que recebeu, e registra o desfecho
create or replace function public.consultar_encaminhamento(p_codigo text)
returns table(estudo text, centro_destino text, desfecho text)
language sql security definer set search_path = public as $$
  select estudo, centro_destino, desfecho from encaminhamentos where codigo = p_codigo;
$$;
grant execute on function public.consultar_encaminhamento(text) to anon, authenticated;

create or replace function public.registrar_desfecho(p_codigo text, p_desfecho text, p_motivo text) returns boolean
language plpgsql security definer set search_path = public as $$
begin
  if p_desfecho not in ('incluido','avaliacao','nao_elegivel','sem_contato','recusou') then return false; end if;
  update encaminhamentos set desfecho = p_desfecho, motivo = nullif(left(coalesce(p_motivo,''),500),''), desfecho_em = now()
   where codigo = p_codigo;
  return found;
end $$;
grant execute on function public.registrar_desfecho(text,text,text) to anon, authenticated;
