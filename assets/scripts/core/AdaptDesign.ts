import { _decorator, Component, Director, Node, ResolutionPolicy, director, find, view } from 'cc';
import { DESIGN_H, DESIGN_W } from './Constants';

const { ccclass, executionOrder } = _decorator;

/**
 * Always SHOW_ALL for 1920×1080 design.
 * FIXED_WIDTH / EXACT_FIT will crop top/bottom (dock/menu disappear) — avoid them.
 */
@ccclass('AdaptDesign')
@executionOrder(-100)
export class AdaptDesign extends Component {
    private _done = false;

    onLoad() {
        this.apply('onLoad');
    }

    start() {
        this.apply('start');
    }

    update() {
        // Editor/simulator sometimes resets policy after first frames
        if (!this._done) {
            this.apply('update');
            this._done = true;
        }
    }

    onEnable() {
        view.on('canvas-resize', this.onResize, this);
    }

    onDisable() {
        view.off('canvas-resize', this.onResize, this);
    }

    private onResize = () => this.apply('resize');

    private apply(from: string) {
        view.setDesignResolutionSize(DESIGN_W, DESIGN_H, ResolutionPolicy.SHOW_ALL);
        const vis = view.getVisibleSize();
        const frame = view.getFrameSize();
        console.log(
            `[AdaptDesign/${from}] SHOW_ALL design=${DESIGN_W}x${DESIGN_H}` +
                ` visible=${vis.width.toFixed(0)}x${vis.height.toFixed(0)}` +
                ` frame=${frame.width.toFixed(0)}x${frame.height.toFixed(0)}`,
        );
    }
}

director.on(Director.EVENT_AFTER_SCENE_LAUNCH, () => {
    const scene = director.getScene();
    if (!scene) return;
    const canvas = find('Canvas') || scene.getChildByName('Canvas');
    if (!canvas) return;
    let root = canvas.getChildByName('GameRoot');
    if (!root) {
        root = new Node('GameRoot');
        canvas.addChild(root);
        root.setSiblingIndex(0);
    }
    if (!root.getComponent(AdaptDesign)) root.addComponent(AdaptDesign);
});

