# Terminal de Atendimento (TA)

Interface do SASE para chamar a próxima senha e exibir o horário informado pelo servidor.

## Requisitos

Python 3 com Tkinter. No Ubuntu/Debian, se necessário:

```bash
sudo apt install python3-tk
```

## Como executar

Na pasta raiz do repositório, inicie o servidor de teste:

```bash
python3 ta/servidorTeste.py
```

Em outro terminal, abra o TA:

```bash
python3 ta/main.py
```

Clique em **Próxima Senha**. O teste retorna N1, P1 e N2; depois informa fila vazia. Os horários são fixos. Reinicie o servidor para repetir o teste.

Feche a janela para encerrar o TA. Use Ctrl+C no terminal para encerrar o servidor de teste.

## Servidor real

Encerre o servidor de teste e inicie o SRV real. Ajuste `server_host`, `server_port` e `ta_identificador` no início de `main.py`, se necessário.

O TA envia `{"comando": "PROXIMA"}` por TCP, em JSON UTF-8 terminado com quebra de linha. Espera uma resposta como:

```json
{"status": "ok", "valor": "N1", "instante": "2026-12-15 10:30:00"}
```