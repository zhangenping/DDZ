# -*- coding: utf-8 -*-
"""Bake 54 modular cards into DDZ resources (hand 180×252 + play 120×168)."""
from __future__ import annotations

import sys
from pathlib import Path

FIGMA = Path(r"E:\Figma")
sys.path.insert(0, str(FIGMA / "scripts"))
from compose_card_modules import HAND_H, HAND_W, PILE_H, PILE_W, compose_card, compose_joker  # noqa: E402

OUT = Path(r"E:\DDZ\DDZ\assets\resources\cards")
SUIT_MAP = {"s": "spade", "h": "heart", "c": "club", "d": "diamond"}
RANKS = ["3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K", "A", "2"]


def main() -> None:
    hand_dir = OUT / "hand"
    play_dir = OUT / "play"
    hand_dir.mkdir(parents=True, exist_ok=True)
    play_dir.mkdir(parents=True, exist_ok=True)

    n = 0
    for rank in RANKS:
        for s, suit in SUIT_MAP.items():
            cid = f"{rank}{s}"
            compose_card(HAND_W, HAND_H, rank, suit).save(hand_dir / f"{cid}.png")
            compose_card(PILE_W, PILE_H, rank, suit).save(play_dir / f"{cid}.png")
            n += 2

    compose_joker(HAND_W, HAND_H, False).save(hand_dir / "joker_s.png")
    compose_joker(HAND_W, HAND_H, True).save(hand_dir / "joker_b.png")
    compose_joker(PILE_W, PILE_H, False).save(play_dir / "joker_s.png")
    compose_joker(PILE_W, PILE_H, True).save(play_dir / "joker_b.png")
    n += 4
    print(f"baked {n} pngs → {OUT}")


if __name__ == "__main__":
    main()
