import socket
import json


def solicitar_senha(
    tipo: str,
    ip: str = "127.0.0.1",
    porta: int = 5000,
    ts_id: str = "TS1",
) -> dict:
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
                    return {
                        "ok": False,
                        "message": "Erro: Resposta do servidor excedeu o limite permitido",
                    }

            texto = dados.split(b"\n", 1)[0].decode("utf-8").strip()
            if not texto:
                return {"ok": False, "message": "Erro: Resposta vazia do servidor"}

            resposta_json = json.loads(texto)
            if not isinstance(resposta_json, dict):
                return {"ok": False, "message": "Erro: Resposta inválida do servidor"}

            status = resposta_json.get("status")
            if status == "ok":
                sea_value = resposta_json.get("seaValue")
                instant_date = resposta_json.get("instantDate")
                if not isinstance(sea_value, str) or not sea_value.strip():
                    return {"ok": False, "message": "Erro: Campo 'seaValue' ausente"}
                if not isinstance(instant_date, str) or not instant_date.strip():
                    return {"ok": False, "message": "Erro: Campo 'instantDate' ausente"}
                return {
                    "ok": True,
                    "seaValue": sea_value,
                    "instantDate": instant_date,
                }

            if status == "error":
                motivo = resposta_json.get("value")
                if isinstance(motivo, str) and motivo.strip():
                    return {"ok": False, "message": f"Erro: {motivo}"}
                return {
                    "ok": False,
                    "message": "Erro: Resposta de erro sem detalhes",
                }

            return {
                "ok": False,
                "message": "Erro: Status inválido na resposta do servidor",
            }

    except socket.timeout:
        return {"ok": False, "message": "Erro: Servidor demorou a responder"}
    except ConnectionRefusedError:
        return {"ok": False, "message": "Erro: Servidor offline ou porta fechada"}
    except json.JSONDecodeError:
        return {
            "ok": False,
            "message": "Erro: Resposta inválida do servidor (não é JSON)",
        }
    except Exception as e:
        return {"ok": False, "message": f"Erro de rede: {e}"}
