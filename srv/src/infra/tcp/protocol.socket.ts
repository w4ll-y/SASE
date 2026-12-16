export type RegisterMessage = {
  cmd: "REGISTRAR";
  tipo: string;
  numero: number;
  ts: string;
};

export type NextMessage = {
  cmd: "PROXIMA";
  ta: string;
};

export type RegisterTvMessage = {
  cmd: "REGISTRAR_TV";
};

export type Message =
  | RegisterMessage
  | NextMessage
  | RegisterTvMessage;

export type RegisterResponse = {
  status: "ok";
  seaValue: string;
  instantDate: string;
};

export type NextResponse = {
  status: "ok";
  seaValue: string;
  instantDate: string;
  ta: string;
};

export type EmptyResponse = {
  status: "vazio";
};

export type ErrorResponse = {
  status: "error";
  value: string;
};

export type Response =
  | RegisterResponse
  | NextResponse
  | EmptyResponse
  | ErrorResponse;

export type CallEvent = {
  evt: "CHAMADA";
  sea: string;
  ta: string;
  instantDate: string;
};

export type Event = CallEvent;

function isObject(value: unknown): value is Record<string, unknown> {
  return typeof value === "object" && value !== null && !Array.isArray(value);
}

function isRegisterMessage(
  value: Record<string, unknown>
): value is RegisterMessage {
  return (
    value.cmd === "REGISTRAR" &&
    typeof value.tipo === "string" &&
    typeof value.numero === "number" &&
    typeof value.ts === "string"
  );
}

function isNextMessage(
  value: Record<string, unknown>
): value is NextMessage {
  return value.cmd === "PROXIMA" && typeof value.ta === "string";
}

function isRegisterTvMessage(
  value: Record<string, unknown>
): value is RegisterTvMessage {
  return value.cmd === "REGISTRAR_TV";
}

function isMessage(value: unknown): value is Message {
  if (!isObject(value)) {
    return false;
  }

  return (
    isRegisterMessage(value) ||
    isNextMessage(value) ||
    isRegisterTvMessage(value)
  );
}

export function parse(line: string): Message | null {
  try {
    const value: unknown = JSON.parse(line);

    if (!isMessage(value)) {
      return null;
    }

    return value;
  } catch {
    return null;
  }
}

export function serialize(obj: Response | Event): string {
  return `${JSON.stringify(obj)}\n`;
}
