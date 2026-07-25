import type { WebSocket } from 'ws';
import type { TokenPayload } from './auth/jwt.js';

export type ClientSession = {
  ws: WebSocket;
  userId: string;
  nickname: string;
  roomId: string | null;
  seat: number | null;
  send: (raw: string) => void;
};

const sessions = new Map<string, ClientSession>();

export function attachSession(ws: WebSocket, user: TokenPayload): ClientSession {
  const session: ClientSession = {
    ws,
    userId: user.userId,
    nickname: user.nickname,
    roomId: null,
    seat: null,
    send: (raw: string) => {
      if (ws.readyState === ws.OPEN) ws.send(raw);
    },
  };
  // replace old
  const old = sessions.get(user.userId);
  if (old && old.ws !== ws) {
    try {
      old.ws.close();
    } catch {
      /* ignore */
    }
  }
  sessions.set(user.userId, session);
  return session;
}

export function getSession(userId: string) {
  return sessions.get(userId) ?? null;
}

export function dropSession(session: ClientSession) {
  const cur = sessions.get(session.userId);
  if (cur === session) sessions.delete(session.userId);
}
