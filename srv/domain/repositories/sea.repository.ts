import { SEA, SEAStatus, SEAType } from "../entities/sea.entity";

export interface ListSeaInput {
    type?: SEAType,
    status?: SEAStatus,
    orderBy: ('instantDate' | 'index' | 'type')[]
}

export interface SeaRepository {
    listSeas(input: ListSeaInput): SEA[];
    
    getNextSea(type: SEAType): SEA;
    getLastSea(): SEA;

    save(sea: SEA): void;
    
    reset(): void;
}