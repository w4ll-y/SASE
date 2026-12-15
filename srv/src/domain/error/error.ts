import { ResponseObject } from "../../shared/response-object";

export class SrvError extends Error {
    constructor(
        readonly message: string,
        readonly statusCode: number = 500,
        readonly instant: Date = new Date()
    ) {
        super(message);
    }

    toResponseObject(): ResponseObject {
        return {
            status: "error",
            value: this.message,
            instant: this.instant.toISOString()
        }
    }
}