import { buildDeck54, sortCards } from './Card.js';

export interface DealResult {
    hands: [string[], string[], string[]];
    bottom: string[];
}

function shuffle<T>(arr: T[], rng: () => number = Math.random): T[] {
    const a = [...arr];
    for (let i = a.length - 1; i > 0; i--) {
        const j = Math.floor(rng() * (i + 1));
        [a[i], a[j]] = [a[j], a[i]];
    }
    return a;
}

/** Deal 17/17/17 + 3 bottom. Hands returned sorted desc. */
export function dealClassic(rng?: () => number): DealResult {
    const deck = shuffle(buildDeck54(), rng);
    const hands: [string[], string[], string[]] = [
        sortCards(deck.slice(0, 17)),
        sortCards(deck.slice(17, 34)),
        sortCards(deck.slice(34, 51)),
    ];
    const bottom = sortCards(deck.slice(51, 54));
    return { hands, bottom };
}
