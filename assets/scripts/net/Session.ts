export type SessionData = {
    token: string;
    userId: string;
    nickname: string;
    coin: number;
    guestKey: string;
};

export type MatchInfo = {
    roomId: string;
    seat: number;
    players: Array<{ seat: number; userId: string; name: string; coin: number; isBot?: boolean }>;
};

let session: SessionData | null = null;
let matchInfo: MatchInfo | null = null;
let onlineTable = false;

const GUEST_KEY = 'ddz_guest_key';

export function getGuestKey(): string {
    try {
        let k = localStorage.getItem(GUEST_KEY);
        if (!k) {
            k = `gk_${Date.now().toString(36)}_${Math.random().toString(36).slice(2, 10)}`;
            localStorage.setItem(GUEST_KEY, k);
        }
        return k;
    } catch {
        return `gk_${Date.now()}`;
    }
}

export function setSession(s: SessionData) {
    session = s;
}

export function getSession() {
    return session;
}

export function setMatchInfo(m: MatchInfo | null) {
    matchInfo = m;
}

export function getMatchInfo() {
    return matchInfo;
}

export function setOnlineTable(on: boolean) {
    onlineTable = on;
}

export function isOnlineTable() {
    return onlineTable;
}
