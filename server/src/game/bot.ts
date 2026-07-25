import { parseCard } from './Card.js';
import { hint } from './Rules.js';
import type { Pattern } from './Pattern.js';

/** Simple bot: lead smallest; else tip or pass. */
export function botDecide(
  hand: string[],
  prev: Pattern | null,
): { action: 'play' | 'pass'; cards?: string[] } {
  if (!hand.length) return { action: 'pass' };
  if (!prev) {
    const smallest = [...hand].sort((a, b) => parseCard(a).weight - parseCard(b).weight)[0];
    return { action: 'play', cards: [smallest] };
  }
  const cards = hint(hand, prev);
  if (cards) return { action: 'play', cards };
  return { action: 'pass' };
}
