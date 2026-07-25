import { DESIGN_H, DESIGN_W } from './Constants';

/** SVG / Figma top-left → Cocos UI (anchor center, Canvas origin center) */
export function svgToCocos(sx: number, sy: number, w: number, h: number) {
    return {
        x: sx + w * 0.5 - DESIGN_W * 0.5,
        y: DESIGN_H * 0.5 - (sy + h * 0.5),
    };
}
