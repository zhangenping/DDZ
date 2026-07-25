import Fastify from 'fastify';
import cors from '@fastify/cors';
import { WebSocketServer } from 'ws';
import { guestLogin } from './auth/guest.js';
import { verifyToken } from './auth/jwt.js';
import { config } from './config.js';
import { prisma } from './db.js';
import { enqueueMatch, getRoom, onDisconnect } from './match/MatchQueue.js';
import { pack, type Envelope } from './protocol.js';
import { attachSession, dropSession } from './wsHub.js';

async function main() {
  const app = Fastify({ logger: true });
  await app.register(cors, { origin: true });

  app.get('/health', async () => {
    await prisma.$queryRaw`SELECT 1`;
    return { ok: true, ws: config.publicWsUrl };
  });

  app.post<{ Body: { guestKey?: string } }>('/auth/guest', async (req) => {
    const body = (req.body || {}) as { guestKey?: string };
    return guestLogin(body.guestKey);
  });

  await app.listen({ port: config.port, host: '0.0.0.0' });

  const wss = new WebSocketServer({ server: app.server, path: '/ddz' });
  wss.on('connection', (ws, req) => {
    const url = new URL(req.url || '', 'http://localhost');
    const token = url.searchParams.get('token') || '';
    const user = verifyToken(token);
    if (!user) {
      ws.send(pack('Error', { code: 401, msg: 'token 无效' }));
      ws.close();
      return;
    }

    const session = attachSession(ws, user);
    session.send(pack('Hello', { userId: user.userId, nickname: user.nickname }));

    ws.on('message', async (buf) => {
      let msg: Envelope;
      try {
        msg = JSON.parse(String(buf));
      } catch {
        session.send(pack('Error', { code: 400, msg: 'JSON 无效' }));
        return;
      }

      try {
        await handleMessage(session, msg);
      } catch (e: any) {
        app.log.error(e);
        session.send(pack('Error', { code: 500, msg: e?.message || 'server error' }));
      }
    });

    ws.on('close', () => {
      onDisconnect(session);
      dropSession(session);
    });
  });

  console.log(`[ddz-server] http://0.0.0.0:${config.port}  ws path /ddz`);
}

async function handleMessage(session: ReturnType<typeof attachSession>, msg: Envelope) {
  const op = msg.op;
  if (op === 'MatchJoin') {
    await enqueueMatch(session);
    return;
  }
  if (op === 'RoomReady') {
    session.send(pack('RoomReadyAck', { roomId: session.roomId }, { roomId: session.roomId || undefined }));
    return;
  }

  const roomId = msg.roomId || session.roomId;
  const room = roomId ? getRoom(roomId) : null;
  if (!room || session.seat === null) {
    if (['Play', 'Pass', 'Bid'].includes(op)) {
      session.send(pack('Error', { code: 4003, msg: '不在房间内' }));
    }
    return;
  }
  const seat = session.seat;

  if (op === 'Play') {
    const cards = (msg.data?.cards || []) as string[];
    const r = room.play(seat, cards);
    if (!r.ok) session.send(pack('Error', { code: 4001, msg: r.msg || '非法出牌' }));
    return;
  }
  if (op === 'Pass') {
    const r = room.pass(seat);
    if (!r.ok) session.send(pack('Error', { code: 4001, msg: r.msg || '不能不出' }));
    return;
  }
}

main().catch((e) => {
  console.error(e);
  process.exit(1);
});
