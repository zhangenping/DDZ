export const config = {
  port: Number(process.env.PORT || 9000),
  jwtSecret: process.env.JWT_SECRET || 'dev-only-change-me',
  databaseUrl: process.env.DATABASE_URL || '',
  publicWsUrl: process.env.PUBLIC_WS_URL || 'ws://127.0.0.1:9000/ddz',
  matchBotFill: (process.env.MATCH_BOT_FILL || 'true') === 'true',
  guestStartCoin: BigInt(process.env.GUEST_START_COIN || '1000'),
  turnTimeoutMs: Number(process.env.TURN_TIMEOUT_MS || 20000),
  baseStake: Number(process.env.BASE_STAKE || 100),
};
