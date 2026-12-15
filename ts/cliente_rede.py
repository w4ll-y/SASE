import socket

def solicitar_senha(tipo: str, ip: str = "127.0.0.1", porta: int = 5000) -> str:
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(3.0)
            s.connect((ip,porta))
            mensagem = f"TS:{tipo}\n"
            s.sendall(mensagem.encode("utf-8"))
            dados = s.recv(1024)
            resposta = dados.decode("utf-8").strip()
            return resposta if resposta else "Erro: Resposta vazia do servidor"

    except socket.timeout:
        return "Erro: Servidor demorou a responder"
    except ConnectionRefusedError:
        return "Erro: Servidor offline ou porta fechada"
    except Exception as e:
        return f"Erro de rede: {e}"