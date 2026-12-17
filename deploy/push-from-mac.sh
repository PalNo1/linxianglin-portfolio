#!/bin/zsh
# 在 Mac 上运行：zsh deploy/push-from-mac.sh <轻量服务器公网IP>
set -euo pipefail
IP="${1:-}"
if [[ -z "$IP" ]]; then
  echo "用法：zsh deploy/push-from-mac.sh <公网IP>"
  exit 1
fi
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
rsync -av --progress --delete \
  --exclude '.git/' \
  --exclude 'deploy/' \
  --exclude 'tools/' \
  --exclude 'media/720/' \
  --exclude '内容营销-林向林简历.pdf' \
  --exclude '林向林-新媒体作品集.pdf' \
  --exclude '林向林-新媒体作品集（可编辑）.pptx' \
  --exclude '面试讲稿.pdf' \
  "$ROOT/" "root@${IP}:/var/www/linxianglin/"
echo "文件已同步。登录服务器后执行：certbot --nginx -d linxianglin.asia -d www.linxianglin.asia --redirect"
