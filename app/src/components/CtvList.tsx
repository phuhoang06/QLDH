import { kindLabel } from '../lib/kind'
import type { CtvLatest } from '../lib/api'

export function CtvList({ items, onSelect }: { items: CtvLatest[]; onSelect: (c: CtvLatest) => void }) {
  if (items.length === 0) return <p>Chưa có tin nào.</p>
  return (
    <ul>
      {items.map((c) => (
        <li key={c.ctv_id}>
          <button onClick={() => onSelect(c)}>
            <strong>{c.zalo_name}</strong>
            <span>{c.last_kind === 'text' ? c.last_body : kindLabel(c.last_kind)}</span>
            <time>{new Date(c.last_sent_at).toLocaleString('vi-VN')}</time>
          </button>
        </li>
      ))}
    </ul>
  )
}
