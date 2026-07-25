#!/bin/sh
set -e
cd /opt/ddz

mkdir -p srcbuild/app
rm -rf srcbuild/app/*
tar -xzf srcbuild/ddz-src.tar.gz -C srcbuild/app

if [ ! -f .env ]; then
  JWT=$(head -c 32 /dev/urandom | od -An -tx1 | tr -d ' \n')
  PW=$(head -c 16 /dev/urandom | od -An -tx1 | tr -d ' \n')
  cat > .env <<EOF
JWT_SECRET=$JWT
POSTGRES_PASSWORD=$PW
DATABASE_URL=postgresql://ddz:${PW}@postgres:5432/ddz?schema=public
PUBLIC_WS_URL=ws://112.124.66.35:9000/ddz
EOF
  chmod 600 .env
  echo "created .env"
fi

# Build image on server (DaoCloud mirror for Node)
cd srcbuild/app
docker build -t ddz-server:latest \
  --build-arg NODE_IMAGE=docker.m.daocloud.io/library/node:20-alpine \
  .

cd /opt/ddz
cp -f docker-compose.prod.yml docker-compose.yml 2>/dev/null || true
# Prefer compose from uploaded source
if [ -f srcbuild/app/docker-compose.prod.yml ]; then
  cp -f srcbuild/app/docker-compose.prod.yml docker-compose.yml
fi

# Ensure postgres image available
docker pull postgres:16-alpine || docker pull docker.m.daocloud.io/library/postgres:16-alpine
docker tag docker.m.daocloud.io/library/postgres:16-alpine postgres:16-alpine 2>/dev/null || true

docker compose --env-file .env up -d
docker compose ps
sleep 2
curl -sS http://127.0.0.1:9000/health || true
echo
