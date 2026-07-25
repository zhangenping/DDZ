/** Card id: 3s…As, 2h, joker_s, joker_b */

export type Suit = 's' | 'h' | 'c' | 'd';

export interface Card {
    id: string;
    /** 3–15 normal, 16 small joker, 17 big joker */
    weight: number;
    rank: string;
    suit: Suit | null;
}

const RANK_WEIGHT: Record<string, number> = {
    '3': 3,
    '4': 4,
    '5': 5,
    '6': 6,
    '7': 7,
    '8': 8,
    '9': 9,
    '10': 10,
    J: 11,
    Q: 12,
    K: 13,
    A: 14,
    '2': 15,
};

export function parseCard(id: string): Card {
    if (id === 'joker_s') return { id, weight: 16, rank: 'joker_s', suit: null };
    if (id === 'joker_b') return { id, weight: 17, rank: 'joker_b', suit: null };
    const suit = id.slice(-1) as Suit;
    const rank = id.slice(0, -1);
    const weight = RANK_WEIGHT[rank];
    if (!weight || !'shcd'.includes(suit)) throw new Error(`bad card id: ${id}`);
    return { id, weight, rank, suit };
}

export function cardLabel(id: string): string {
    if (id === 'joker_s') return '小王';
    if (id === 'joker_b') return '大王';
    const c = parseCard(id);
    const suitMap: Record<Suit, string> = { s: '♠', h: '♥', c: '♣', d: '♦' };
    return `${suitMap[c.suit!]}${c.rank}`;
}

export function isRed(id: string): boolean {
    if (id.startsWith('joker')) return id === 'joker_b';
    const s = parseCard(id).suit;
    return s === 'h' || s === 'd';
}

/** Sort: weight asc, then suit — hand display usually high→low on the right */
export function sortCards(ids: string[], desc = true): string[] {
    const suitOrder: Record<string, number> = { s: 0, h: 1, c: 2, d: 3, '': 4 };
    return [...ids].sort((a, b) => {
        const ca = parseCard(a);
        const cb = parseCard(b);
        if (ca.weight !== cb.weight) return desc ? cb.weight - ca.weight : ca.weight - cb.weight;
        return (suitOrder[ca.suit ?? ''] ?? 0) - (suitOrder[cb.suit ?? ''] ?? 0);
    });
}

export function buildDeck54(): string[] {
    const ranks = ['3', '4', '5', '6', '7', '8', '9', '10', 'J', 'Q', 'K', 'A', '2'];
    const suits: Suit[] = ['s', 'h', 'c', 'd'];
    const deck: string[] = [];
    for (const r of ranks) for (const s of suits) deck.push(`${r}${s}`);
    deck.push('joker_s', 'joker_b');
    return deck;
}
