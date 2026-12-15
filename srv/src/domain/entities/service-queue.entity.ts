import { SeaType as SeaTypeEnum, type SeaType } from "../sea-type.ts";
import type { Sea } from "./sea.entity.ts";

export class ServiceQueue {
    private filaN: Sea[] = [];
    private filaP: Sea[] = [];
    private sequenceN: number = 0;
    private lastNormal: Sea | undefined;
    private lastPreferential: Sea | undefined;

    public register(sea: Sea): void {
        if (sea.isPreferencial()) {
            this.filaP.push(sea);
            this.lastPreferential = sea;
        } else {
            this.filaN.push(sea);
            this.lastNormal = sea;
        }
    }

    public next(ta: string): Sea | undefined {
        const nextIsP = this.sequenceN >= 2 && this.filaP.length > 0;
        let sea: Sea | undefined;

        if (nextIsP) {
            sea = this.filaP.shift();
            this.sequenceN = 0;
        } else {
            sea = this.filaN.shift();
            sea && this.sequenceN++;
        }

        sea && sea.sended(new Date(), ta);

        return sea;
    }

    public last(type: SeaType): Sea | undefined {
        return type === SeaTypeEnum.PREFERENCIAL
            ? this.lastPreferential
            : this.lastNormal;
    }
}