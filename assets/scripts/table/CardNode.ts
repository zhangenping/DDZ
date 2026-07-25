import {
    Button,
    Color,
    Node,
    Sprite,
    SpriteFrame,
    UITransform,
    _decorator,
    Component,
    resources,
} from 'cc';

const { ccclass } = _decorator;

export type CardKind = 'hand' | 'play' | 'bottom';

const SIZE: Record<CardKind, { w: number; h: number }> = {
    hand: { w: 180, h: 252 },
    play: { w: 120, h: 168 },
    bottom: { w: 120, h: 168 },
};

@ccclass('CardNode')
export class CardNode extends Component {
    cardId = '';
    selected = false;

    static create(id: string, kind: CardKind = 'hand'): Node {
        const n = new Node(`card_${id}`);
        const { w, h } = SIZE[kind];
        n.addComponent(UITransform).setContentSize(w, h);

        const sp = n.addComponent(Sprite);
        sp.sizeMode = Sprite.SizeMode.CUSTOM;
        sp.type = Sprite.Type.SIMPLE;
        sp.color = Color.WHITE;

        const folder = kind === 'hand' ? 'hand' : 'play';
        const apply = (sf: SpriteFrame) => {
            if (!n.isValid) return;
            const s = n.getComponent(Sprite)!;
            s.spriteFrame = sf;
            // keep full artboard card, no trim crop
            (sf as any).packable = true;
            s.sizeMode = Sprite.SizeMode.CUSTOM;
            n.getComponent(UITransform)!.setContentSize(w, h);
        };

        // Creator 3: texture under resources → path/spriteFrame
        resources.load(`cards/${folder}/${id}/spriteFrame`, SpriteFrame, (err, sf) => {
            if (!err && sf) {
                apply(sf);
                return;
            }
            resources.load(`cards/${folder}/${id}`, SpriteFrame, (err2, sf2) => {
                if (!err2 && sf2) apply(sf2);
                else console.warn('[CardNode] load fail', `cards/${folder}/${id}`, err || err2);
            });
        });

        const cn = n.addComponent(CardNode);
        cn.cardId = id;
        return n;
    }

    setSelected(on: boolean, lift = 44) {
        this.selected = on;
        const p = this.node.position;
        this.node.setPosition(p.x, on ? lift : 0, p.z);
    }

    static ensureButton(n: Node): Button {
        let btn = n.getComponent(Button);
        if (!btn) btn = n.addComponent(Button);
        btn.transition = Button.Transition.NONE;
        btn.target = n;
        btn.interactable = true;
        return btn;
    }
}
