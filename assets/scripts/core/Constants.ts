/** Design canvas — keep in sync with artboards 1920×1080 */
export const DESIGN_W = 1920;
export const DESIGN_H = 1080;

export const Scenes = {
    Lobby: 'Lobby',
    TablePlay: 'TablePlay',
} as const;

export type SceneName = (typeof Scenes)[keyof typeof Scenes];
