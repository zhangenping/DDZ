import { randomBytes } from 'node:crypto';
import { config } from '../config.js';
import { prisma } from '../db.js';
import { sortCards } from '../game/Card.js';
import { dealClassic } from '../game/Deck.js';
import type { Pattern } from '../game/Pattern.js';
import { validatePlay } from '../game/Rules.js';
import { botDecide } from '../game/bot.js';
import { pack } from '../protocol.js';
import type { ClientSession } from '../wsHub.js';

export type SeatPlayer = {
  userId: string;
  nickname: string;
  coin: number;
  isBot: boolean;
  session: ClientSession | null;
};

type Phase = 'playing' | 'settled';

export class Room {
  readonly roomId: string;
  readonly mode = 'classic';
  players: [SeatPlayer, SeatPlayer, SeatPlayer];
  hands: [string[], string[], string[]] = [[], [], []];
  bottom: string[] = [];
  landlord = 0;
  bid = 3;
  currentSeat = 0;
  lastPlay: { seat: number; cards: string[]; pattern: Pattern } | null = null;
  passCount = 0;
  phase: Phase = 'playing';
  matchDbId: bigint | null = null;
  private turnTimer: NodeJS.Timeout | null = null;
  private botTimer: NodeJS.Timeout | null = null;

  constructor(roomId: string, players: [SeatPlayer, SeatPlayer, SeatPlayer]) {
    this.roomId = roomId;
    this.players = players;
  }

  static makeId() {
    return `r_${randomBytes(5).toString('hex')}`;
  }

  async start() {
    const deal = dealClassic();
    this.hands = deal.hands;
    this.bottom = deal.bottom;
    this.landlord = 0; // seat0 landlord for v1 (caller / first human preferred later)
    // Prefer first human as landlord
    const human = this.players.findIndex((p) => !p.isBot);
    this.landlord = human >= 0 ? human : 0;
    this.hands[this.landlord] = sortCards([...this.hands[this.landlord], ...this.bottom]);
    this.currentSeat = this.landlord;
    this.lastPlay = null;
    this.passCount = 0;
    this.phase = 'playing';

    const match = await prisma.match.create({
      data: {
        roomId: this.roomId,
        mode: this.mode,
        landlordSeat: this.landlord,
        bid: this.bid,
        multiplier: this.bid,
        status: 'playing',
        players: {
          create: this.players.map((p, seat) => ({
            userId: p.userId,
            seat,
            isLandlord: seat === this.landlord,
            isBot: p.isBot,
          })),
        },
      },
    });
    this.matchDbId = match.id;

    this.broadcastMatchOk();
    // small delay then deal
    setTimeout(() => this.sendDealAndTurn(), 200);
  }

  private broadcastMatchOk() {
    for (let seat = 0; seat < 3; seat++) {
      const p = this.players[seat];
      if (!p.session) continue;
      p.session.roomId = this.roomId;
      p.session.seat = seat;
      p.session.send(
        pack('MatchOK', {
          roomId: this.roomId,
          seat,
          players: this.players.map((x, i) => ({
            seat: i,
            userId: x.userId,
            name: x.nickname,
            coin: x.coin,
            isBot: x.isBot,
          })),
        }),
      );
    }
  }

  private sendDealAndTurn() {
    const counts = this.counts();
    for (let seat = 0; seat < 3; seat++) {
      const p = this.players[seat];
      if (!p.session) continue;
      p.session.send(
        pack(
          'Deal',
          {
            hand: this.hands[seat],
            counts,
            bottom: this.bottom,
            landlord: this.landlord,
            bid: this.bid,
          },
          { roomId: this.roomId },
        ),
      );
    }
    this.emitTurn();
  }

  private counts(): [number, number, number] {
    return [this.hands[0].length, this.hands[1].length, this.hands[2].length];
  }

  private effectivePrev(seat: number): Pattern | null {
    if (!this.lastPlay) return null;
    if (this.lastPlay.seat === seat) return null;
    if (this.passCount >= 2) return null;
    return this.lastPlay.pattern;
  }

  private canPass(seat: number) {
    return this.effectivePrev(seat) !== null;
  }

  private emitTurn() {
    this.clearTimers();
    if (this.phase !== 'playing') return;
    const seat = this.currentSeat;
    const payload = {
      seat,
      canPass: this.canPass(seat),
      timeoutMs: config.turnTimeoutMs,
      counts: this.counts(),
    };
    this.broadcast('Turn', payload);

    const pl = this.players[seat];
    if (pl.isBot || !pl.session) {
      this.botTimer = setTimeout(() => this.runBot(seat), 600);
    } else {
      this.turnTimer = setTimeout(() => this.onTimeout(seat), config.turnTimeoutMs);
    }
  }

  private runBot(seat: number) {
    if (this.phase !== 'playing' || this.currentSeat !== seat) return;
    const d = botDecide(this.hands[seat], this.effectivePrev(seat));
    if (d.action === 'play' && d.cards) this.play(seat, d.cards, true);
    else this.pass(seat, true);
  }

  private onTimeout(seat: number) {
    if (this.phase !== 'playing' || this.currentSeat !== seat) return;
    if (this.canPass(seat)) this.pass(seat, true);
    else this.runBot(seat);
  }

  play(seat: number, cards: string[], fromBot = false): { ok: boolean; msg?: string } {
    if (this.phase !== 'playing') return { ok: false, msg: '未在出牌' };
    if (seat !== this.currentSeat) return { ok: false, msg: '没轮到你' };
    if (!cards?.length) return { ok: false, msg: '请选择牌' };
    const hand = this.hands[seat];
    for (const c of cards) {
      if (!hand.includes(c)) return { ok: false, msg: '手牌中没有这些牌' };
    }
    const p = validatePlay(cards, this.effectivePrev(seat));
    if (!p) return { ok: false, msg: '牌型不合法或压不过' };

    this.hands[seat] = sortCards(hand.filter((id) => !cards.includes(id)));
    this.lastPlay = { seat, cards: [...cards], pattern: p };
    this.passCount = 0;
    this.broadcast('PlayBroadcast', {
      seat,
      cards,
      pattern: p.type,
      pass: false,
      counts: this.counts(),
      clearTable: false,
      fromBot,
    });

    if (this.hands[seat].length === 0) {
      void this.settle(seat);
      return { ok: true };
    }
    this.advance();
    return { ok: true };
  }

  pass(seat: number, fromBot = false): { ok: boolean; msg?: string } {
    if (this.phase !== 'playing') return { ok: false, msg: '未在出牌' };
    if (seat !== this.currentSeat) return { ok: false, msg: '没轮到你' };
    if (!this.canPass(seat)) return { ok: false, msg: '必须出牌' };

    this.passCount += 1;
    this.broadcast('PlayBroadcast', {
      seat,
      cards: [],
      pass: true,
      counts: this.counts(),
      clearTable: false,
      fromBot,
    });

    if (this.passCount >= 2 && this.lastPlay) {
      const lead = this.lastPlay.seat;
      this.lastPlay = null;
      this.passCount = 0;
      this.currentSeat = lead;
      this.broadcast('PlayBroadcast', { clearTable: true, counts: this.counts() });
      this.emitTurn();
      return { ok: true };
    }
    this.advance();
    return { ok: true };
  }

  private advance() {
    this.currentSeat = (this.currentSeat + 1) % 3;
    this.emitTurn();
  }

  private async settle(winnerSeat: number) {
    this.clearTimers();
    this.phase = 'settled';
    const landlordWin = winnerSeat === this.landlord;
    const winnerSide = landlordWin ? 'landlord' : 'farmer';
    const stake = config.baseStake * this.bid;
    const deltas = [0, 0, 0];
    for (let s = 0; s < 3; s++) {
      if (landlordWin) {
        deltas[s] = s === this.landlord ? stake * 2 : -stake;
      } else {
        deltas[s] = s === this.landlord ? -stake * 2 : stake;
      }
    }

    if (this.matchDbId) {
      await prisma.$transaction(async (tx) => {
        for (let s = 0; s < 3; s++) {
          const p = this.players[s];
          if (p.isBot) {
            await tx.matchPlayer.updateMany({
              where: { matchId: this.matchDbId!, seat: s },
              data: { coinDelta: BigInt(deltas[s]) },
            });
            continue;
          }
          const updated = await tx.user.update({
            where: { userId: p.userId },
            data: { coin: { increment: BigInt(deltas[s]) } },
          });
          p.coin = Number(updated.coin);
          await tx.matchPlayer.updateMany({
            where: { matchId: this.matchDbId!, seat: s },
            data: { coinDelta: BigInt(deltas[s]) },
          });
          await tx.coinLedger.create({
            data: {
              userId: p.userId,
              matchId: this.matchDbId!,
              delta: BigInt(deltas[s]),
              balanceAfter: updated.coin,
              reason: 'settle',
            },
          });
        }
        await tx.match.update({
          where: { id: this.matchDbId! },
          data: {
            status: 'settled',
            winnerSide,
            endedAt: new Date(),
            multiplier: this.bid,
          },
        });
      });
    }

    this.broadcast('Settle', {
      winnerSeat,
      winnerSide,
      landlord: this.landlord,
      delta: deltas,
      coins: this.players.map((p) => p.coin),
      spring: false,
    });
  }

  private broadcast(op: string, data: any) {
    const msg = pack(op, data, { roomId: this.roomId });
    for (const p of this.players) p.session?.send(msg);
  }

  private clearTimers() {
    if (this.turnTimer) clearTimeout(this.turnTimer);
    if (this.botTimer) clearTimeout(this.botTimer);
    this.turnTimer = null;
    this.botTimer = null;
  }

  bindSession(seat: number, session: ClientSession) {
    this.players[seat].session = session;
    session.roomId = this.roomId;
    session.seat = seat;
  }

  unbindSession(session: ClientSession) {
    for (const p of this.players) {
      if (p.session === session) p.session = null;
    }
  }
}
