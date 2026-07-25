import { Node, SpriteFrame, UITransform, _decorator, Component, resources } from 'cc';
import { DESIGN_W } from '../core/Constants';
import { svgToCocos } from '../core/Coord';
import { showToast } from '../core/Toast';
import { GameState } from '../game/GameState';
import { aiDecide } from '../game/LocalAI';
import { hint } from '../game/Rules';
import { NetClient } from '../net/NetClient';
import { getMatchInfo, isOnlineTable } from '../net/Session';
import { CardNode } from './CardNode';
import { HandController } from './HandController';

const { ccclass } = _decorator;

const STATIC_HIDE_PREFIXES = ['hand_', 'play_', 'bottom_', 'tag_three', 'tag_bottom'];

@ccclass('TableGameController')
export class TableGameController extends Component {
    private canvas: Node | null = null;
    private state = new GameState();
    private hand = new HandController();
    private playRoot: Node | null = null;
    private bottomRoot: Node | null = null;
    private online = false;
    private mySeat = 0;
    private currentSeat = 0;
    private canPass = false;
    private myHand: string[] = [];
    private lastPlayCards: string[] | null = null;
    private phasePlaying = true;

    bind(canvas: Node) {
        this.canvas = canvas;
        this.online = isOnlineTable();
        this.hideStaticCardArt(canvas);
        this.hand.ensureRoot(canvas);
        const playPos = svgToCocos(0, 332, DESIGN_W, 168);
        const bottomPos = svgToCocos(0, 104, DESIGN_W, 168);
        this.playRoot = this.ensureLayer(canvas, 'DynPlay', 0, playPos.y);
        this.bottomRoot = this.ensureLayer(canvas, 'DynBottom', 0, bottomPos.y);
        this.playRoot.setSiblingIndex(canvas.children.length - 1);
        this.bottomRoot.setSiblingIndex(canvas.children.length - 1);
        canvas.getChildByName('DynHand')?.setSiblingIndex(canvas.children.length - 1);

        resources.preloadDir('cards', SpriteFrame, (err) => {
            if (err) console.warn('[TableGame] preload cards', err);
            if (this.online) this.startOnline();
            else this.startLocal();
        });
    }

    private startLocal() {
        this.state.on((ev, payload) => this.onLocalEvent(ev, payload));
        this.state.startLocalDemo();
    }

    private startOnline() {
        const info = getMatchInfo();
        this.mySeat = info?.seat ?? 0;
        NetClient.setRoomId(info?.roomId ?? null);
        NetClient.setHandler((op, data) => this.onNet(op, data));
        NetClient.send('RoomReady', {});
        this.toast(`联网对局 · 座位${this.mySeat}`);
    }

    onHint() {
        if (this.online) {
            if (!this.ensureOnlineTurn()) return;
            const prev = null; // server-side tip: local heuristic from lastPlayCards not full pattern
            const cards = hint(this.myHand, null);
            // better: tip only when free lead; when following try tip with recognize of last — keep simple
            if (this.lastPlayCards && this.canPass) {
                this.toast('跟牌请自行选择或点不出');
                return;
            }
            if (!cards) {
                this.toast('无提示');
                return;
            }
            this.hand.selectOnly(cards);
            return;
        }
        if (!this.ensureLocalTurn()) return;
        const cards = this.state.hintFor(0);
        if (!cards) {
            this.toast(this.state.canPass() ? '没有大过的牌，可点不出' : '无提示');
            return;
        }
        this.hand.selectOnly(cards);
        this.toast('已提示');
    }

    onPass() {
        if (this.online) {
            if (!this.ensureOnlineTurn()) return;
            if (!this.canPass) {
                this.toast('必须出牌');
                return;
            }
            NetClient.send('Pass', {});
            return;
        }
        if (!this.ensureLocalTurn()) return;
        const r = this.state.pass(0);
        if (!r.ok) this.toast(r.msg || '不能不出');
    }

    onPlay() {
        if (this.online) {
            if (!this.ensureOnlineTurn()) return;
            const sel = this.hand.getSelected();
            if (!sel.length) {
                this.toast('请选择牌');
                return;
            }
            NetClient.send('Play', { cards: sel });
            return;
        }
        if (!this.ensureLocalTurn()) return;
        const sel = this.hand.getSelected();
        const r = this.state.play(0, sel);
        if (!r.ok) {
            this.toast(r.msg || '出牌失败');
            return;
        }
        this.hand.clearSelected();
    }

    private ensureLocalTurn(): boolean {
        if (this.state.phase !== 'Playing') {
            this.toast('本局已结束');
            return false;
        }
        if (this.state.currentSeat !== 0) {
            this.toast('对方出牌中…');
            return false;
        }
        return true;
    }

    private ensureOnlineTurn(): boolean {
        if (!this.phasePlaying) {
            this.toast('本局已结束');
            return false;
        }
        if (this.currentSeat !== this.mySeat) {
            this.toast('对方出牌中…');
            return false;
        }
        return true;
    }

    private onNet(op: string, data: any) {
        if (op === 'Deal') {
            this.myHand = data.hand || [];
            this.hand.setCards(this.myHand);
            this.renderCards(this.bottomRoot!, data.bottom || [], 'bottom');
            this.clearPlay();
            this.toast(data.landlord === this.mySeat ? '你是地主' : '农民开战');
        } else if (op === 'Turn') {
            this.currentSeat = data.seat;
            this.canPass = !!data.canPass;
            if (data.seat === this.mySeat) this.toast(this.canPass ? '轮到你（可不出）' : '轮到你出牌');
        } else if (op === 'PlayBroadcast') {
            if (data.clearTable) {
                this.clearPlay();
                this.lastPlayCards = null;
                return;
            }
            if (data.pass) {
                if (data.seat !== this.mySeat) this.toast(`座位${data.seat} 不出`);
                return;
            }
            const cards = data.cards || [];
            this.lastPlayCards = cards;
            this.renderCards(this.playRoot!, cards, 'play');
            if (data.seat === this.mySeat) {
                for (const c of cards) {
                    const i = this.myHand.indexOf(c);
                    if (i >= 0) this.myHand.splice(i, 1);
                }
                this.hand.setCards(this.myHand);
                this.hand.clearSelected();
            } else {
                this.toast(`座位${data.seat} 出了 ${cards.length} 张`);
            }
        } else if (op === 'Settle') {
            this.phasePlaying = false;
            const win =
                data.winnerSeat === this.mySeat
                    ? '你赢了！'
                    : `座位${data.winnerSeat} 获胜`;
            const delta = data.delta?.[this.mySeat] ?? 0;
            this.toast(`${win} 金币 ${delta >= 0 ? '+' : ''}${delta}`);
        } else if (op === 'Error') {
            this.toast(data.msg || '错误');
        }
    }

    private onLocalEvent(ev: string, payload: any) {
        if (ev === 'deal') {
            this.hand.setCards(payload.selfHand);
            this.renderCards(this.bottomRoot!, payload.bottom, 'bottom');
            this.clearPlay();
            this.toast('本地开局：你是地主，先出');
        } else if (ev === 'play') {
            this.renderCards(this.playRoot!, payload.cards, 'play');
            if (payload.seat === 0) this.hand.setCards(this.state.hands[0]);
            else this.toast(`座位${payload.seat} 出了 ${payload.cards.length} 张`);
        } else if (ev === 'pass') {
            if (payload.seat !== 0) this.toast(`座位${payload.seat} 不出`);
        } else if (ev === 'clearTable') {
            this.clearPlay();
        } else if (ev === 'turn') {
            if (payload.seat !== 0) this.scheduleAi(payload.seat);
        } else if (ev === 'settle') {
            const win = payload.winner === 0 ? '你赢了！' : `座位${payload.winner} 获胜`;
            this.toast(win);
        }
    }

    private scheduleAi(seat: number) {
        this.unscheduleAllCallbacks();
        this.scheduleOnce(() => {
            if (this.state.phase !== 'Playing' || this.state.currentSeat !== seat) return;
            const d = aiDecide(this.state, seat);
            if (d.action === 'play' && d.cards) this.state.play(seat, d.cards);
            else this.state.pass(seat);
        }, 0.7);
    }

    private renderCards(root: Node, ids: string[], kind: 'play' | 'bottom') {
        root.removeAllChildren();
        const cardW = 120;
        const step = kind === 'bottom' ? 134 : 120;
        const n = ids.length;
        if (!n) return;
        const total = (n - 1) * step + cardW;
        const x0 = -total / 2 + cardW / 2;
        ids.forEach((id, i) => {
            const node = CardNode.create(id, kind === 'bottom' ? 'bottom' : 'play');
            root.addChild(node);
            node.setPosition(x0 + i * step, 0, 0);
            node.setSiblingIndex(i);
        });
    }

    private clearPlay() {
        this.playRoot?.removeAllChildren();
    }

    private ensureLayer(canvas: Node, name: string, x: number, y: number) {
        let n = canvas.getChildByName(name);
        if (!n) {
            n = new Node(name);
            canvas.addChild(n);
            n.addComponent(UITransform).setContentSize(DESIGN_W, 200);
        }
        n.setPosition(x, y, 0);
        return n;
    }

    private hideStaticCardArt(canvas: Node) {
        for (const child of canvas.children) {
            if (STATIC_HIDE_PREFIXES.some((p) => child.name.startsWith(p))) child.active = false;
        }
    }

    private toast(msg: string) {
        if (this.canvas) showToast(this.canvas, msg);
        else console.log('[TableGame]', msg);
    }

    onDestroy() {
        if (this.online) NetClient.setHandler(null);
    }
}
