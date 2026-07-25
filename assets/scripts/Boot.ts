/**
 * Auto-mount view scripts after each scene launch.
 * Scene files do NOT embed script UUIDs (avoids Missing Script errors).
 * Uses dynamic import to avoid circular deps with Constants/views.
 */
import { _decorator, Component, Director, Node, director, find } from 'cc';

const { ccclass } = _decorator;

function ensureRoot(canvas: Node): Node {
    let root = canvas.getChildByName('GameRoot');
    if (!root) {
        root = new Node('GameRoot');
        canvas.addChild(root);
        root.setSiblingIndex(0);
    }
    return root;
}

async function onSceneLaunch() {
    const scene = director.getScene();
    if (!scene) return;
    const canvas = find('Canvas') || scene.getChildByName('Canvas');
    if (!canvas) return;

    const root = ensureRoot(canvas);
    const name = scene.name || '';

    try {
        const { AdaptDesign } = await import('./core/AdaptDesign');
        if (!root.getComponent(AdaptDesign)) root.addComponent(AdaptDesign);

        if (name === 'Lobby' || name === 'scene-2d') {
            const { LobbyView } = await import('./lobby/LobbyView');
            if (!root.getComponent(LobbyView)) {
                root.addComponent(LobbyView);
                console.log('[Boot] LobbyView mounted');
            }
        } else if (name === 'TablePlay') {
            const { TablePlayView } = await import('./table/TablePlayView');
            if (!root.getComponent(TablePlayView)) {
                root.addComponent(TablePlayView);
                console.log('[Boot] TablePlayView mounted');
            }
        }
    } catch (e) {
        console.error('[Boot] mount failed', e);
    }
}

director.on(Director.EVENT_AFTER_SCENE_LAUNCH, () => {
    void onSceneLaunch();
});

@ccclass('Boot')
export class Boot extends Component {}

console.log('[Boot] auto-mount registered');
