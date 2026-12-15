import json
import socket
import threading


server_host = "127.0.0.1"
server_port = 5000
senhas = [
    {"status": "ok", "valor": "N1", "instante": "2026-12-15 10:30:00"},
    {"status": "ok", "valor": "P1", "instante": "2026-12-15 10:31:00"},
    {"status": "ok", "valor": "N2", "instante": "2026-12-15 10:32:00"},
]
trava = threading.Lock()


def atender(conexao):
    with conexao:
        conexao.settimeout(5.0)
        try:
            dados = bytearray()
            while b"\n" not in dados:
                trecho = conexao.recv(4096)
                if not trecho:
                    return
                dados.extend(trecho)
                if len(dados) > 65536:
                    return
            pedido = json.loads(dados.split(b"\n", 1)[0].decode("utf-8"))
            with trava:
                if pedido == {"comando": "PROXIMA"}:
                    resposta = senhas.pop(0) if senhas else {"status": "vazia"}
                else:
                    resposta = {"status": "erro"}
            conexao.sendall(json.dumps(resposta).encode("utf-8") + b"\n")
        except (OSError, ValueError):
            return


def main():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as servidor:
        servidor.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        servidor.bind((server_host, server_port))
        servidor.listen()
        print(f"SRV de demonstração em {server_host}:{server_port}")
        print("Fila fixa: N1, P1, N2. Reinicie para repor a fila. Ctrl+C encerra.")
        try:
            while True:
                conexao, endereco = servidor.accept()
                threading.Thread(target=atender, args=(conexao,), daemon=True).start()
        except KeyboardInterrupt:
            print("Servidor encerrado")


if __name__ == "__main__":
    main()
