import {
    _decorator,
    Button,
    Component,
    Director,
    EventTouch,
    Node,
    NodeEventType,
    ResolutionPolicy,
    director,
    find,
    view,
} from 'cc';
import { DESIGN_H, DESIGN_W, Scenes } from '../core/Constants';
import { showToast } from '../core/Toast';
import { TableGameController } from './TableGameController';

const { ccclass } = _decorator;

@ccclass('TablePlayView')
export class TablePlayView extends Component {
    private game: TableGameController | null = null;

    onLoad() {
        view.setDesignResolutionSize(DESIGN_W, DESIGN_H, ResolutionPolicy.SHOW_ALL);
    }

    start() {
        const canvas = this.getCanvas();
        if (!canvas) {
            console.error('[TablePlayView] Canvas not found');
            return;
        }

        this.game = this.node.getComponent(TableGameController) || this.node.addComponent(TableGameController);
        this.game.bind(canvas);

        this.bind(canvas, 'hud_btn_close', () => this.onClose());
        this.bind(canvas, 'hud_btn_chat', () => showToast(canvas, '聊天 · 占位'));
        this.bind(canvas, 'btn_hint', () => this.game?.onHint());
        this.bind(canvas, 'btn_pass', () => this.game?.onPass());
        this.bind(canvas, 'btn_play', () => this.game?.onPlay());
        this.bind(canvas, 'dock_menu', () => showToast(canvas, '菜单 · 占位'));
        this.bind(canvas, 'dock_undo', () => showToast(canvas, '撤销 · 占位'));
        this.bind(canvas, 'dock_play', () => showToast(canvas, '托管 · 占位'));
        this.bind(canvas, 'dock_ff', () => showToast(canvas, '快进 · 占位'));
        this.bind(canvas, 'dock_setting', () => showToast(canvas, '设置 · 占位'));

        console.log('[TablePlayView] local game ready');
    }

    public onClose() {
        console.log('[Table] close → Lobby');
        director.loadScene(Scenes.Lobby, (err) => {
            if (err) console.error('[Table] load Lobby failed', err);
        });
    }

    private bind(canvas: Node, name: string, fn: () => void) {
        const n = canvas.getChildByName(name);
        if (!n) {
            console.warn('[TablePlayView] node missing:', name);
            return;
        }
        let btn = n.getComponent(Button);
        if (!btn) btn = n.addComponent(Button);
        btn.transition = Button.Transition.NONE;
        btn.interactable = true;
        btn.target = n;
        n.off(Button.EventType.CLICK);
        n.on(Button.EventType.CLICK, fn, this);
        n.off(NodeEventType.TOUCH_END);
        n.on(
            NodeEventType.TOUCH_END,
            (e: EventTouch) => {
                e.propagationStopped = true;
                fn();
            },
            this,
        );
        n.setSiblingIndex(canvas.children.length - 1);
    }

    private getCanvas(): Node | null {
        let p: Node | null = this.node;
        while (p) {
            if (p.name === 'Canvas') return p;
            p = p.parent;
        }
        return this.node.scene?.getChildByName('Canvas') ?? null;
    }
}

director.on(Director.EVENT_AFTER_SCENE_LAUNCH, () => {
    const scene = director.getScene();
    if (!scene) return;
    if ((scene.name || '') !== 'TablePlay') return;
    const canvas = find('Canvas') || scene.getChildByName('Canvas');
    if (!canvas) return;
    let root = canvas.getChildByName('GameRoot');
    if (!root) {
        root = new Node('GameRoot');
        canvas.addChild(root);
        root.setSiblingIndex(0);
    }
    if (!root.getComponent(TablePlayView)) {
        root.addComponent(TablePlayView);
        console.log('[TablePlayView] auto-mounted');
    }
});
