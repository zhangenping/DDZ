import { parseCard } from './Card';
import { GameState } from './GameState';

/** Very simple AI: tip if can beat, else pass; on lead play smallest single. */
export function aiDecide(state: GameState, seat: number): { action: 'play' | 'pass'; cards?: string[] } {
    const prev = state.effectivePrev(seat);
    const hand = state.hands[seat];
    if (!hand.length) return { action: 'pass' };

    if (!prev) {
        const smallest = [...hand].sort((a, b) => parseCard(a).weight - parseCard(b).weight)[0];
        return { action: 'play', cards: [smallest] };
    }

    const cards = state.hintFor(seat);
    if (cards) return { action: 'play', cards };
    return { action: 'pass' };
}
