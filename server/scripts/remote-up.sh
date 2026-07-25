#!/bin/sh
set -e
cd /opt/ddz
if [ ! -f .env ]; then
  cat > .env <<EOF
JWT_SECRET=$(head -c 32 /dev/urandom | od -An -tx1 | tr -d ' \n')
POSTGRES_PASSWORD=$(head -c 16 /dev/urandom | od -An -tx1 | tr -d ' \n')
DATABASE_URL=postgresql://ddz:CHANGE_ME@postgres:5432/ddz?schema=public
PUBLIC_WS_URL=ws://112.124.66.35:9000/ddz
EOF
  # rewrite DATABASE_URL with generated password
  PW=$(grep POSTGRES_PASSWORD .env | cut -d= -f2)
  sed -i "s|CHANGE_ME|$PW|" .env
  chmod 600 .env
  echo "created .env"
fi
docker load -i ddz-server.tar
cp -f docker-compose.prod.yml docker-compose.yml
docker compose --env-file .env up -d
docker compose ps
curl -sS http://127.0.0.1:9000/health || true
