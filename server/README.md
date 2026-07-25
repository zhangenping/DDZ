# DDZ Server

Node.js + TypeScript + Fastify + WebSocket + PostgreSQL + Prisma

## 本地启动（推荐：Postgres Docker + 本机 Node）

本机若已有其它 Postgres 占用 `5432`，DDZ 使用 **5433**。

```powershell
# 1) 数据库（镜像需已存在：postgres:16-alpine）
docker rm -f ddz-postgres 2>$null
docker run -d --name ddz-postgres `
  -e POSTGRES_USER=ddz -e POSTGRES_PASSWORD=ddz_dev_pass -e POSTGRES_DB=ddz `
  -p 5433:5432 -v ddz_pg_data:/var/lib/postgresql/data `
  postgres:16-alpine

# 2) 迁移 + 启动
cd E:\DDZ\server
# .env 中 DATABASE_URL 指向 127.0.0.1:5433
npx prisma migrate deploy
npm run dev
```

验证：

```powershell
curl http://127.0.0.1:9000/health
# POST /auth/guest  + WS MatchJoin → MatchOK / Deal / Turn
```

- HTTP: `http://127.0.0.1:9000`
- WS: `ws://127.0.0.1:9000/ddz`
- 游客: `POST /auth/guest` `{"guestKey":"xxx"}`

### 全量 Docker Compose

需能拉取 Node 镜像（Dockerfile 默认 DaoCloud 镜像源）：

```powershell
docker compose up -d --build
```

## 客户端对接

`E:\DDZ\DDZ\assets\scripts\net\NetConfig.ts`：

| 环境 | httpBase | wsBase |
|------|----------|--------|
| 本地 | `http://127.0.0.1:9000` | `ws://127.0.0.1:9000/ddz` |
| 云（nginx:80） | `http://112.124.66.35` | `ws://112.124.66.35/ddz` |

`NetConfig.ts` 里改 `USE_CLOUD`。

大厅点「经典斗」→ 游客登录 → 匹配（`MATCH_BOT_FILL=true` 时 Bot 补位）→ 进桌。联网失败自动回落本地。

## 部署云主机

```powershell
cd E:\DDZ\server
.\scripts\deploy-to-cloud.ps1
```

需本机可 `ssh root@112.124.66.35`，安全组放行 **9000**（勿对公网开放 5432）。

远端也可直接：

```bash
# 在 112.124.66.35 上
cd /opt/ddz
# 准备 .env（JWT_SECRET / DATABASE_URL / PUBLIC_WS_URL）
docker compose -f docker-compose.prod.yml up -d
curl http://127.0.0.1:9000/health
```

文档：`E:\DDZ\DDZ\docs\服务端开发部署.md`
