import type { ResponseObject } from "../../shared/response-object.ts";

export class SrvError extends Error {
    readonly statusCode: number;
    readonly instant: Date;

    constructor(
        message: string,
        statusCode: number = 500,
        instant: Date = new Date()
    ) {
        super(message);
        this.statusCode = statusCode;
        this.instant = instant;
    }

    toResponseObject(): ResponseObject {
        return {
            status: "error",
            value: this.message,
            instant: this.instant.toISOString()
        }
    }
}
