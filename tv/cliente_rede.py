import socket
import time
from typing import Callable


def escutar_servidor(
    ao_receber_mensagem: Callable[[str], None],
    ao_mudar_status: Callable[[str, bool], None],
    ip: str = "127.0.0.1",
    porta: int = 5000,
) -> None:
    """Mantém conexão TCP persistente com o SRV para receber senhas chamadas."""
    while True:
        try:
            ao_mudar_status("Conectando ao servidor...", False)
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                s.settimeout(5.0)
                s.connect((ip, porta))

                # Handshake identificando este cliente como painel TV
                s.sendall("TV:REGISTRAR\n".encode("utf-8"))

                # Remove timeout para aguardar chamadas por tempo indeterminado
                s.settimeout(None)
                ao_mudar_status(f"Online ({ip}:{porta})", True)

                while True:
                    dados = s.recv(1024)
                    # Em TCP, recv() vazio significa que o servidor encerrou a conexão
                    if not dados:
                        break

                    texto = dados.decode("utf-8")
                    for linha in texto.splitlines():
                        linha_limpa = linha.strip()
                        if linha_limpa:
                            ao_receber_mensagem(linha_limpa)

        except Exception:
            ao_mudar_status("Servidor offline. Reconectando em 3s...", False)

        time.sleep(3)
