import type { NotifyTvPort } from "../../../application/ports/out/notify-tv.port.ts";
import type { TvRegistry } from "../tv-registry.socket.ts";
import { serialize } from "../protocol.socket.ts";
import type { Event } from "../protocol.socket.ts";

export class TcpTvNotifier implements NotifyTvPort {
  private readonly registry: TvRegistry;

  constructor(registry: TvRegistry) {
    this.registry = registry;
  }

  notify(seaValue: string, sendedAt: Date, ta: string): void {
    const event: Event = {
      evt: "CHAMADA",
      sea: seaValue,
      ta,
      instantDate: sendedAt.toISOString(),
    };
    const line = serialize(event);

    for (const socket of this.registry.all()) {
      if (socket.destroyed || socket.writable === false) {
        this.registry.remove(socket);
        continue;
      }

      try {
        socket.write(line, (error?: Error | null) => {
          if (error) {
            console.error(`SRV: erro ao notificar TV: ${error.message}`);
            this.registry.remove(socket);
            socket.destroy();
          }
        });
      } catch (error) {
        const detail = error instanceof Error ? error.message : String(error);
        console.error(`SRV: erro ao notificar TV: ${detail}`);
        this.registry.remove(socket);
        socket.destroy();
      }
    }
  }
}
