import type { NotifyTvPort } from "../../application/ports/out/notify-tv.port.ts";
import type { NextSeaUseCase } from "../../application/usecases/sea/next.usecase.ts";
import type { RegisterSeaByTypeUseCase } from "../../application/usecases/sea/register-by-type.usecase.ts";
import { ValidationError } from "../../domain/error/sea.error.ts";
import type { Message, Response } from "./protocol.socket.ts";

export class CommandRouter {
  private readonly registerSea: RegisterSeaByTypeUseCase;
  private readonly nextSea: NextSeaUseCase;
  private readonly notifier?: NotifyTvPort;

  constructor(
    registerSea: RegisterSeaByTypeUseCase,
    nextSea: NextSeaUseCase,
    notifier?: NotifyTvPort
  ) {
    this.registerSea = registerSea;
    this.nextSea = nextSea;
    this.notifier = notifier;
  }

  async handle(message: Message): Promise<Response> {
    try {
      switch (message.cmd) {
        case "REGISTRAR": {
          const result = await this.registerSea.execute({
            type: message.tipo,
            ts: message.ts,
          });

          return {
            status: "ok",
            seaValue: result.value,
            instantDate: result.registeredAt,
          };
        }

        case "PROXIMA": {
          const result = await this.nextSea.execute({ ta: message.ta });

          if (result.value === "") {
            return { status: "vazio" };
          }

          const sendedAt =
            result.sendedAt === ""
              ? new Date()
              : new Date(result.sendedAt);

          this.notifier?.notify(result.value, sendedAt, message.ta);

          return {
            status: "ok",
            seaValue: result.value,
            instantDate: result.sendedAt === ""
              ? sendedAt.toISOString()
              : result.sendedAt,
            ta: message.ta,
          };
        }

        case "REGISTRAR_TV":
          // Tratado diretamente no TcpServer.
          return { status: "error", value: "mensagem inválida" };
      }
    } catch (error) {
      if (error instanceof ValidationError) {
        const reason =
          "message" in error && typeof error.message === "string"
            ? error.message
            : error.detail;
        return { status: "error", value: reason };
      }

      console.error("SRV: erro ao processar comando:", error);
      return { status: "error", value: "erro interno" };
    }
  }
}
