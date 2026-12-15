import { SrvError } from "./error";

export class ValidationError extends SrvError {
    constructor(
        readonly detail: string
    ) {
        const message = `Valor da senha é inválida: ${detail}.`;

        super(message, 400);
    }
}