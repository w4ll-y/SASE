import { ValidationError } from "../error/sea.error.ts";
import { assertSeaTypeValid, SeaType } from "../sea-type.ts";

export const SeaStatus = {
  EM_ANDAMENTO: 1,
  ENVIADO: 2,
} as const;

export type SeaStatus = (typeof SeaStatus)[keyof typeof SeaStatus];

export class Sea {
    readonly type: SeaType;
    readonly index: number;
    readonly registeredAt: Date;
    readonly ts: string;
    private _status: SeaStatus = SeaStatus.EM_ANDAMENTO;
    private _sendedAt?: Date;
    private _ta?: string;

    private constructor(type: SeaType, index: number, registeredAt: Date, ts: string) {
        this.type = type;
        this.index = index;
        this.registeredAt = registeredAt;
        this.ts = ts;
    }

    static create(type: string, index: number, ts: string): Sea {
        assertSeaTypeValid(type);

        if (!Number.isInteger(index) || index < 1) {
            throw new ValidationError(`número de senha inválido -> ${index}`);
        }

        return new Sea(type as SeaType, index, new Date(), ts);
    }

    get status() { return this._status; }
    get sendedAt() { return this._sendedAt; }
    get ta() { return this._ta; }

    public isPreferencial(): boolean {
        return this.type === SeaType.PREFERENCIAL;
    }

    public get value(): string {
        return this.type + this.index;
    }

    public sended(instante: Date, ta: string): void {
        if (this._status === SeaStatus.ENVIADO) {
            throw new ValidationError(`senha já foi enviada anteriormente`);
        }

        this._sendedAt = instante;
        this._ta = ta;
        this._status = SeaStatus.ENVIADO;
    }
}