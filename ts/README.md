# TS — Terminal de Senhas (SASE)

## 1. Visão Geral e Papel na Arquitetura

O **TS (Terminal de Senhas)** é o módulo cliente responsável pela interface de autoatendimento (totem) do **Sistema de Atendimento por Senha Eletrônica (SASE)**. Nele, o usuário escolhe entre retirar uma senha **Normal (`N`)** ou **Preferencial (`P`)**.

### Arquitetura do SASE

O sistema é composto por 4 módulos independentes que se comunicam via **Sockets TCP**:

1. **SRV (Servidor Central):** gerencia as filas de atendimento, gera e contabiliza as senhas sequenciais e coordena os envios.
2. **TS (Terminal de Senhas):** totem de solicitação de senhas (este módulo).
3. **TA (Terminal de Atendimento):** guichês que solicitam a próxima senha ao SRV.
4. **TV (Terminal de Visualização):** painel público que exibe em tempo real as senhas chamadas.

### Decisão Arquitetural

Para evitar duplicidade de senhas e garantir consistência em caso de falhas de rede ou múltiplos terminais simultâneos, o **TS não gera nem armazena o número da senha localmente**. Ele atua exclusivamente como um cliente TCP: envia a solicitação do tipo de senha (`N` ou `P`) para o **SRV**, que centraliza a geração, contabilização e devolve a senha formatada (ex.: `N1`, `P1`) para exibição no visor.

---

## 2. Estrutura de Arquivos (`ts/`)

```text
ts/
├── cliente_rede.py   # Camada de comunicação TCP com o SRV
├── main.py           # Interface gráfica (Tkinter) do totem
└── README.md         # Documentação do módulo TS
```

### Descrição dos Componentes

- **`cliente_rede.py`**
  - `solicitar_senha(tipo: str, ip: str = "127.0.0.1", porta: int = 5000) -> str`: abre uma conexão TCP (`AF_INET`, `SOCK_STREAM`) com timeout de `3.0` segundos, envia a requisição em JSON (`{"origem": "TS", "tipo": "<tipo>"}\n`) em UTF-8, aguarda a resposta JSON do servidor e retorna o valor do campo `"senha"` (ou uma mensagem descritiva em caso de erro de rede, timeout, conexão recusada, JSON inválido ou campo `"senha"` ausente).
- **`main.py`**
  - `TerminalSenhasApp`: classe da interface gráfica construída com `Tkinter`. Possui um visor central e dois botões (**Senha Normal** e **Senha Preferencial**).
  - Utiliza `threading.Thread` para executar `solicitar_senha` em segundo plano, evitando que a interface trave durante a comunicação de rede, e atualiza o visor via `root.after(...)`.

---

## 3. Requisitos e Execução

### Requisitos

- **Python 3.8+**
- **Tkinter** (biblioteca padrão de interface gráfica do Python)

### Executando no Linux

Em algumas distribuições Linux (como Ubuntu/Debian), o Tkinter não vem instalado por padrão com o Python. Caso necessário, instale o pacote `python3-tk`:

```bash
sudo apt update
sudo apt install python3-tk
```

Em seguida, execute o módulo a partir da pasta `ts/`:

```bash
cd ts
python3 main.py
```

### Executando no Windows

O Tkinter já acompanha o instalador oficial do Python no Windows. Basta executar a partir da pasta `ts/`:

```powershell
cd ts
python main.py
```

> **Nota:** Certifique-se de que o módulo **SRV** esteja em execução e escutando na porta configurada antes de solicitar senhas; caso contrário, o visor exibirá uma mensagem de erro de conexão.

---

## 4. Contrato de Comunicação (Protocolo Socket TCP)

Esta seção define o contrato exato esperado entre o **TS** e o **SRV**.

| Parâmetro | Valor Padrão |
| :--- | :--- |
| **Protocolo de Transporte** | TCP (`AF_INET`, `SOCK_STREAM`) |
| **Endereço IP padrão** | `127.0.0.1` |
| **Porta padrão** | `5000` |
| **Formato das mensagens** | JSON delimitado por `\n` (`UTF-8`) |
| **Timeout de conexão/leitura** | `3.0` segundos |

### Mensagem enviada pelo TS → SRV

O TS envia um objeto JSON em uma única linha terminada em `\n`:

- **Senha Normal:**
  ```json
  {"origem": "TS", "tipo": "N"}
  ```
- **Senha Preferencial:**
  ```json
  {"origem": "TS", "tipo": "P"}
  ```

### Resposta esperada do SRV → TS

O SRV deve responder com um objeto JSON em UTF-8 contendo a chave `"senha"` (preferencialmente terminado em `\n`, pois o TS aplica `.strip()`):

- **Exemplo Normal:**
  ```json
  {"senha": "N1"}
  ```
- **Exemplo Preferencial:**
  ```json
  {"senha": "P1"}
  ```
- **Tratamento de erros no TS:**
  - Resposta vazia: `"Erro: Resposta vazia do servidor"`
  - Resposta fora do formato JSON: `"Erro: Resposta inválida do servidor (não é JSON)"`
  - JSON sem a chave `"senha"`: `"Erro: Campo 'senha' ausente"`
