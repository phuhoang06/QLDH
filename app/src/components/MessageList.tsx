import type { Message } from '../lib/api'

export function MessageList({ messages }: { messages: Message[] }) {
  if (messages.length === 0) return <p>Chưa có tin nào.</p>
  return (
    <ul aria-label="Danh sách chung">
      {messages.map((m) => (
        <li key={m.id}>
          <strong>{m.ctv?.zalo_name ?? 'Không rõ'}</strong>{' '}
          <time dateTime={m.sent_at}>{new Date(m.sent_at).toLocaleString('vi-VN')}</time>
          <div>{m.kind === 'text' ? m.body : `[${m.kind}]`}</div>
        </li>
      ))}
    </ul>
  )
}
