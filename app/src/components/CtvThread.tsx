import { kindLabel } from '../lib/kind'
import type { Msg } from '../lib/api'

/** Luồng ctv: tin cũ nhất ở trên, mới nhất ở dưới (2.2); mỗi tin kèm giờ gửi và nhóm (2.5). */
export function CtvThread({ name, messages, onBack }: { name: string; messages: Msg[]; onBack: () => void }) {
  return (
    <section>
      <button onClick={onBack}>← Quay lại</button>
      <h2>{name}</h2>
      <ol>
        {messages.map((m) => (
          <li key={m.id}>
            <p>{m.kind === 'text' ? m.body : kindLabel(m.kind)}</p>
            <small>
              {new Date(m.sent_at).toLocaleString('vi-VN')}
              {m.zalo_group ? ` · ${m.zalo_group.name}` : ''}
            </small>
          </li>
        ))}
      </ol>
    </section>
  )
}
