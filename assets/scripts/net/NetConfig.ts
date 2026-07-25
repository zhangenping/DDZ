/**
 * 联网配置。
 * - local: 本机 `npm run dev`（127.0.0.1:9000）
 * - cloud: 云主机经 nginx:80 反代（安全组未放行 9000 时用这个）
 */
const USE_CLOUD = false;

const LOCAL = {
    httpBase: 'http://127.0.0.1:9000',
    wsBase: 'ws://127.0.0.1:9000/ddz',
};

const CLOUD = {
    httpBase: 'http://112.124.66.35',
    wsBase: 'ws://112.124.66.35/ddz',
};

export const NET = {
    ...(USE_CLOUD ? CLOUD : LOCAL),
    /** false = 经典斗仍走本地 GameState */
    onlineClassic: true,
};
