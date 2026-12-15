import socket
import json

def solicitar_senha(tipo: str, ip: str = "127.0.0.1", porta: int = 5000) -> str:
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(3.0)
            s.connect((ip,porta))

            payload = {"origem": "TS", "tipo": tipo}
            mensagem = json.dumps(payload) + "\n"
            s.sendall(mensagem.encode("utf-8"))

            dados = s.recv(1024)
            texto = dados.decode("utf-8").strip()
            if not texto:
                return "Erro: Resposta vazia do servidor"

            # Converte o JSON recebido do servidor de volta para dicionário
            resposta_json = json.loads(texto)
            print(resposta_json)
            return resposta_json.get("senha", "Erro: Campo 'senha' ausente")

    except socket.timeout:
        return "Erro: Servidor demorou a responder"
    except ConnectionRefusedError:
        return "Erro: Servidor offline ou porta fechada"
    except json.JSONDecodeError:
        return "Erro: Resposta inválida do servidor (não é JSON)"
    except Exception as e:
        return f"Erro de rede: {e}"