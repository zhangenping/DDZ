import { parseCard } from './Card.js';

export type PatternType =
    | 'Single'
    | 'Pair'
    | 'Triple'
    | 'TripleOne'
    | 'TriplePair'
    | 'Straight'
    | 'DoubleStraight'
    | 'Plane'
    | 'PlaneSingle'
    | 'PlanePair'
    | 'FourTwoSingle'
    | 'FourTwoPair'
    | 'Bomb'
    | 'Rocket';

export interface Pattern {
    type: PatternType;
    /** Main compare weight */
    weight: number;
    length: number;
    cards: string[];
}

function countByWeight(ids: string[]): Map<number, number> {
    const m = new Map<number, number>();
    for (const id of ids) {
        const w = parseCard(id).weight;
        m.set(w, (m.get(w) ?? 0) + 1);
    }
    return m;
}

function isConsecutive(ws: number[]): boolean {
    if (ws.some((w) => w >= 15)) return false; // no 2 / jokers in chains
    for (let i = 1; i < ws.length; i++) if (ws[i] !== ws[i - 1] + 1) return false;
    return true;
}

/** Recognize pattern; return null if illegal. */
export function recognize(cards: string[]): Pattern | null {
    const n = cards.length;
    if (n === 0) return null;
    const sorted = [...cards].sort((a, b) => parseCard(a).weight - parseCard(b).weight);
    const cnt = countByWeight(sorted);
    const entries = [...cnt.entries()].sort((a, b) => a[0] - b[0]);

    if (n === 2 && cnt.get(16) === 1 && cnt.get(17) === 1) {
        return { type: 'Rocket', weight: 17, length: 2, cards: sorted };
    }
    if (n === 1) {
        return { type: 'Single', weight: parseCard(sorted[0]).weight, length: 1, cards: sorted };
    }
    if (n === 2 && entries.length === 1 && entries[0][1] === 2) {
        return { type: 'Pair', weight: entries[0][0], length: 2, cards: sorted };
    }
    if (n === 3 && entries.length === 1 && entries[0][1] === 3) {
        return { type: 'Triple', weight: entries[0][0], length: 3, cards: sorted };
    }
    if (n === 4 && entries.length === 1 && entries[0][1] === 4) {
        return { type: 'Bomb', weight: entries[0][0], length: 4, cards: sorted };
    }
    if (n === 4) {
        const triple = entries.find(([, c]) => c === 3);
        const one = entries.find(([, c]) => c === 1);
        if (triple && one) {
            return { type: 'TripleOne', weight: triple[0], length: 4, cards: sorted };
        }
    }
    if (n === 5) {
        const triple = entries.find(([, c]) => c === 3);
        const pair = entries.find(([, c]) => c === 2);
        if (triple && pair) {
            return { type: 'TriplePair', weight: triple[0], length: 5, cards: sorted };
        }
    }

    // Straight: ≥5 singles
    if (n >= 5 && entries.every(([, c]) => c === 1)) {
        const ws = entries.map(([w]) => w);
        if (isConsecutive(ws)) {
            return { type: 'Straight', weight: ws[ws.length - 1], length: n, cards: sorted };
        }
    }

    // Double straight: ≥3 pairs
    if (n >= 6 && n % 2 === 0 && entries.every(([, c]) => c === 2)) {
        const ws = entries.map(([w]) => w);
        if (ws.length >= 3 && isConsecutive(ws)) {
            return { type: 'DoubleStraight', weight: ws[ws.length - 1], length: n, cards: sorted };
        }
    }

    // Plane (pure): ≥2 triples
    const triples = entries.filter(([, c]) => c === 3).map(([w]) => w);
    const kickers1 = entries.filter(([, c]) => c === 1);
    const kickers2 = entries.filter(([, c]) => c === 2);
    const bombs = entries.filter(([, c]) => c === 4);

    if (triples.length >= 2 && isConsecutive(triples) && kickers1.length === 0 && kickers2.length === 0 && bombs.length === 0) {
        if (n === triples.length * 3) {
            return { type: 'Plane', weight: triples[triples.length - 1], length: n, cards: sorted };
        }
    }
    if (triples.length >= 2 && isConsecutive(triples) && kickers1.length === triples.length && n === triples.length * 4) {
        return { type: 'PlaneSingle', weight: triples[triples.length - 1], length: n, cards: sorted };
    }
    if (triples.length >= 2 && isConsecutive(triples) && kickers2.length === triples.length && n === triples.length * 5) {
        return { type: 'PlanePair', weight: triples[triples.length - 1], length: n, cards: sorted };
    }

    // Four + two singles / two pairs
    if (bombs.length === 1) {
        const bw = bombs[0][0];
        if (n === 6 && kickers1.length === 2) {
            return { type: 'FourTwoSingle', weight: bw, length: 6, cards: sorted };
        }
        if (n === 8 && kickers2.length === 2) {
            return { type: 'FourTwoPair', weight: bw, length: 8, cards: sorted };
        }
    }

    return null;
}
