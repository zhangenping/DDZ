import {
    _decorator,
    Button,
    Component,
    Director,
    Input,
    Node,
    ResolutionPolicy,
    UITransform,
    Vec2,
    director,
    find,
    game,
    input,
    view,
} from 'cc';
import { DESIGN_H, DESIGN_W, Scenes } from '../core/Constants';
import { showToast } from '../core/Toast';
import { NET } from '../net/NetConfig';
import { NetClient } from '../net/NetClient';
import { getGuestKey, setMatchInfo, setOnlineTable, setSession } from '../net/Session';

const { ccclass } = _decorator;

/** SVG top-left → UI bottom-left design rects (1920×1080). */
const HOTSPOTS: Array<{ name: string; x: number; y: number; w: number; h: number; fn: string }> = [
    { name: 'lobby_mode_classic', x: 307, y: 1080 - 308 - 470, w: 313, h: 470, fn: 'onClassic' },
    { name: 'lobby_mode_happy', x: 638, y: 1080 - 308 - 470, w: 313, h: 470, fn: 'onHappy' },
    { name: 'lobby_mode_lai', x: 969, y: 1080 - 308 - 470, w: 313, h: 470, fn: 'onLai' },
    { name: 'lobby_mode_flash', x: 1300, y: 1080 - 308 - 470, w: 313, h: 470, fn: 'onFlash' },
    { name: 'lobby_btn_menu', x: 1846, y: 1080 - 20 - 56, w: 56, h: 56, fn: 'onMenu' },
];

@ccclass('LobbyView')
export class LobbyView extends Component {
    private _canvas: Node | null = null;
    private _busy = false;
    private _domHandler: ((ev: any) => void) | null = null;

    onLoad() {
        view.setDesignResolutionSize(DESIGN_W, DESIGN_H, ResolutionPolicy.SHOW_ALL);
        const selfUt = this.node.getComponent(UITransform);
        if (selfUt) selfUt.setContentSize(0, 0);
        this.node.setSiblingIndex(0);
    }

    start() {
        this._canvas = this.getCanvas();
        if (!this._canvas) {
            console.error('[LobbyView] Canvas not found');
            return;
        }

        for (const hs of HOTSPOTS) {
            this.wireButton(hs.name, () => (this as any)[hs.fn]());
        }

        input.on(Input.EventType.TOUCH_END, this.onPointer, this);
        input.on(Input.EventType.MOUSE_UP, this.onPointer, this);
        this.scheduleOnce(() => this.bindDomClick(), 0);
        console.log('[LobbyView] ready — click 经典斗 to enter TablePlay');
    }

    private bindDomClick() {
        const el = (game as any).canvas as any;
        if (!el || this._domHandler) return;
        this._domHandler = (ev: any) => {
            const design = this.clientToDesign(ev.clientX, ev.clientY, el);
            if (design) this.dispatchDesign(design.x, design.y);
        };
        el.addEventListener('click', this._domHandler);
    }

    onDestroy() {
        input.off(Input.EventType.TOUCH_END, this.onPointer, this);
        input.off(Input.EventType.MOUSE_UP, this.onPointer, this);
        const el = (game as any).canvas as any;
        if (el && this._domHandler) el.removeEventListener('click', this._domHandler);
    }

    private onPointer = (e: any) => {
        const ui = e.getUILocation ? (e.getUILocation() as Vec2) : null;
        if (ui) {
            this.dispatchDesign(ui.x, ui.y);
            return;
        }
        const screen = e.getLocation ? (e.getLocation() as Vec2) : null;
        if (!screen) return;
        for (const hs of HOTSPOTS) {
            const n = this._canvas?.getChildByName(hs.name);
            const ut = n?.getComponent(UITransform);
            if (ut && ut.hitTest(screen)) {
                (this as any)[hs.fn]();
                return;
            }
        }
    };

    private dispatchDesign(x: number, y: number) {
        for (const hs of HOTSPOTS) {
            if (x >= hs.x && x <= hs.x + hs.w && y >= hs.y && y <= hs.y + hs.h) {
                console.log('[LobbyView] hotspot', hs.name, x.toFixed(0), y.toFixed(0));
                (this as any)[hs.fn]();
                return;
            }
        }
    }

    private clientToDesign(clientX: number, clientY: number, el: any): { x: number; y: number } | null {
        const rect = el.getBoundingClientRect();
        if (rect.width < 1 || rect.height < 1) return null;
        const fx = (clientX - rect.left) / rect.width;
        const fy = (clientY - rect.top) / rect.height;
        const frame = view.getFrameSize();
        const designRatio = DESIGN_W / DESIGN_H;
        const frameRatio = frame.width / Math.max(frame.height, 1);
        let vx = 0;
        let vy = 0;
        let vw = frame.width;
        let vh = frame.height;
        if (frameRatio > designRatio) {
            vh = frame.height;
            vw = vh * designRatio;
            vx = (frame.width - vw) / 2;
        } else {
            vw = frame.width;
            vh = vw / designRatio;
            vy = (frame.height - vh) / 2;
        }
        const sx = fx * frame.width;
        const sy = fy * frame.height;
        if (sx < vx || sx > vx + vw || sy < vy || sy > vy + vh) return null;
        return {
            x: ((sx - vx) / vw) * DESIGN_W,
            y: (1 - (sy - vy) / vh) * DESIGN_H,
        };
    }

    public onClassic() {
        if (this._busy) return;
        this._busy = true;
        const canvas = this._canvas || this.getCanvas();
        if (NET.onlineClassic) {
            void this.enterOnlineClassic(canvas);
        } else {
            this.goTableLocal(canvas, '进入经典斗（本地）…');
        }
    }

    private async enterOnlineClassic(canvas: Node | null) {
        try {
            if (canvas) showToast(canvas, '连接服务器…');
            const guestKey = getGuestKey();
            const auth = await NetClient.guestLogin(guestKey);
            setSession({
                token: auth.token,
                userId: auth.userId,
                nickname: auth.nickname,
                coin: auth.coin,
                guestKey: auth.guestKey,
            });
            await NetClient.connect(auth.token);
            if (canvas) showToast(canvas, '匹配中…');

            await new Promise<void>((resolve, reject) => {
                const timer = setTimeout(() => reject(new Error('匹配超时')), 15000);
                NetClient.setHandler((op, data) => {
                    if (op === 'Error') {
                        clearTimeout(timer);
                        reject(new Error(data?.msg || '匹配失败'));
                        return;
                    }
                    if (op === 'MatchOK') {
                        clearTimeout(timer);
                        setMatchInfo({
                            roomId: data.roomId,
                            seat: data.seat,
                            players: data.players || [],
                        });
                        NetClient.setRoomId(data.roomId);
                        resolve();
                    }
                });
                NetClient.send('MatchJoin', { mode: 'classic' });
            });

            setOnlineTable(true);
            if (canvas) showToast(canvas, '匹配成功，进入对局…');
            director.loadScene(Scenes.TablePlay, (err) => {
                this._busy = false;
                if (err) {
                    console.error('[Lobby] loadScene failed', err);
                    if (canvas) showToast(canvas, '进入对局失败');
                }
            });
        } catch (e: any) {
            console.warn('[Lobby] online failed, fallback local', e);
            if (canvas) showToast(canvas, `联网失败，改本地：${e?.message || e}`);
            setOnlineTable(false);
            setMatchInfo(null);
            this.goTableLocal(canvas, '进入经典斗（本地）…');
        }
    }

    private goTableLocal(canvas: Node | null, tip: string) {
        setOnlineTable(false);
        if (canvas) showToast(canvas, tip);
        director.loadScene(Scenes.TablePlay, (err) => {
            this._busy = false;
            if (err) {
                console.error('[Lobby] loadScene TablePlay failed', err);
                if (canvas) showToast(canvas, '进入对局失败，看 Console');
            }
        });
    }

    public onHappy() {
        const c = this._canvas || this.getCanvas();
        if (c) showToast(c, '欢乐斗 · 敬请期待');
    }

    public onLai() {
        const c = this._canvas || this.getCanvas();
        if (c) showToast(c, '赖斗 · 敬请期待');
    }

    public onFlash() {
        const c = this._canvas || this.getCanvas();
        if (c) showToast(c, '闪斗 · 敬请期待');
    }

    public onMenu() {
        const c = this._canvas || this.getCanvas();
        if (c) showToast(c, '菜单 · 占位');
    }

    private wireButton(name: string, fn: () => void) {
        const canvas = this._canvas;
        if (!canvas) return;
        const n = canvas.getChildByName(name);
        if (!n) return;
        let btn = n.getComponent(Button);
        if (!btn) btn = n.addComponent(Button);
        btn.transition = Button.Transition.NONE;
        btn.interactable = true;
        btn.target = n;
        n.off(Button.EventType.CLICK);
        n.on(Button.EventType.CLICK, fn, this);
        if (name.startsWith('lobby_mode_')) {
            n.setSiblingIndex(canvas.children.length - 1);
        }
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

/** Scene JSON does not embed this script UUID — mount at runtime. */
director.on(Director.EVENT_AFTER_SCENE_LAUNCH, () => {
    const scene = director.getScene();
    if (!scene) return;
    const n = scene.name || '';
    if (n !== 'Lobby' && n !== 'scene-2d') return;
    const canvas = find('Canvas') || scene.getChildByName('Canvas');
    if (!canvas) return;
    let root = canvas.getChildByName('GameRoot');
    if (!root) {
        root = new Node('GameRoot');
        canvas.addChild(root);
        root.setSiblingIndex(0);
    }
    if (!root.getComponent(LobbyView)) {
        root.addComponent(LobbyView);
        console.log('[LobbyView] auto-mounted');
    }
});

