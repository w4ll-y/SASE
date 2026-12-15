import { RegisterSeaByTypeUseCase } from "./application/usecases/sea/register-by-type.usecase.ts";
import { NextSeaUseCase } from "./application/usecases/sea/next.usecase.ts";
import { ServiceQueue } from "./domain/entities/service-queue.entity.ts";
import { TcpTvNotifier } from "./infra/tcp/adapters/tcp-tv-notifier.socket.ts";
import { CommandRouter } from "./infra/tcp/command-router.socket.ts";
import { TcpServer } from "./infra/tcp/tcp-server.socket.ts";
import { TvRegistry } from "./infra/tcp/tv-registry.socket.ts";

const queue = new ServiceQueue();
const tvRegistry = new TvRegistry();
const notifier = new TcpTvNotifier(tvRegistry);

const registerSea = new RegisterSeaByTypeUseCase(queue);
const nextSea = new NextSeaUseCase(queue);

const router = new CommandRouter(registerSea, nextSea, notifier);
const server = new TcpServer(router, tvRegistry);

server.listen(5000);
