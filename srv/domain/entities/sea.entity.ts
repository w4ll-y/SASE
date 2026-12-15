export enum SEAType {
    PREFERENCIAL = "P",
    NORMAL = "N"
}

export enum SEAStatus {
    PENDENTE = 0,
    EM_ANDAMENTO = 1,
    CONCLUIDO = 2,
    CANCELADO = 3
}

export class SEA {
    private constructor(
        private type: SEAType,
        private index: number,
        private status: SEAStatus = SEAStatus.CONCLUIDO,
        private instantDate: Date = new Date()
    ) {}

    static create(type: SEAType, index: number, status?: SEAStatus): SEA {
        return new SEA(type, index, status);
    }

    static createFromValue(value: string, status?: SEAStatus): SEA {
        if (value.length != 2)
            throw new Error("Valor da senha é inválida!")

        const typeValue = value.slice(0, 1);
        const indexValue = Number(value.slice(1));

        if (!SEA.isTypeValid(typeValue) || !Number.isInteger(indexValue))
            throw new Error("Valor da senha é inválida!")

        return new SEA(typeValue as SEAType, indexValue, status);
    }

    private static isTypeValid(typeValue: string): boolean {
        return Object.values(SEAType).includes(typeValue as SEAType);
    }

    public isPreferencial(): boolean {
        return this.type === SEAType.PREFERENCIAL;
    }

    public getInstant(): Date {
        return this.instantDate;
    }

    public getStatus(): SEAStatus {
        return this.status;
    }

    public get value(): string {
        return this.type + this.index;
    }
}