import type { ServiceQueue } from "../../../domain/entities/service-queue.entity.ts";
import type { UseCase } from "../../../shared/usecase.ts";

export interface NextSeaInput {
    ta: string,
}

export interface NextSeaResponse {
    value: string,
    sendedAt: string
}

export class NextSeaUseCase implements UseCase<NextSeaInput, NextSeaResponse> {
    private serviceQueue: ServiceQueue;

    constructor (serviceQueue: ServiceQueue) {
        this.serviceQueue = serviceQueue;
    }

    async execute(input: NextSeaInput): Promise<NextSeaResponse> {
        const sea = this.serviceQueue.next(input.ta);

        return {
            value: sea?.value ?? "",
            sendedAt: sea?.sendedAt?.toISOString() ?? ""
        }
    }
}