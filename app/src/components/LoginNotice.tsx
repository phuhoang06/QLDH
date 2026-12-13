import type { LoginRequest } from '../lib/api'

/** Thông báo đăng nhập Zalo: hiện khi có yêu cầu, đóng khi yêu cầu bị xoá (5.7, 5.9, 5.10). */
export function LoginNotice({ request }: { request: LoginRequest | null }) {
  if (!request) return null
  return (
    <aside role="alert">
      <p>Cần đăng nhập Zalo: mở Zalo trên điện thoại và quét mã QR này.</p>
      <img alt="Mã QR đăng nhập Zalo" src={`data:image/png;base64,${request.qr_image}`} />
    </aside>
  )
}
