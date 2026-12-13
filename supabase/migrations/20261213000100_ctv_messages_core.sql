-- ctv-messages: lược đồ lõi, quy tắc truy cập và realtime. Chỉ tiến tới.

create table public.app_owner (
  user_id uuid primary key references auth.users (id) on delete cascade
);

create table public.ctv (
  id bigint generated always as identity primary key,
  zalo_id text not null unique,
  zalo_name text not null
);

create table public.zalo_group (
  id bigint generated always as identity primary key,
  name text not null unique,
  zalo_id text not null unique,
  caught_up_until timestamptz
);

create table public.message (
  id bigint generated always as identity primary key,
  dedupe_key text not null unique,
  zalo_message_id text not null,
  ctv_id bigint not null references public.ctv (id),
  group_id bigint not null references public.zalo_group (id),
  kind text not null default 'text'
    check (kind in ('text', 'image', 'file', 'voice', 'video', 'sticker', 'other')),
  body text not null default '',
  image_path text,
  sent_at timestamptz not null,
  received_at timestamptz not null default now()
);
create index message_ctv_sent_idx on public.message (ctv_id, sent_at);

create table public.reader_status (
  id smallint primary key default 1 check (id = 1),
  last_success_at timestamptz,
  last_error text,
  session_state text not null default 'need_qr' check (session_state in ('ok', 'need_qr'))
);
insert into public.reader_status (id) values (1);

create table public.zalo_login_request (
  id bigint generated always as identity primary key,
  qr_image text not null,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);
-- Tối đa một yêu cầu tại một lúc.
create unique index zalo_login_request_single on public.zalo_login_request ((true));

create view public.ctv_latest with (security_invoker = true) as
select distinct on (m.ctv_id)
  m.ctv_id,
  c.zalo_name,
  m.body as last_body,
  m.kind as last_kind,
  m.sent_at as last_sent_at
from public.message m
join public.ctv c on c.id = m.ctv_id
order by m.ctv_id, m.sent_at desc, m.id desc;

-- Quy tắc truy cập theo hàng: chỉ chủ shop được đọc, không ai ghi từ app.
alter table public.app_owner enable row level security;
alter table public.ctv enable row level security;
alter table public.zalo_group enable row level security;
alter table public.message enable row level security;
alter table public.reader_status enable row level security;
alter table public.zalo_login_request enable row level security;

create function public.is_owner() returns boolean
language sql stable security definer set search_path = public as $$
  select exists (select 1 from public.app_owner where user_id = auth.uid());
$$;

create policy owner_select on public.app_owner for select to authenticated
  using (user_id = auth.uid());
create policy owner_select on public.ctv for select to authenticated using (public.is_owner());
create policy owner_select on public.zalo_group for select to authenticated using (public.is_owner());
create policy owner_select on public.message for select to authenticated using (public.is_owner());
create policy owner_select on public.reader_status for select to authenticated using (public.is_owner());
create policy owner_select on public.zalo_login_request for select to authenticated using (public.is_owner());

revoke all on all tables in schema public from anon;
revoke insert, update, delete on all tables in schema public from authenticated;

alter publication supabase_realtime add table public.message, public.reader_status, public.zalo_login_request;
