export type Envelope = {
  op: string;
  reqId?: string;
  roomId?: string;
  data?: any;
};

export function pack(op: string, data?: any, extra?: Partial<Envelope>): string {
  return JSON.stringify({ op, data: data ?? {}, ...extra });
}
