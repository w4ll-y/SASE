import type { Socket } from "node:net";

export class TvRegistry {
  private readonly tvs: Set<Socket>;

  constructor() {
    this.tvs = new Set<Socket>();
  }

  add(socket: Socket): void {
    this.tvs.add(socket);
  }

  remove(socket: Socket): void {
    this.tvs.delete(socket);
  }

  all(): Set<Socket> {
    return this.tvs;
  }
}
