import { NET } from './NetConfig';

export type NetHandler = (op: string, data: any, raw?: any) => void;

/**
 * WebSocket client for ddz-server.
 * Browser preview uses global WebSocket.
 */
export class NetClient {
    private static ws: WebSocket | null = null;
    private static handler: NetHandler | null = null;
    private static token = '';
    private static roomId: string | null = null;

    static setHandler(h: NetHandler | null) {
        this.handler = h;
    }

    static async guestLogin(guestKey: string): Promise<{
        token: string;
        userId: string;
        nickname: string;
        coin: number;
        guestKey: string;
        wsUrl: string;
    }> {
        const res = await fetch(`${NET.httpBase}/auth/guest`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ guestKey }),
        });
        if (!res.ok) throw new Error(`auth/guest HTTP ${res.status}`);
        return res.json();
    }

    static connect(token: string): Promise<void> {
        this.close();
        this.token = token;
        const url = `${NET.wsBase}?token=${encodeURIComponent(token)}`;
        return new Promise((resolve, reject) => {
            try {
                const ws = new WebSocket(url);
                this.ws = ws;
                const timer = setTimeout(() => {
                    reject(new Error('WS connect timeout'));
                    ws.close();
                }, 8000);
                ws.onopen = () => {
                    clearTimeout(timer);
                    console.log('[Net] connected', url);
                    resolve();
                };
                ws.onerror = () => {
                    clearTimeout(timer);
                    reject(new Error('WS connect error — 检查服务器是否启动'));
                };
                ws.onmessage = (ev) => {
                    try {
                        const msg = JSON.parse(String(ev.data));
                        if (msg.roomId) this.roomId = msg.roomId;
                        this.handler?.(msg.op, msg.data ?? {}, msg);
                    } catch (e) {
                        console.warn('[Net] bad message', e);
                    }
                };
                ws.onclose = () => {
                    console.log('[Net] closed');
                    this.ws = null;
                };
            } catch (e) {
                reject(e);
            }
        });
    }

    static send(op: string, data?: any) {
        if (!this.ws || this.ws.readyState !== WebSocket.OPEN) {
            console.warn('[Net] send while disconnected', op);
            return;
        }
        const body: any = { op, data: data ?? {} };
        if (this.roomId) body.roomId = this.roomId;
        this.ws.send(JSON.stringify(body));
    }

    static setRoomId(id: string | null) {
        this.roomId = id;
    }

    static close() {
        if (this.ws) {
            try {
                this.ws.close();
            } catch {
                /* */
            }
        }
        this.ws = null;
    }

    static isConnected() {
        return !!this.ws && this.ws.readyState === WebSocket.OPEN;
    }
}
