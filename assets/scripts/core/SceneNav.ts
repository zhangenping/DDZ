import { director } from 'cc';
import { Scenes } from './Constants';

export function goLobby() {
    console.log('[Nav] → Lobby');
    director.loadScene(Scenes.Lobby, (err) => {
        if (err) console.error('[Nav] load Lobby failed', err);
    });
}

export function goTablePlay() {
    console.log('[Nav] → TablePlay');
    director.loadScene(Scenes.TablePlay, (err) => {
        if (err) console.error('[Nav] load TablePlay failed', err);
    });
}
