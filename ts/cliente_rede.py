import socket
import json

def solicitar_senha(
    tipo: str,
    ip: str = "127.0.0.1",
    porta: int = 5000,
    ts_id: str = "TS1",
) -> str:
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(3.0)
            s.connect((ip, porta))

            payload = {
                "cmd": "REGISTRAR",
                "tipo": tipo,
                "numero": 1,
                "ts": ts_id,
            }
            mensagem = json.dumps(payload) + "\n"
            s.sendall(mensagem.encode("utf-8"))

            dados = bytearray()
            while b"\n" not in dados:
                trecho = s.recv(1024)
                if not trecho:
                    break
                dados.extend(trecho)
                if len(dados) > 65536:
                    return "Erro: Resposta do servidor excedeu o limite permitido"

            texto = dados.split(b"\n", 1)[0].decode("utf-8").strip()
            if not texto:
                return "Erro: Resposta vazia do servidor"

            resposta_json = json.loads(texto)
            if not isinstance(resposta_json, dict):
                return "Erro: Resposta inválida do servidor"

            status = resposta_json.get("status")
            if status == "ok":
                sea_value = resposta_json.get("seaValue")
                if not isinstance(sea_value, str) or not sea_value.strip():
                    return "Erro: Campo 'seaValue' ausente"
                return sea_value

            if status == "error":
                motivo = resposta_json.get("value")
                if isinstance(motivo, str) and motivo.strip():
                    return f"Erro: {motivo}"
                return "Erro: Resposta de erro sem detalhes"

            return "Erro: Status inválido na resposta do servidor"

    except socket.timeout:
        return "Erro: Servidor demorou a responder"
    except ConnectionRefusedError:
        return "Erro: Servidor offline ou porta fechada"
    except json.JSONDecodeError:
        return "Erro: Resposta inválida do servidor (não é JSON)"
    except Exception as e:
        return f"Erro de rede: {e}"