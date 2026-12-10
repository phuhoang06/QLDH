import type { LoginRequest } from '../lib/api'

/** Thông báo đăng nhập: hiện Mã QR của Yêu cầu đăng nhập Zalo (5.7). */
export function LoginNotice({ request }: { request: LoginRequest }) {
  return (
    <section role="alert" aria-label="Thông báo đăng nhập">
      <h2>Cần đăng nhập Zalo</h2>
      <p>Mở Zalo trên điện thoại và quét mã này.</p>
      <img alt="Mã QR đăng nhập Zalo" src={`data:image/png;base64,${request.qr_image}`} />
    </section>
  )
}
