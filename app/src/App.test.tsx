import { act, render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { App } from './App'
import type { Api, CtvLatest, LoginRequest, Msg, Table } from './lib/api'

function fakeApi(over: Partial<Api> & { session?: boolean } = {}) {
  const listeners: Record<string, Array<() => void>> = {}
  const api: Api = {
    hasSession: async () => over.session ?? true,
    signIn: async () => {},
    signOut: async () => {},
    listCtv: async () => [],
    listMessages: async () => [],
    getStatus: async () => ({ last_success_at: null, session_state: 'ok' }),
    getLoginRequest: async () => null,
    onChange: (t: Table, cb) => { (listeners[t] ??= []).push(cb); return () => {} },
    ...over,
  }
  return { api, fire: (t: Table) => act(async () => listeners[t]?.forEach((cb) => cb())) }
}

const ctv = (id: number, name: string, body: string, at: string): CtvLatest =>
  ({ ctv_id: id, zalo_name: name, last_body: body, last_kind: 'text', last_sent_at: at })

test('Given chưa đăng nhập, When mở ứng dụng, Then chỉ thấy màn hình đăng nhập (4.1)', async () => {
  const listCtv = vi.fn(async () => [])
  const { api } = fakeApi({ session: false, listCtv })
  render(<App api={api} />)
  expect(await screen.findByRole('heading', { name: 'Đăng nhập' })).toBeInTheDocument()
  expect(listCtv).not.toHaveBeenCalled()
})

test('Given hai ctv, When mở màn hình chính, Then liệt kê theo thứ tự API trả và hiện tên (2.1, 2.7)', async () => {
  const { api } = fakeApi({ listCtv: async () => [ctv(2, 'Bình', 'hàng về', '2026-12-13T02:00:00Z'), ctv(1, 'An', 'cũ', '2026-12-12T02:00:00Z')] })
  render(<App api={api} />)
  const buttons = await screen.findAllByRole('button', { name: /Bình|An/ })
  expect(buttons[0]).toHaveTextContent('Bình')
  expect(buttons[0]).toHaveTextContent('hàng về')
})

test('Given ctv được chọn, When có tin, Then hiện tin kèm nhóm và nhãn Loại tin (2.2, 2.5, 2.6)', async () => {
  const msgs: Msg[] = [
    { id: 1, kind: 'text', body: 'chào', sent_at: '2026-12-13T01:00:00Z', zalo_group: { name: 'Nhóm A' } },
    { id: 2, kind: 'file', body: '', sent_at: '2026-12-13T02:00:00Z', zalo_group: { name: 'Nhóm A' } },
  ]
  const { api } = fakeApi({ listCtv: async () => [ctv(1, 'An', 'x', '2026-12-13T02:00:00Z')], listMessages: async () => msgs })
  render(<App api={api} />)
  await userEvent.click(await screen.findByRole('button', { name: /An/ }))
  expect(await screen.findByText('chào')).toBeInTheDocument()
  expect(screen.getByText('Tệp')).toBeInTheDocument()
  expect(screen.getAllByText(/Nhóm A/)).toHaveLength(2)
})

test('Given luồng đang mở, When có tin mới qua realtime, Then tin hiện không tải lại (2.4)', async () => {
  let msgs: Msg[] = []
  const { api, fire } = fakeApi({ listCtv: async () => [ctv(1, 'An', 'x', '2026-12-13T02:00:00Z')], listMessages: async () => msgs })
  render(<App api={api} />)
  await userEvent.click(await screen.findByRole('button', { name: /An/ }))
  msgs = [{ id: 1, kind: 'text', body: 'tin mới', sent_at: '2026-12-13T03:00:00Z', zalo_group: null }]
  await fire('message')
  expect(await screen.findByText('tin mới')).toBeInTheDocument()
})

test('Given yêu cầu đăng nhập Zalo, When hiện rồi bị xoá, Then thông báo hiện mã QR rồi đóng (5.7, 5.10)', async () => {
  let req: LoginRequest | null = { id: 1, qr_image: 'QUJD' }
  const { api, fire } = fakeApi({ getLoginRequest: async () => req })
  render(<App api={api} />)
  expect(await screen.findByAltText('Mã QR đăng nhập Zalo')).toHaveAttribute('src', 'data:image/png;base64,QUJD')
  req = null
  await fire('zalo_login_request')
  await waitFor(() => expect(screen.queryByAltText('Mã QR đăng nhập Zalo')).toBeNull())
})
