import {
    Button,
    JsonAsset,
    Node,
    Sprite,
    SpriteFrame,
    UITransform,
    resources,
    Layers,
} from 'cc';
import { svgToCocos } from '../core/Coord';

export interface WidgetInfo {
    name: string;
    file?: string;
    x: number;
    y: number;
    w: number;
    h: number;
    group?: string;
}

export type WidgetClickMap = Record<string, () => void>;

function loadSpriteFrame(folder: string, name: string): Promise<SpriteFrame | null> {
    const paths = [`${folder}/${name}/spriteFrame`, `${folder}/${name}`];
    return new Promise((resolve) => {
        const tryAt = (i: number) => {
            if (i >= paths.length) {
                resolve(null);
                return;
            }
            resources.load(paths[i], SpriteFrame, (err, sf) => {
                if (!err && sf) resolve(sf);
                else tryAt(i + 1);
            });
        };
        tryAt(0);
    });
}

/**
 * Build UI layers from layout JSON + resources/{folder}/*.png
 * Coordinates match SVG / widgets.json (top-left origin).
 */
export class LayoutBuilder {
    static loadWidgets(jsonPath: string): Promise<WidgetInfo[]> {
        return new Promise((resolve, reject) => {
            resources.load(jsonPath, JsonAsset, (err, asset) => {
                if (err || !asset) {
                    reject(err || new Error(`load json fail: ${jsonPath}`));
                    return;
                }
                resolve(asset.json as WidgetInfo[]);
            });
        });
    }

    static async build(
        parent: Node,
        folder: string,
        jsonPath: string,
        clicks?: WidgetClickMap,
    ): Promise<Map<string, Node>> {
        const widgets = await this.loadWidgets(jsonPath);
        const frames = await Promise.all(
            widgets.map(async (w) => ({ name: w.name, sf: await loadSpriteFrame(folder, w.name) })),
        );
        const spriteMap = new Map(frames.map((f) => [f.name, f.sf]));

        let ok = 0;
        let miss = 0;
        const nodes = new Map<string, Node>();
        let z = 0;
        for (const w of widgets) {
            const sf = spriteMap.get(w.name);
            if (!sf) {
                miss++;
                console.warn(`[LayoutBuilder] missing sprite: ${folder}/${w.name}`);
                continue;
            }
            ok++;
            const node = new Node(w.name);
            node.layer = Layers.Enum.UI_2D;
            parent.addChild(node);

            const ut = node.addComponent(UITransform);
            ut.setAnchorPoint(0.5, 0.5);
            ut.setContentSize(w.w, w.h);

            const sp = node.addComponent(Sprite);
            sp.sizeMode = Sprite.SizeMode.CUSTOM;
            sp.spriteFrame = sf;
            sp.type = Sprite.Type.SIMPLE;

            const pos = svgToCocos(w.x, w.y, w.w, w.h);
            node.setPosition(pos.x, pos.y, 0);
            node.setSiblingIndex(z++);

            const handler = clicks?.[w.name];
            if (handler) {
                const btn = node.addComponent(Button);
                btn.transition = Button.Transition.NONE;
                node.on(Button.EventType.CLICK, () => handler(), node);
            }

            nodes.set(w.name, node);
        }
        console.log(`[LayoutBuilder] ${folder}: ok=${ok} miss=${miss} total=${widgets.length}`);
        return nodes;
    }
}
