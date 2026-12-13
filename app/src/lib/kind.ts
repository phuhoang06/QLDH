const LABELS: Record<string, string> = {
  image: 'Ảnh',
  file: 'Tệp',
  voice: 'Tin thoại',
  video: 'Video',
  sticker: 'Hình dán',
  other: 'Tin khác',
}

/** Nhãn tiếng Việt của Loại tin (2.6). */
export const kindLabel = (kind: string): string => LABELS[kind] ?? LABELS.other
