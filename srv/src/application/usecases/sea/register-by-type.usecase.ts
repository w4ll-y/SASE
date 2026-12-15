import { Sea } from "../../../domain/entities/sea.entity.ts";
import type { ServiceQueue } from "../../../domain/entities/service-queue.entity.ts";
import { assertSeaTypeValid, SeaType } from "../../../domain/sea-type.ts";
import type { UseCase } from "../../../shared/usecase.ts";

export interface RegisterByTypeInput {
    type: string,
    ts: string
}

export interface RegisterByTypeResponse {
    value: string,
    registeredAt: string
}

export class RegisterSeaByTypeUseCase implements UseCase<RegisterByTypeInput, RegisterByTypeResponse> {
    private serviceQueue: ServiceQueue;

    constructor (
        serviceQueue: ServiceQueue
    ) {
        this.serviceQueue = serviceQueue;
    }

    async execute(input: RegisterByTypeInput): Promise<RegisterByTypeResponse> {
        assertSeaTypeValid(input.type);

        const lastSea = this.serviceQueue.last(input.type as SeaType);
        const index = lastSea ? lastSea.index + 1 : 1;

        const sea = Sea.create(input.type, index, input.ts);
        this.serviceQueue.register(sea);

        return {
            value: sea.value,
            registeredAt: sea.registeredAt.toISOString()
        }
    }
}