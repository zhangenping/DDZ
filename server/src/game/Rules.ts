import { parseCard, sortCards } from './Card.js';
import { Pattern, PatternType, recognize } from './Pattern.js';

const BOMB_LIKE: PatternType[] = ['Bomb', 'Rocket'];

export function canBeat(next: Pattern, prev: Pattern | null): boolean {
    if (!prev) return true;
    if (next.type === 'Rocket') return true;
    if (prev.type === 'Rocket') return false;
    if (next.type === 'Bomb' && prev.type !== 'Bomb') return true;
    if (next.type === 'Bomb' && prev.type === 'Bomb') return next.weight > prev.weight;
    if (BOMB_LIKE.includes(prev.type) && !BOMB_LIKE.includes(next.type)) return false;
    return next.type === prev.type && next.length === prev.length && next.weight > prev.weight;
}

export function validatePlay(cards: string[], prev: Pattern | null): Pattern | null {
    const p = recognize(cards);
    if (!p) return null;
    if (!canBeat(p, prev)) return null;
    return p;
}

/** Find one combination from hand that beats prev (or any legal lead). Greedy small-first. */
export function hint(hand: string[], prev: Pattern | null): string[] | null {
    const h = sortCards(hand, false);
    // Try singles / pairs / triples by scanning — sufficient for demo
    const tries: string[][] = [];

    if (!prev) {
        // lead: prefer smallest single
        if (h.length) return [h[0]];
        return null;
    }

    if (prev.type === 'Single') {
        for (const id of h) {
            if (parseCard(id).weight > prev.weight) tries.push([id]);
        }
    } else if (prev.type === 'Pair') {
        const groups = group(h);
        for (const [w, ids] of groups) {
            if (ids.length >= 2 && w > prev.weight) tries.push(ids.slice(0, 2));
        }
    } else if (prev.type === 'Triple' || prev.type === 'TripleOne' || prev.type === 'TriplePair') {
        const groups = group(h);
        for (const [w, ids] of groups) {
            if (ids.length >= 3 && w > prev.weight) {
                const base = ids.slice(0, 3);
                if (prev.type === 'Triple') tries.push(base);
                else if (prev.type === 'TripleOne') {
                    const kicker = h.find((c) => !base.includes(c));
                    if (kicker) tries.push([...base, kicker]);
                } else {
                    for (const [, pids] of groups) {
                        if (pids.length >= 2 && pids[0] !== base[0]) {
                            tries.push([...base, ...pids.slice(0, 2)]);
                            break;
                        }
                    }
                }
            }
        }
    }

    // bombs / rocket always candidates
    const groups = group(h);
    for (const [w, ids] of groups) {
        if (ids.length === 4) tries.push(ids.slice(0, 4));
    }
    if (h.includes('joker_s') && h.includes('joker_b')) tries.push(['joker_s', 'joker_b']);

    for (const t of tries) {
        if (validatePlay(t, prev)) return t;
    }
    return null;
}

function group(hand: string[]): [number, string[]][] {
    const m = new Map<number, string[]>();
    for (const id of hand) {
        const w = parseCard(id).weight;
        const arr = m.get(w) ?? [];
        arr.push(id);
        m.set(w, arr);
    }
    return [...m.entries()].sort((a, b) => a[0] - b[0]);
}
