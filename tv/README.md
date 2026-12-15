# TV — Terminal de Visualização (SASE)

## 1. Visão Geral e Papel na Arquitetura

O **TV (Terminal de Visualização)** é o módulo de exibição pública do **Sistema de Atendimento por Senha Eletrônica (SASE)**. Ele funciona como um painel passivo em tempo real, exibindo a senha chamada no momento, o guichê/local de atendimento correspondente e o histórico recente de chamadas.

### Arquitetura do SASE

O sistema é composto por 4 módulos independentes que se comunicam via **Sockets TCP**:

1. **SRV (Servidor Central):** gerencia as filas de atendimento, gera senhas e coordena o envio de chamadas.
2. **TS (Terminal de Senhas):** totem onde o cliente retira senhas Normais (`N`) ou Preferenciais (`P`).
3. **TA (Terminal de Atendimento):** guichês/salas onde os atendentes chamam a próxima senha da fila.
4. **TV (Terminal de Visualização):** painel público de exibição em tempo real (este módulo).

### Decisão Arquitetural

Para manter o **SRV** como único servidor central da arquitetura — evitando a necessidade de abrir portas locais nas máquinas das TVs e facilitando o funcionamento em redes locais/NAT —, a **TV atua como um cliente TCP com conexão persistente**.

Ao iniciar, a TV conecta-se ao SRV, envia um handshake de identificação em JSON (`{"origem": "TV", "acao": "REGISTRAR"}\n`) e permanece em escuta contínua (com reconexão automática caso o servidor fique indisponível). A TV não controla filas nem numeração de guichês: ela apenas recebe a mensagem JSON pronta enviada pelo SRV e atualiza o painel visual e o histórico.

---

## 2. Estrutura de Arquivos (`tv/`)

```text
tv/
├── cliente_rede.py   # Camada de comunicação TCP persistente com o SRV
├── main.py           # Interface gráfica (Tkinter) do painel de visualização
└── README.md         # Documentação do módulo TV
```

### Descrição dos Componentes

- **`cliente_rede.py`**
  - `escutar_servidor(ao_receber_mensagem, ao_mudar_status, ip="127.0.0.1", porta=5000)`: mantém uma conexão TCP (`AF_INET`, `SOCK_STREAM`) persistente com o SRV trocando mensagens JSON. Envia o handshake `{"origem": "TV", "acao": "REGISTRAR"}\n`, executa um loop contínuo de leitura (`recv`) com tratamento de fragmentação/quebra de linha (`splitlines()`) e desserialização `json.loads`, realizando reconexão automática a cada `3` segundos em caso de queda ou indisponibilidade do servidor.
- **`main.py`**
  - Interface gráfica construída com `Tkinter` e `threading` (executando `escutar_servidor` em uma thread daemon para não travar a UI).
  - Exibe em destaque a senha atual (com diferenciação visual por cor para senhas Preferenciais `P` e Normais `N`), o guichê/local de atendimento, o status da conexão com o servidor, alerta sonoro (`bell()`) a cada nova chamada e o histórico das últimas **6** chamadas.

---

## 3. Requisitos e Execução (Linux)

### Requisitos

- **Python 3.8+**
- **Tkinter** (biblioteca padrão de interface gráfica do Python)

### Passo a passo no Linux

1. Em distribuições baseadas em Debian/Ubuntu, instale o pacote `python3-tk` caso não esteja presente:

```bash
sudo apt update
sudo apt install python3-tk
```

2. Execute o módulo a partir da pasta `tv/`:

```bash
cd tv
python3 main.py
```

### Alterando o IP do Servidor (SRV em outra máquina)

Por padrão, a TV tenta se conectar a `127.0.0.1:5000`. Caso o **SRV** esteja rodando em outra máquina na rede local, altere o parâmetro `ip` na chamada de `escutar_servidor(...)` em `tv/main.py` (ou o valor padrão em `tv/cliente_rede.py`) para o endereço IPv4 da máquina onde o SRV está executando.

---

## 4. Contrato de Comunicação (Protocolo Socket TCP)

Esta seção define o contrato exato esperado entre a **TV** e o **SRV**.

| Parâmetro | Valor Padrão |
| :--- | :--- |
| **Protocolo de Transporte** | TCP (`AF_INET`, `SOCK_STREAM`) |
| **Endereço IP padrão** | `127.0.0.1` |
| **Porta padrão** | `5000` |
| **Formato das mensagens** | JSON delimitado por `\n` (`UTF-8`) |
| **Reconexão automática** | A cada `3` segundos |

### 1. Handshake inicial (TV → SRV)

Logo após estabelecer a conexão TCP, a TV envia um objeto JSON terminado em `\n`:

```json
{"origem": "TV", "acao": "REGISTRAR"}
```

> **Importante para o SRV:** Ao receber `{"origem": "TV", "acao": "REGISTRAR"}`, o SRV **não deve fechar o socket**. Ele deve manter essa conexão aberta e armazená-la em uma lista/conjunto de TVs conectadas para realizar o broadcast das chamadas em tempo real.

### 2. Mensagens de chamada (SRV → TV)

Sempre que um guichê (TA) chamar uma senha, o SRV deve enviar para todas as TVs conectadas um objeto JSON terminado em `\n` contendo as chaves `senha` e `guiche`:

- **Exemplo Normal:**
  ```json
  {"senha": "N1", "guiche": "Guichê 01"}
  ```
- **Exemplo Preferencial:**
  ```json
  {"senha": "P1", "guiche": "Guichê 02"}
  ```

Cada mensagem JSON deve terminar com `\n` para que o tratamento de fragmentação (`splitlines()`) na TV separe e faça o parse (`json.loads`) corretamente de múltiplas chamadas enviadas em sequência.
