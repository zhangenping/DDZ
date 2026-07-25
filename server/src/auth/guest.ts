import { randomBytes } from 'node:crypto';
import { config } from '../config.js';
import { prisma } from '../db.js';
import { signToken } from './jwt.js';

function nickFrom(key: string) {
  return `游客${key.slice(-4).toUpperCase()}`;
}

export async function guestLogin(guestKey?: string) {
  const key = guestKey?.trim() || randomBytes(16).toString('hex');
  let user = await prisma.user.findUnique({ where: { guestKey: key } });
  if (!user) {
    const userId = `u_${randomBytes(6).toString('hex')}`;
    user = await prisma.user.create({
      data: {
        userId,
        nickname: nickFrom(key),
        coin: config.guestStartCoin,
        guestKey: key,
      },
    });
  }
  const token = signToken({ userId: user.userId, nickname: user.nickname });
  return {
    token,
    userId: user.userId,
    nickname: user.nickname,
    coin: Number(user.coin),
    guestKey: key,
    wsUrl: config.publicWsUrl,
  };
}
