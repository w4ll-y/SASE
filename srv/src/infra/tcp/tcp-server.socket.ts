import net from "node:net";
import readline from "node:readline";
import { ValidationError } from "../../domain/error/sea.error.ts";
import type { CommandRouter } from "./command-router.socket.ts";
import type { Response } from "./protocol.socket.ts";
import { parse, serialize } from "./protocol.socket.ts";
import type { TvRegistry } from "./tv-registry.socket.ts";

export class TcpServer {
  private readonly server: net.Server;
  private readonly router: CommandRouter;
  private readonly tvRegistry: TvRegistry;
  private readonly connections: Set<net.Socket>;

  constructor(router: CommandRouter, tvRegistry: TvRegistry) {
    this.router = router;
    this.tvRegistry = tvRegistry;
    this.connections = new Set<net.Socket>();
    this.server = net.createServer((socket: net.Socket) => {
      this.handleConnection(socket);
    });

    this.server.on("error", (error: Error) => {
      const code = (error as NodeJS.ErrnoException).code;

      if (code === "EADDRINUSE") {
        console.error(`SRV: porta já está em uso (${error.message})`);
      } else {
        console.error(
          `SRV: erro no servidor (${code ?? "desconhecido"}): ${error.message}`
        );
      }

      process.exitCode = 1;
    });
  }

  private handleConnection(socket: net.Socket): void {
    const origin = `${socket.remoteAddress ?? "desconhecido"}:${socket.remotePort ?? "?"}`;
    this.connections.add(socket);
    console.log(`SRV: conexão aberta com ${origin}`);

    socket.on("error", (error: Error) => {
      console.error(`SRV: erro no socket ${origin}: ${error.message}`);
      this.tvRegistry.remove(socket);
      this.connections.delete(socket);
      socket.destroy();
    });

    socket.on("close", () => {
      this.tvRegistry.remove(socket);
      this.connections.delete(socket);
      console.log(`SRV: conexão fechada com ${origin}`);
    });

    const reader = readline.createInterface({ input: socket });

    reader.on("line", async (line: string) => {
      try {
        if (line.trim() === "") {
          return;
        }

        const message = parse(line);

        if (message === null) {
          this.send(socket, { status: "error", value: "mensagem inválida" });
          return;
        }

        if (message.cmd === "REGISTRAR_TV") {
          this.tvRegistry.add(socket);
          return;
        }

        const response = await this.router.handle(message);
        this.send(socket, response);
      } catch (error) {
        if (error instanceof ValidationError) {
          const reason =
            "message" in error && typeof error.message === "string"
              ? error.message
              : error.detail;
          this.send(socket, { status: "error", value: reason });
          return;
        }

        const detail = error instanceof Error ? error.message : String(error);
        console.error(`SRV: erro ao processar linha de ${origin}: ${detail}`);
        this.send(socket, { status: "error", value: "erro interno" });
      }
    });
  }

  private send(socket: net.Socket, response: Response): void {
    if (socket.destroyed) {
      return;
    }

    try {
      socket.write(serialize(response));
    } catch (error) {
      const detail = error instanceof Error ? error.message : String(error);
      console.error(`SRV: erro ao escrever resposta: ${detail}`);
      socket.destroy();
    }
  }

  listen(port: number, host?: string): void {
    const onListening = (): void => {
      console.log(`SRV ouvindo em ${host ?? "0.0.0.0"}:${port}`);
    };

    if (host === undefined) {
      this.server.listen(port, onListening);
    } else {
      this.server.listen(port, host, onListening);
    }
  }

  close(): void {
    for (const socket of this.connections) {
      socket.destroy();
    }

    this.connections.clear();

    if (this.server.listening) {
      this.server.close();
    }
  }
}
