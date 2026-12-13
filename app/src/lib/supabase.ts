import { createClient } from '@supabase/supabase-js'

// Chỉ dùng khoá công khai; khoá dịch vụ không bao giờ vào gói ứng dụng (Q-SEC-2).
export const supabase = createClient(
  import.meta.env.VITE_SUPABASE_URL ?? 'http://127.0.0.1:54321',
  import.meta.env.VITE_SUPABASE_ANON_KEY ?? 'anon',
)
