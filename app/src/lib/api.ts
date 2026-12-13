import { supabase } from './supabase'

export interface CtvLatest { ctv_id: number; zalo_name: string; last_body: string; last_kind: string; last_sent_at: string }
export interface Msg { id: number; kind: string; body: string; sent_at: string; zalo_group: { name: string } | null }
export interface ReaderStatus { last_success_at: string | null; session_state: 'ok' | 'need_qr' }
export interface LoginRequest { id: number; qr_image: string }
export type Table = 'message' | 'reader_status' | 'zalo_login_request'

export interface Api {
  hasSession(): Promise<boolean>
  signIn(email: string, password: string): Promise<void>
  signOut(): Promise<void>
  listCtv(): Promise<CtvLatest[]>
  listMessages(ctvId: number): Promise<Msg[]>
  getStatus(): Promise<ReaderStatus | null>
  getLoginRequest(): Promise<LoginRequest | null>
  /** Đăng ký nhận thay đổi realtime; trả hàm huỷ. */
  onChange(table: Table, cb: () => void): () => void
}

// Lỗi của Supabase giữ nguyên, không nuốt (design §4).
function check<T>(r: { data: T | null; error: { message: string } | null }): T {
  if (r.error) throw new Error(r.error.message)
  return r.data as T
}

export const api: Api = {
  async hasSession() {
    return (await supabase.auth.getSession()).data.session !== null
  },
  async signIn(email, password) {
    const { error } = await supabase.auth.signInWithPassword({ email, password })
    if (error) throw new Error(error.message)
  },
  async signOut() {
    await supabase.auth.signOut()
  },
  async listCtv() {
    return check(await supabase.from('ctv_latest').select('*').order('last_sent_at', { ascending: false })) ?? []
  },
  async listMessages(ctvId) {
    const r = await supabase.from('message').select('id,kind,body,sent_at,zalo_group(name)')
      .eq('ctv_id', ctvId).order('sent_at', { ascending: true })
    return (check(r) ?? []) as unknown as Msg[]
  },
  async getStatus() {
    return check(await supabase.from('reader_status').select('last_success_at,session_state').maybeSingle())
  },
  async getLoginRequest() {
    return check(await supabase.from('zalo_login_request').select('id,qr_image').maybeSingle())
  },
  onChange(table, cb) {
    const ch = supabase.channel(`rt-${table}-${Math.random()}`)
      .on('postgres_changes', { event: '*', schema: 'public', table }, () => cb())
      .subscribe()
    return () => { void supabase.removeChannel(ch) }
  },
}
