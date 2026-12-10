import { useCallback, useEffect, useState } from 'react'
import { LoginNotice } from './components/LoginNotice'
import { MessageList } from './components/MessageList'
import type { Api, LoginRequest, Message } from './lib/api'

export function App({ api }: { api: Api }) {
  const [messages, setMessages] = useState<Message[]>([])
  const [login, setLogin] = useState<LoginRequest | null>(null)
  const [error, setError] = useState<string | null>(null)

  const refreshLogin = useCallback(() => {
    api.getLoginRequest().then(setLogin, (e: Error) => setError(e.message))
  }, [api])

  useEffect(() => {
    api.listMessages().then(setMessages, (e: Error) => setError(e.message))
    refreshLogin()
    return api.onLoginRequestChange(refreshLogin)
  }, [api, refreshLogin])

  return (
    <main>
      <h1>Tin nhắn ctv</h1>
      {error && <p role="status">Lỗi: {error}</p>}
      {login && <LoginNotice request={login} />}
      <MessageList messages={messages} />
    </main>
  )
}
