import json
import socket
import threading
import tkinter as tk
from datetime import datetime


server_host = "127.0.0.1"
server_port = 5000
ta_identificador = "TA 01"
socket_timeout = 5.0


def formatar_data_hora(valor: str) -> str:
    try:
        data = datetime.fromisoformat(valor.replace("Z", "+00:00"))
        return data.astimezone().strftime("%d/%m/%Y %H:%M:%S")
    except (ValueError, TypeError):
        return valor


def solicitar_proxima_senha():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as conexao:
        conexao.settimeout(socket_timeout)
        conexao.connect((server_host, server_port))
        payload = {"cmd": "PROXIMA", "ta": ta_identificador}
        conexao.sendall(json.dumps(payload).encode("utf-8") + b"\n")
        dados = bytearray()
        while True:
            trecho = conexao.recv(4096)
            if not trecho:
                break
            dados.extend(trecho)
            if len(dados) > 65536:
                raise ValueError("Resposta do servidor excedeu o limite permitido")
            if b"\n" in trecho:
                break
    resposta = json.loads(dados.split(b"\n", 1)[0].decode("utf-8"))
    if not isinstance(resposta, dict) or "status" not in resposta:
        raise ValueError("Resposta do servidor sem status válido")
    status = resposta["status"]
    if status == "ok":
        for campo in ("seaValue", "instantDate", "ta"):
            if not isinstance(resposta.get(campo), str) or not resposta[campo].strip():
                raise ValueError(
                    "Resposta do servidor sem seaValue, instantDate ou ta válido"
                )
    elif status == "vazio":
        pass
    elif status == "error":
        if not isinstance(resposta.get("value"), str) or not resposta["value"].strip():
            raise ValueError("Resposta de erro do servidor sem detalhes")
    else:
        raise ValueError("Resposta do servidor com status desconhecido")
    return resposta


class TerminalAtendimento:
    def __init__(self, root):
        self.root = root
        self.fechado = threading.Event()
        self.resultados = []
        self.trava = threading.Lock()
        self.solicitando = False
        self.root.title("SASE | Terminal de Atendimento")
        self.root.geometry("460x420")
        self.root.minsize(420, 400)
        self.root.configure(bg="#f4f6f8")
        self.root.protocol("WM_DELETE_WINDOW", self.fechar)
        self.criar_interface()
        self.root.after(50, self.processar_resultados)

    def criar_interface(self):
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(1, weight=1)
        cabecalho = tk.Frame(self.root, bg="#f4f6f8")
        cabecalho.grid(
            row=0, column=0, sticky="ew", padx=30, pady=(24, 16)
        )
        tk.Label(
            cabecalho,
            text="Terminal de Atendimento",
            font=("Arial", 18, "bold"),
            bg="#f4f6f8",
            fg="#1f2937",
        ).pack()
        painel = tk.Frame(
            self.root,
            bg="#ffffff",
            highlightbackground="#cbd5e1",
            highlightthickness=2,
        )
        painel.grid(row=1, column=0, sticky="nsew", padx=30, pady=8)
        painel.columnconfigure(0, weight=1)
        painel.rowconfigure(1, weight=1)
        tk.Label(
            painel,
            text="Senha em Atendimento",
            font=("Arial", 12),
            bg="#ffffff",
            fg="#6b7280",
        ).grid(row=0, column=0, pady=(16, 0))
        self.visor = tk.Label(
            painel,
            text="---",
            font=("Arial", 48, "bold"),
            bg="#ffffff",
            fg="#111827",
        )
        self.visor.grid(row=1, column=0, sticky="nsew", padx=10, pady=4)
        self.instante = tk.Label(
            painel,
            text="Aguardando a primeira chamada",
            font=("Arial", 10),
            bg="#ffffff",
            fg="#6b7280",
        )
        self.instante.grid(row=2, column=0, pady=(0, 16))
        self.botao = tk.Button(
            self.root,
            text="Próxima Senha",
            command=self.pedir_senha,
            font=("Arial", 12, "bold"),
            bg="#2563eb",
            fg="#ffffff",
            activebackground="#1d4ed8",
            activeforeground="#ffffff",
            disabledforeground="#cbd5e1",
            width=20,
            height=2,
            cursor="hand2",
            bd=0,
        )
        self.botao.grid(row=2, column=0, pady=(16, 18))
        self.status = tk.Label(
            self.root,
            text="Pronto para atender",
            font=("Arial", 10),
            bg="#f4f6f8",
            fg="#6b7280",
            wraplength=360,
        )
        self.status.grid(row=3, column=0, sticky="ew", padx=20, pady=(0, 16))

    def pedir_senha(self):
        if self.solicitando or self.fechado.is_set():
            return
        self.solicitando = True
        self.botao.configure(state="disabled")
        self.status.configure(text="Solicitando senha...", fg="gray25")
        threading.Thread(target=self.executar_requisicao, daemon=True).start()

    def executar_requisicao(self):
        resposta = None
        erro = None
        try:
            resposta = solicitar_proxima_senha()
        except ConnectionRefusedError:
            erro = "Erro de conexão: servidor indisponível ou porta fechada"
        except TimeoutError:
            erro = "Tempo de espera esgotado. Confira no servidor se houve chamada antes de tentar novamente."
        except (json.JSONDecodeError, UnicodeDecodeError):
            erro = "Resposta inválida: o servidor não enviou JSON em UTF-8"
        except ValueError as falha:
            erro = str(falha)
        except OSError:
            erro = "Erro de conexão com o servidor. Verifique a rede e o endereço configurado."
        with self.trava:
            self.resultados.append((resposta, erro))

    def processar_resultados(self):
        if self.fechado.is_set():
            return
        with self.trava:
            resultados = self.resultados[:]
            self.resultados.clear()
        for resposta, erro in resultados:
            self.atualizar_interface(resposta, erro)
        self.root.after(50, self.processar_resultados)

    def atualizar_interface(self, resposta, erro):
        self.solicitando = False
        self.botao.configure(state="normal")
        if erro:
            self.status.configure(text=erro, fg="firebrick")
        elif resposta["status"] == "ok":
            self.visor.configure(text=resposta["seaValue"])
            self.instante.configure(
                text=f"Chamada em {formatar_data_hora(resposta['instantDate'])}"
            )
            self.status.configure(text="Senha chamada. Pronto para atender", fg="darkgreen")
        elif resposta["status"] == "vazio":
            self.status.configure(
                text="Fila vazia: não há senhas aguardando atendimento no momento",
                fg="gray25",
            )
        elif resposta["status"] == "error":
            self.status.configure(
                text=f"Erro: {resposta['value']}",
                fg="firebrick",
            )

    def fechar(self):
        self.fechado.set()
        self.root.destroy()


def main():
    root = tk.Tk()
    app = TerminalAtendimento(root)
    root.mainloop()


if __name__ == "__main__":
    main()
