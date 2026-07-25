import { Node, NodeEventType, UITransform, EventTouch } from 'cc';
import { DESIGN_W } from '../core/Constants';
import { sortCards } from '../game/Card';
import { svgToCocos } from '../core/Coord';
import { CardNode } from './CardNode';

/** Match design: hand card 180×252, overlap step 68, row y≈726 */
const CARD_W = 180;
const CARD_H = 252;
const STEP = 68;
const HAND_SVG_Y = 726;
const SELECT_LIFT = 44;

/** Manages DynHand under Canvas — layout matches DDZ_Table_Play artboard. */
export class HandController {
    private root: Node | null = null;
    private selected = new Set<string>();
    private cards: string[] = [];

    ensureRoot(canvas: Node) {
        let r = canvas.getChildByName('DynHand');
        if (!r) {
            r = new Node('DynHand');
            canvas.addChild(r);
            r.addComponent(UITransform).setContentSize(DESIGN_W, CARD_H + 80);
        }
        // Center of hand row in design (full width strip at y=726)
        const pos = svgToCocos(0, HAND_SVG_Y, DESIGN_W, CARD_H);
        r.setPosition(0, pos.y, 0);
        this.root = r;

        // Remove old soft tray if any (not in final artboard)
        const oldTray = r.getChildByName('Tray');
        if (oldTray) {
            oldTray.removeFromParent();
            oldTray.destroy();
        }
        return r;
    }

    getSelected(): string[] {
        return [...this.selected];
    }

    clearSelected() {
        this.selected.clear();
        this.refreshSelectionVisual();
    }

    setCards(ids: string[]) {
        // UI: high → low left→right (大王…3), rightmost on top
        this.cards = sortCards(ids, true);
        this.selected.clear();
        this.rebuild();
    }

    selectOnly(ids: string[]) {
        this.selected = new Set(ids);
        this.refreshSelectionVisual();
    }

    private rebuild() {
        if (!this.root) return;
        for (const child of [...this.root.children]) {
            child.removeFromParent();
            child.destroy();
        }

        const n = this.cards.length;
        if (n === 0) return;

        const total = (n - 1) * STEP + CARD_W;
        const x0 = -total / 2 + CARD_W / 2;

        this.cards.forEach((id, i) => {
            const node = CardNode.create(id, 'hand');
            this.root!.addChild(node);
            node.setPosition(x0 + i * STEP, 0, 0);
            // right card on top
            node.setSiblingIndex(i);

            CardNode.ensureButton(node);
            node.on(NodeEventType.TOUCH_END, (e: EventTouch) => {
                e.propagationStopped = true;
                this.toggle(id);
            });
        });
    }

    private toggle(id: string) {
        if (this.selected.has(id)) this.selected.delete(id);
        else this.selected.add(id);
        this.refreshSelectionVisual();
    }

    private refreshSelectionVisual() {
        if (!this.root) return;
        for (const child of this.root.children) {
            const cn = child.getComponent(CardNode);
            if (!cn) continue;
            cn.setSelected(this.selected.has(cn.cardId), SELECT_LIFT);
        }
    }
}
