-- ctv-messages T1: lược đồ lõi. Chỉ tiến tới; sai thì viết migration mới.

create table public.ctv (
  id uuid primary key default gen_random_uuid(),
  zalo_id text not null unique,
  zalo_name text not null,
  created_at timestamptz not null default now()
);

create table public.zalo_group (
  id uuid primary key default gen_random_uuid(),
  name text not null unique,
  zalo_id text,
  created_at timestamptz not null default now()
);

create table public.message (
  id uuid primary key default gen_random_uuid(),
  dedupe_key text not null unique,
  ctv_id uuid not null references public.ctv (id),
  group_id uuid not null references public.zalo_group (id),
  kind text not null check (kind in ('text', 'image', 'other')),
  body text not null default '',
  image_path text,
  sent_at timestamptz not null,
  received_at timestamptz not null default now()
);

create index message_ctv_sent_idx on public.message (ctv_id, sent_at);
create index message_sent_idx on public.message (sent_at desc);

-- Một hàng duy nhất (id luôn là true).
create table public.reader_status (
  id boolean primary key default true check (id),
  last_success_at timestamptz,
  last_error text,
  session_state text not null default 'need_qr' check (session_state in ('ok', 'need_qr')),
  updated_at timestamptz not null default now()
);

create table public.zalo_login_request (
  id uuid primary key default gen_random_uuid(),
  qr_image text not null,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

-- Tối đa một Yêu cầu đăng nhập Zalo tại một lúc.
create unique index zalo_login_request_single on public.zalo_login_request ((true));

-- Mặc định từ chối mọi người; chỉ khoá dịch vụ (bỏ qua RLS) ghi được.
-- Quy tắc đọc cho chủ shop thêm ở migration của T3.
alter table public.ctv enable row level security;
alter table public.zalo_group enable row level security;
alter table public.message enable row level security;
alter table public.reader_status enable row level security;
alter table public.zalo_login_request enable row level security;

revoke all on public.ctv, public.zalo_group, public.message,
  public.reader_status, public.zalo_login_request from anon, authenticated;

-- Tin mới và Mã QR đổi đến màn hình qua kênh realtime (2.4, 5.5).
alter publication supabase_realtime add table
  public.message, public.zalo_login_request, public.reader_status;
