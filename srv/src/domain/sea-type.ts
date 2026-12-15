import { ValidationError } from "./error/sea.error.ts";

export const SeaType = {
    PREFERENCIAL: "P",
    NORMAL: "N"
}

export type SeaType = typeof SeaType[keyof typeof SeaType];

export function isSeaTypeValid(typeValue: string): boolean {
    return Object.values(SeaType).includes(typeValue as SeaType);
}

export function assertSeaTypeValid(typeValue: string): void {
    if (!isSeaTypeValid(typeValue)) {
        throw new ValidationError(`tipo de senha inválido -> ${typeValue}`);
    }
}