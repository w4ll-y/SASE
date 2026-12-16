# SASE: Sistema de Atendimento por Senha Eletrônica

Projeto da disciplina de Sistemas Distribuídos do curso de Bacharelado em Sistemas de Informação do IFCE, campus Crato, orientado pelo professor Guilherme Esmeraldo.

O SASE é um sistema distribuído para gerenciar filas de atendimento ao público. Ele gera senhas eletrônicas, define a ordem de chamada e mostra em tempo real qual senha foi chamada e em qual terminal de atendimento.

## Arquitetura

O sistema tem quatro módulos independentes. Eles se comunicam por sockets TCP, trocando mensagens JSON em UTF-8, uma por linha (terminada em `\n`).

- **Servidor (SRV):** gera e registra as senhas, controla as filas normal e preferencial, informa os instantes de registro e de envio e avisa os TVs a cada chamada.
- **Terminal de Senhas (TS):** totem de autoatendimento onde o público gera senhas normais (`N`) ou preferenciais (`P`).
- **Terminal de Atendimento (TA):** tela do atendente, usada para pedir a próxima senha da fila.
- **Terminal de Visualização (TV):** painel público que mostra a senha chamada, o TA responsável e as últimas chamadas.

### Fluxo de comunicação

<img src="docs/fluxo.png" alt="Fluxo de comunicação entre os componentes do SASE" width="600">

> **Como implementamos o registro de senhas:** no desenho, o TS gera a senha (SEA) e a envia ao SRV (etapa 1). No nosso projeto, esse controle ficou todo no SRV. O TS só pede uma nova senha, informando o tipo (`N` ou `P`). O SRV consulta a última senha registrada daquele tipo, soma 1 ao índice, cria a nova senha, guarda na fila e devolve ao TS o valor gerado (`seaValue`) e o instante do registro (`instantDate`). Com isso, a numeração fica em um só lugar e continua consistente mesmo com vários TS conectados ao mesmo tempo. As demais etapas seguem o desenho.

### Mensagens

| Comando | Quem envia | Descrição |
|---|---|---|
| `REGISTRAR` | TS | Pede uma nova senha do tipo `N` ou `P`. O SRV responde com `seaValue` e `instantDate`. |
| `PROXIMA` | TA | Pede a próxima senha. O SRV responde com `seaValue`, `instantDate` e `ta`. |
| `REGISTRAR_TV` | TV | Registra a conexão para receber chamadas. |
| `CHAMADA` | SRV | Evento enviado a todos os TVs com a senha chamada e o TA que a solicitou. |

As senhas são geradas em ordem crescente (`N1`, `N2`, ..., `P1`, `P2`, ...). Na chamada, vale a regra de prioridade: a cada duas senhas normais, a próxima é preferencial, se houver.

Todos os módulos usam `127.0.0.1` e a porta `5000` por padrão. Os clientes permitem trocar o endereço e a porta nos arquivos de configuração.

## Módulos

### Servidor (SRV)

Fica na pasta `srv/`. Foi feito em TypeScript com arquitetura hexagonal:

- `srv/src/domain/`: entidades (`Sea`, `ServiceQueue`) e regras de negócio, como as filas normal e preferencial e a ordem de chamada.
- `srv/src/application/`: casos de uso (`RegisterSeaByTypeUseCase`, `NextSeaUseCase`) e a porta de saída para notificar os TVs.
- `srv/src/infra/tcp/`: camada de transporte TCP, com protocolo de mensagens, servidor, roteador de comandos, registro de TVs e notificador.
- `srv/src/main.ts`: monta as dependências e inicia o servidor.

Usa Node.js com execução nativa de TypeScript (*type stripping*), os módulos `node:net` e `node:readline`, o `pnpm` como gerenciador de pacotes e um `tsconfig` com `erasableSyntaxOnly` e `verbatimModuleSyntax`.

Para iniciar:

```bash
cd srv
pnpm install
pnpm start
```

O script `start` executa `node src/main.ts`. O servidor escuta na porta `5000` e mostra no console as conexões abertas e encerradas, além dos erros de socket e de servidor.

### Terminal de Senhas (TS)

Fica na pasta `ts/`. Foi feito em Python, com interface em Tkinter. A tela tem dois botões, **Senha Normal** e **Senha Preferencial**, e a requisição de rede roda em uma thread para não travar a interface.

- `ts/cliente_rede.py`: comunicação TCP com o SRV. Envia `{"cmd":"REGISTRAR","tipo":"N|P","numero":1,"ts":"TS1"}` e trata as respostas `ok` e `error`.
- `ts/main.py`: interface do totem, com um visor central para mostrar a senha recebida.

Usa Python 3.8 ou superior e as bibliotecas nativas `socket`, `json`, `threading` e `tkinter`. O identificador do terminal é definido pela variável `ts_identificador` em `ts/main.py`.

No Linux:

```bash
sudo apt update
sudo apt install python3-tk
cd ts
python3 main.py
```

No Windows:

```powershell
cd ts
python main.py
```

### Terminal de Atendimento (TA)

Fica na pasta `ta/`. Também é em Python com Tkinter. O botão **Próxima Senha** pede ao SRV a próxima senha da fila e mostra a senha chamada com o horário informado pelo servidor. A tela diferencia fila vazia de erro de verdade.

- `ta/main.py`: comunicação TCP, validação da resposta, controle da interface e as configurações `server_host`, `server_port` e `ta_identificador`.

Usa Python 3.8 ou superior e as bibliotecas nativas `socket`, `json`, `threading` e `tkinter`. Ajuste `server_host`, `server_port` e `ta_identificador` no início de `ta/main.py` de acordo com a rede e o guichê.

No Linux:

```bash
sudo apt update
sudo apt install python3-tk
python3 ta/main.py
```

No Windows:

```powershell
python ta/main.py
```

### Terminal de Visualização (TV)

Fica na pasta `tv/`. Foi feito em Python com Tkinter. A TV mantém uma conexão TCP aberta com o SRV, envia `{"cmd":"REGISTRAR_TV"}` ao conectar e fica escutando os eventos `CHAMADA`.

- `tv/cliente_rede.py`: conexão persistente, buffer de linhas para lidar com a fragmentação do TCP, filtro de eventos e reconexão automática a cada 3 segundos.
- `tv/main.py`: painel com a senha atual em destaque, o TA responsável, cor diferente para senhas preferenciais, alerta sonoro e histórico das últimas 6 chamadas.

Usa Python 3.8 ou superior e as bibliotecas nativas `socket`, `json`, `time`, `threading`, `typing` e `tkinter`.

No Linux:

```bash
sudo apt update
sudo apt install python3-tk
cd tv
python3 main.py
```

No Windows:

```powershell
cd tv
python main.py
```

Por padrão, a TV conecta em `127.0.0.1:5000`. Para usar o SRV em outra máquina, altere o IP e a porta na chamada de `escutar_servidor(...)` em `tv/main.py`, ou os valores padrão em `tv/cliente_rede.py`.

## Ordem de execução

1. Inicie o SRV: `cd srv && pnpm start`.
2. Inicie um ou mais TVs: `cd tv && python3 main.py`.
3. Inicie os TAs (`python3 ta/main.py`) e os TSs (`cd ts && python3 main.py`) conforme precisar.

Vários TS, TA e TV podem se conectar ao mesmo SRV ao mesmo tempo.

## Colaboradores

- Heitor Gomes ([@H-Gomess](https://github.com/H-Gomess))
- Erik Pinheiro ([@0Erik1](https://github.com/0Erik1))
- Laura Galvão ([@laura-galvao](https://github.com/laura-galvao))
- José Wallacy ([@W4ll-y](https://github.com/W4ll-y))