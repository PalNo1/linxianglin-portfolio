#!/bin/bash
# 在腾讯云轻量服务器上以 root 运行。先放通控制台防火墙的 80 和 443，并完成域名 A 记录。
set -euo pipefail

if [ "$(id -u)" -ne 0 ]; then
  echo "请用 root 运行：sudo bash setup-lighthouse.sh"
  exit 1
fi

if command -v apt-get >/dev/null 2>&1; then
  apt-get update
  apt-get install -y nginx certbot python3-certbot-nginx dnsutils
elif command -v dnf >/dev/null 2>&1; then
  dnf install -y nginx certbot python3-certbot-nginx bind-utils
elif command -v yum >/dev/null 2>&1; then
  yum install -y epel-release || true
  yum install -y nginx certbot python3-certbot-nginx bind-utils
else
  echo "认不出这台机器的包管理器，停止。"
  exit 1
fi

install -d -m 755 /var/www/linxianglin
install -m 644 "$(dirname "$0")/nginx-linxianglin.conf" /etc/nginx/conf.d/linxianglin.conf
rm -f /etc/nginx/sites-enabled/default /etc/nginx/conf.d/default.conf
nginx -t
systemctl enable nginx
systemctl restart nginx

if command -v firewall-cmd >/dev/null 2>&1; then
  firewall-cmd --permanent --add-service=http || true
  firewall-cmd --permanent --add-service=https || true
  firewall-cmd --reload || true
fi
if command -v ufw >/dev/null 2>&1; then
  ufw allow 80/tcp || true
  ufw allow 443/tcp || true
fi

echo "Nginx 已监听 80。站点目录：/var/www/linxianglin"
echo "请先把页面文件同步进这个目录，再确认 dig linxianglin.asia 指向本机公网 IP。"

PUB=$(curl -fsS --max-time 8 https://ipv4.ip.sb || true)
RESOLVED=$(dig +short linxianglin.asia A @119.29.29.29 | head -n 1 || true)
echo "本机公网 IP：${PUB:-未知}"
echo "域名当前解析：${RESOLVED:-还没有 A 记录}"

if [ -n "$PUB" ] && [ "$PUB" = "$RESOLVED" ] && [ -f /var/www/linxianglin/index.html ]; then
  certbot --nginx -d linxianglin.asia -d www.linxianglin.asia --non-interactive --agree-tos --register-unsafely-without-email --redirect
  echo "证书已安装。打开 https://linxianglin.asia"
else
  echo "证书先不申请。解析指向本机并且 index.html 就位后，再执行："
  echo "certbot --nginx -d linxianglin.asia -d www.linxianglin.asia --redirect"
fi
