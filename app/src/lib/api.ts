import type { SupabaseClient } from '@supabase/supabase-js'

export type MessageKind = 'text' | 'image' | 'other'

export interface Message {
  id: string
  ctv_id: string
  kind: MessageKind
  body: string
  image_path: string | null
  sent_at: string
  ctv: { zalo_name: string } | null
  zalo_group: { name: string } | null
}

export interface LoginRequest {
  id: string
  qr_image: string
}

/** Hợp đồng giữa giao diện và dữ liệu; kiểm thử thay bằng bản giả ở biên này. */
export interface Api {
  listMessages(): Promise<Message[]>
  getLoginRequest(): Promise<LoginRequest | null>
  /** Gọi `cb` mỗi khi Yêu cầu đăng nhập Zalo được tạo, đổi hoặc xoá (5.5, 5.6). */
  onLoginRequestChange(cb: () => void): () => void
}

function must<T>(res: { data: T | null; error: { message: string } | null }): T {
  if (res.error) throw new Error(res.error.message) // không nuốt lỗi
  return res.data as T
}

export function createSupabaseApi(client: SupabaseClient): Api {
  return {
    async listMessages() {
      return must(
        await client
          .from('message')
          .select('id,ctv_id,kind,body,image_path,sent_at,ctv(zalo_name),zalo_group(name)')
          .order('sent_at', { ascending: true })
          .overrideTypes<Message[]>(),
      )
    },
    async getLoginRequest() {
      const rows = must(
        await client
          .from('zalo_login_request')
          .select('id,qr_image')
          .limit(1)
          .overrideTypes<LoginRequest[]>(),
      )
      return rows[0] ?? null
    },
    onLoginRequestChange(cb) {
      const channel = client
        .channel('zalo_login_request')
        .on('postgres_changes', { event: '*', schema: 'public', table: 'zalo_login_request' }, cb)
        .subscribe()
      return () => {
        void client.removeChannel(channel)
      }
    },
  }
}
