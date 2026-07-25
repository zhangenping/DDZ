import { Color, Label, Node, UIOpacity, UITransform, tween } from 'cc';
import { DESIGN_H } from './Constants';

/** Lightweight toast on Canvas (no prefab). */
export function showToast(canvas: Node, message: string, duration = 1.4) {
    const old = canvas.getChildByName('__toast__');
    if (old) old.destroy();

    const n = new Node('__toast__');
    canvas.addChild(n);
    const ut = n.addComponent(UITransform);
    ut.setContentSize(720, 56);
    n.setPosition(0, -DESIGN_H * 0.5 + 160, 0);

    const label = n.addComponent(Label);
    label.string = message;
    label.fontSize = 28;
    label.lineHeight = 36;
    label.color = new Color(255, 230, 140, 255);
    label.horizontalAlign = Label.HorizontalAlign.CENTER;
    label.verticalAlign = Label.VerticalAlign.CENTER;
    label.overflow = Label.Overflow.SHRINK;

    const opacity = n.addComponent(UIOpacity);
    opacity.opacity = 255;

    tween(opacity)
        .delay(duration)
        .to(0.25, { opacity: 0 })
        .call(() => n.destroy())
        .start();
}
