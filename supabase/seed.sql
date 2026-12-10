-- CHỈ DÙNG KHI PHÁT TRIỂN CỤC BỘ (chạy bởi `supabase start` / `db reset`, không bao giờ
-- được `db push` lên bản thật). Mở quyền đọc cho khoá công khai để chạy thử trước T3.
-- T3 gỡ tệp này và thay bằng quy tắc truy cập của chủ shop trong migration.
grant select on public.ctv, public.zalo_group, public.message,
  public.reader_status, public.zalo_login_request to anon;

create policy dev_read on public.ctv for select to anon using (true);
create policy dev_read on public.zalo_group for select to anon using (true);
create policy dev_read on public.message for select to anon using (true);
create policy dev_read on public.reader_status for select to anon using (true);
create policy dev_read on public.zalo_login_request for select to anon using (true);
