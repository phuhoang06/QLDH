import { useState } from 'react'

export function LoginForm({ onSubmit }: { onSubmit: (email: string, password: string) => Promise<void> }) {
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')
  return (
    <form onSubmit={async (e) => {
      e.preventDefault()
      setError('')
      try { await onSubmit(email, password) } catch (err) { setError((err as Error).message) }
    }}>
      <h1>Đăng nhập</h1>
      <label>Email <input type="email" value={email} onChange={(e) => setEmail(e.target.value)} required /></label>
      <label>Mật khẩu <input type="password" value={password} onChange={(e) => setPassword(e.target.value)} required /></label>
      <button type="submit">Đăng nhập</button>
      {error && <p role="alert">{error}</p>}
    </form>
  )
}
