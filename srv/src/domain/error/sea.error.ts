import { SrvError } from "./error.ts";

export class ValidationError extends SrvError {
    readonly detail: string;

    constructor(detail: string) {
        const message = `Valor da senha é inválida: ${detail}.`;
        super(message, 400);
        this.detail = detail;
    }
}
