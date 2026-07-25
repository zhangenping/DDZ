import { sortCards } from './Card';
import { dealClassic } from './Deck';
import { Pattern } from './Pattern';
import { hint, validatePlay } from './Rules';

export type Phase = 'Idle' | 'Dealing' | 'Bidding' | 'Playing' | 'Settling';

export interface LastPlay {
    seat: number;
    cards: string[];
    pattern: Pattern;
}

export type GameListener = (ev: string, payload?: any) => void;

/**
 * Local authoritative match (Phase C).
 * Seat 0 = self. Landlord gets bottom after deal (skip bidding for demo).
 */
export class GameState {
    phase: Phase = 'Idle';
    hands: [string[], string[], string[]] = [[], [], []];
    bottom: string[] = [];
    landlord = 0;
    currentSeat = 0;
    lastPlay: LastPlay | null = null;
    passCount = 0;
    winner: number | null = null;
    private listeners: GameListener[] = [];

    on(fn: GameListener) {
        this.listeners.push(fn);
    }

    private emit(ev: string, payload?: any) {
        for (const fn of this.listeners) fn(ev, payload);
    }

    /** Start a local classic match; seat0 is landlord for quick demo. */
    startLocalDemo() {
        const deal = dealClassic();
        this.hands = deal.hands;
        this.bottom = deal.bottom;
        this.landlord = 0;
        this.hands[0] = sortCards([...this.hands[0], ...this.bottom]);
        this.currentSeat = 0;
        this.lastPlay = null;
        this.passCount = 0;
        this.winner = null;
        this.phase = 'Playing';
        this.emit('deal', {
            counts: this.counts(),
            bottom: this.bottom,
            selfHand: this.hands[0],
            landlord: this.landlord,
        });
        this.emit('turn', { seat: this.currentSeat, canPass: false });
    }

    /** Effective pattern to beat this turn (null = free lead). */
    effectivePrev(seat: number): Pattern | null {
        if (!this.lastPlay) return null;
        if (this.lastPlay.seat === seat) return null;
        if (this.passCount >= 2) return null;
        return this.lastPlay.pattern;
    }

    canPass(): boolean {
        return this.phase === 'Playing' && this.effectivePrev(this.currentSeat) !== null;
    }

    play(seat: number, cards: string[]): { ok: boolean; msg?: string } {
        if (this.phase !== 'Playing') return { ok: false, msg: '未在出牌阶段' };
        if (seat !== this.currentSeat) return { ok: false, msg: '没轮到你' };
        if (!cards.length) return { ok: false, msg: '请选择牌' };

        const hand = this.hands[seat];
        for (const c of cards) {
            if (!hand.includes(c)) return { ok: false, msg: '手牌中没有这些牌' };
        }

        const p = validatePlay(cards, this.effectivePrev(seat));
        if (!p) return { ok: false, msg: '牌型不合法或压不过上家' };

        this.hands[seat] = sortCards(hand.filter((id) => !cards.includes(id)));
        this.lastPlay = { seat, cards: [...cards], pattern: p };
        this.passCount = 0;
        this.emit('play', { seat, cards, pattern: p.type, counts: this.counts() });

        if (this.hands[seat].length === 0) {
            this.winner = seat;
            this.phase = 'Settling';
            this.emit('settle', { winner: seat, landlord: this.landlord });
            return { ok: true };
        }

        this.advance();
        return { ok: true };
    }

    pass(seat: number): { ok: boolean; msg?: string } {
        if (this.phase !== 'Playing') return { ok: false, msg: '未在出牌阶段' };
        if (seat !== this.currentSeat) return { ok: false, msg: '没轮到你' };
        if (!this.canPass()) return { ok: false, msg: '必须出牌' };

        this.passCount += 1;
        this.emit('pass', { seat, counts: this.counts() });

        if (this.passCount >= 2) {
            const lead = this.lastPlay!.seat;
            this.lastPlay = null;
            this.passCount = 0;
            this.currentSeat = lead;
            this.emit('clearTable', {});
            this.emit('turn', { seat: this.currentSeat, canPass: false });
            return { ok: true };
        }

        this.advance();
        return { ok: true };
    }

    hintFor(seat: number): string[] | null {
        return hint(this.hands[seat], this.effectivePrev(seat));
    }

    counts(): [number, number, number] {
        return [this.hands[0].length, this.hands[1].length, this.hands[2].length];
    }

    private advance() {
        this.currentSeat = (this.currentSeat + 1) % 3;
        this.emit('turn', { seat: this.currentSeat, canPass: this.canPass() });
    }
}
