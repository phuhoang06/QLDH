import { useCallback, useEffect, useState } from 'react'
import { api as defaultApi, type Api, type CtvLatest, type LoginRequest, type Msg, type ReaderStatus } from './lib/api'
import { CtvList } from './components/CtvList'
import { CtvThread } from './components/CtvThread'
import { LoginForm } from './components/LoginForm'
import { LoginNotice } from './components/LoginNotice'

export function App({ api = defaultApi }: { api?: Api }) {
  const [authed, setAuthed] = useState<boolean | null>(null)
  useEffect(() => { void api.hasSession().then(setAuthed) }, [api])

  // 4.1: chưa đăng nhập thì chỉ có màn hình đăng nhập.
  if (authed === null) return null
  if (!authed) {
    return <LoginForm onSubmit={async (e, p) => { await api.signIn(e, p); setAuthed(true) }} />
  }
  return <Home api={api} onSignOut={async () => { await api.signOut(); setAuthed(false) }} />
}

function Home({ api, onSignOut }: { api: Api; onSignOut: () => void }) {
  const [ctvs, setCtvs] = useState<CtvLatest[]>([])
  const [status, setStatus] = useState<ReaderStatus | null>(null)
  const [request, setRequest] = useState<LoginRequest | null>(null)
  const [selected, setSelected] = useState<CtvLatest | null>(null)
  const [messages, setMessages] = useState<Msg[]>([])
  const [error, setError] = useState('')

  const fail = (e: unknown) => setError((e as Error).message)
  const loadCtvs = useCallback(() => api.listCtv().then(setCtvs).catch(fail), [api])
  const loadStatus = useCallback(() => api.getStatus().then(setStatus).catch(fail), [api])
  const loadRequest = useCallback(() => api.getLoginRequest().then(setRequest).catch(fail), [api])
  const loadMessages = useCallback(
    () => (selected ? api.listMessages(selected.ctv_id).then(setMessages).catch(fail) : Promise.resolve()),
    [api, selected],
  )

  useEffect(() => {
    void loadCtvs(); void loadStatus(); void loadRequest()
    const offs = [
      api.onChange('message', () => { void loadCtvs() }),
      api.onChange('reader_status', () => { void loadStatus() }),
      api.onChange('zalo_login_request', () => { void loadRequest() }),
    ]
    return () => offs.forEach((off) => off())
  }, [api, loadCtvs, loadStatus, loadRequest])

  useEffect(() => {
    void loadMessages()
    if (!selected) return
    return api.onChange('message', () => { void loadMessages() }) // 2.4: tin mới tự thêm
  }, [api, selected, loadMessages])

  return (
    <main>
      <header>
        <h1>QLDH</h1>
        <small>
          Cập nhật gần nhất: {status?.last_success_at ? new Date(status.last_success_at).toLocaleString('vi-VN') : 'chưa có'}
        </small>
        <button onClick={onSignOut}>Đăng xuất</button>
      </header>
      {error && <p role="alert">{error}</p>}
      <LoginNotice request={request} />
      {selected ? (
        <CtvThread name={selected.zalo_name} messages={messages} onBack={() => { setSelected(null); setMessages([]) }} />
      ) : (
        <CtvList items={ctvs} onSelect={setSelected} />
      )}
    </main>
  )
}
