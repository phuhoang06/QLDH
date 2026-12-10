#!/usr/bin/env bash
# Migration đã gộp vào nhánh gốc không được sửa, xoá hay đổi tên (Q-MNT-2, C2).
# Dùng: scripts/check-migrations-immutable.sh [nhánh gốc, mặc định origin/main]
set -euo pipefail
BASE="${1:-origin/main}"
cd "$(dirname "$0")/.."
bad="$(git diff --name-status --no-renames "$BASE"...HEAD -- supabase/migrations | grep -v '^A' || true)"
if [ -n "$bad" ]; then
  echo "::error::Migration đã gộp bị sửa hoặc xoá; hãy viết migration mới để sửa:"
  echo "$bad"
  exit 1
fi
echo "Không có migration đã gộp nào bị sửa."
