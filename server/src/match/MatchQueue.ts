import { randomBytes } from 'node:crypto';
import { config } from '../config.js';
import { prisma } from '../db.js';
import { Room, type SeatPlayer } from '../room/Room.js';
import type { ClientSession } from '../wsHub.js';

type Waiting = { session: ClientSession; coin: number };

const queue: Waiting[] = [];
const rooms = new Map<string, Room>();

export function getRoom(roomId: string) {
  return rooms.get(roomId) ?? null;
}

export async function enqueueMatch(session: ClientSession) {
  if (session.roomId && rooms.has(session.roomId)) return;
  if (queue.some((q) => q.session.userId === session.userId)) {
    session.send(JSON.stringify({ op: 'Error', data: { code: 4002, msg: '已在匹配中' } }));
    return;
  }

  const user = await prisma.user.findUnique({ where: { userId: session.userId } });
  const coin = Number(user?.coin ?? config.guestStartCoin);
  queue.push({ session, coin });
  session.send(JSON.stringify({ op: 'MatchQueued', data: { mode: 'classic', waiting: queue.length } }));
  await tryFormRoom();
}

async function makeBot(seat: number): Promise<SeatPlayer> {
  const botId = `bot_${randomBytes(4).toString('hex')}`;
  await prisma.user.upsert({
    where: { userId: botId },
    create: {
      userId: botId,
      nickname: `机器人${seat + 1}`,
      coin: config.guestStartCoin,
      guestKey: `botkey_${botId}`,
    },
    update: {},
  });
  return {
    userId: botId,
    nickname: `机器人${seat + 1}`,
    coin: Number(config.guestStartCoin),
    isBot: true,
    session: null,
  };
}

async function tryFormRoom() {
  if (queue.length === 0) return;
  if (queue.length < 3 && !config.matchBotFill) return;

  const humans: Waiting[] = [];
  while (humans.length < 3 && queue.length > 0) humans.push(queue.shift()!);

  if (humans.length < 3 && !config.matchBotFill) {
    queue.unshift(...humans);
    return;
  }

  const players: SeatPlayer[] = [];
  for (let i = 0; i < 3; i++) {
    if (i < humans.length) {
      const h = humans[i];
      players.push({
        userId: h.session.userId,
        nickname: h.session.nickname,
        coin: h.coin,
        isBot: false,
        session: h.session,
      });
    } else {
      players.push(await makeBot(i));
    }
  }

  const roomId = Room.makeId();
  const room = new Room(roomId, players as [SeatPlayer, SeatPlayer, SeatPlayer]);
  rooms.set(roomId, room);
  await room.start();
}

export function leaveQueue(session: ClientSession) {
  const idx = queue.findIndex((q) => q.session.userId === session.userId);
  if (idx >= 0) queue.splice(idx, 1);
}

export function onDisconnect(session: ClientSession) {
  leaveQueue(session);
  if (session.roomId) getRoom(session.roomId)?.unbindSession(session);
}
