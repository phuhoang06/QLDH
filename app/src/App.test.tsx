import { act, render, screen } from '@testing-library/react'
import { App } from './App'
import type { Api, LoginRequest, Message } from './lib/api'

function fakeApi(over: Partial<{ messages: Message[]; login: LoginRequest | null }> = {}) {
  const state = { messages: over.messages ?? [], login: over.login ?? null }
  let notify: () => void = () => {}
  const api: Api = {
    listMessages: async () => state.messages,
    getLoginRequest: async () => state.login,
    onLoginRequestChange: (cb) => {
      notify = cb
      return () => {}
    },
  }
  return { api, state, change: () => act(async () => notify()) }
}

const msg = (id: string, body: string): Message => ({
  id,
  ctv_id: 'c1',
  kind: 'text',
  body,
  image_path: null,
  sent_at: '2026-12-10T03:00:00Z',
  ctv: { zalo_name: 'An' },
  zalo_group: { name: 'Nhóm A' },
})

test('Given có tin chữ, When mở màn hình, Then thấy nội dung và tên ctv (1.1)', async () => {
  const { api } = fakeApi({ messages: [msg('1', 'lấy 2 áo')] })
  render(<App api={api} />)
  expect(await screen.findByText('lấy 2 áo')).toBeInTheDocument()
  expect(screen.getByText('An')).toBeInTheDocument()
})

test('Given có Yêu cầu đăng nhập, When mở màn hình, Then Thông báo đăng nhập hiện đúng Mã QR (5.7)', async () => {
  const { api } = fakeApi({ login: { id: 'l1', qr_image: 'QUJD' } })
  render(<App api={api} />)
  const img = await screen.findByAltText('Mã QR đăng nhập Zalo')
  expect(img).toHaveAttribute('src', 'data:image/png;base64,QUJD')
})

test('Given Mã QR đổi, When realtime báo, Then hiện mã mới không cần tải lại (5.5)', async () => {
  const { api, state, change } = fakeApi({ login: { id: 'l1', qr_image: 'QUJD' } })
  render(<App api={api} />)
  await screen.findByAltText('Mã QR đăng nhập Zalo')
  state.login = { id: 'l1', qr_image: 'WFla' }
  await change()
  expect(screen.getByAltText('Mã QR đăng nhập Zalo')).toHaveAttribute(
    'src',
    'data:image/png;base64,WFla',
  )
})

test('Given Yêu cầu đăng nhập bị xoá, When realtime báo, Then Thông báo đóng (5.6)', async () => {
  const { api, state, change } = fakeApi({ login: { id: 'l1', qr_image: 'QUJD' } })
  render(<App api={api} />)
  await screen.findByRole('alert')
  state.login = null
  await change()
  expect(screen.queryByRole('alert')).not.toBeInTheDocument()
})

test('Given API lỗi, When mở màn hình, Then hiện lỗi, không nuốt', async () => {
  const api: Api = {
    listMessages: async () => {
      throw new Error('401')
    },
    getLoginRequest: async () => null,
    onLoginRequestChange: () => () => {},
  }
  render(<App api={api} />)
  expect(await screen.findByText(/Lỗi: 401/)).toBeInTheDocument()
})
