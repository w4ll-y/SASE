import threading
import tkinter as tk
from datetime import datetime
from cliente_rede import solicitar_senha


ts_identificador = "TS1"


def formatar_data_hora(valor: str) -> str:
    try:
        data = datetime.fromisoformat(valor.replace("Z", "+00:00"))
        return data.astimezone().strftime("%d/%m/%Y %H:%M:%S")
    except (ValueError, TypeError):
        return valor


class TerminalSenhasApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Terminal de Senhas")
        self.root.geometry("420x360")
        self.root.resizable(False, False)
        self.root.configure(bg="#f4f6f8")

        self._criar_widgets()

    def _criar_widgets(self) -> None:
        titulo = tk.Label(
            self.root,
            text="Retire sua Senha",
            font=("Arial", 18, "bold"),
            bg="#f4f6f8",
            fg="#1f2937",
        )
        titulo.pack(pady=(20, 12))

        visor_frame = tk.Frame(
            self.root,
            bg="#ffffff",
            highlightbackground="#cbd5e1",
            highlightthickness=2,
            width=360,
            height=110,
        )
        visor_frame.pack(pady=8)
        visor_frame.pack_propagate(False)

        self.visor_label = tk.Label(
            visor_frame,
            text="---",
            font=("Arial", 24, "bold"),
            bg="#ffffff",
            fg="#111827",
            wraplength=330,
            justify="center",
        )
        self.visor_label.pack(expand=True, fill="both", padx=10, pady=10)

        self.instante = tk.Label(
            self.root,
            text="Aguardando geração",
            font=("Arial", 10),
            bg="#f4f6f8",
            fg="#6b7280",
        )
        self.instante.pack(pady=(0, 4))

        botoes_frame = tk.Frame(self.root, bg="#f4f6f8")
        botoes_frame.pack(pady=20)

        self.btn_normal = tk.Button(
            botoes_frame,
            text="Senha Normal",
            font=("Arial", 12, "bold"),
            bg="#2563eb",
            fg="#ffffff",
            activebackground="#1d4ed8",
            activeforeground="#ffffff",
            width=16,
            height=2,
            cursor="hand2",
            bd=0,
            command=lambda: self._pedir_senha("N"),
        )
        self.btn_normal.pack(side="left", padx=10)

        self.btn_preferencial = tk.Button(
            botoes_frame,
            text="Senha Preferencial",
            font=("Arial", 12, "bold"),
            bg="#059669",
            fg="#ffffff",
            activebackground="#047857",
            activeforeground="#ffffff",
            width=16,
            height=2,
            cursor="hand2",
            bd=0,
            command=lambda: self._pedir_senha("P"),
        )
        self.btn_preferencial.pack(side="left", padx=10)

    def _definir_estado_botoes(self, ativo: bool) -> None:
        estado = "normal" if ativo else "disabled"
        self.btn_normal.config(state=estado)
        self.btn_preferencial.config(state=estado)

    def _pedir_senha(self, tipo: str) -> None:
        self._definir_estado_botoes(False)
        self.visor_label.config(
            text="Aguardando servidor...",
            font=("Arial", 14, "normal"),
            fg="#6b7280",
        )
        self.instante.config(text="", fg="#6b7280")

        def tarefa() -> None:
            resposta = solicitar_senha(tipo, ts_id=ts_identificador)
            self.root.after(0, self._atualizar_visor, resposta)

        threading.Thread(target=tarefa, daemon=True).start()

    def _atualizar_visor(self, resposta: dict) -> None:
        if not resposta.get("ok"):
            self.visor_label.config(
                text=str(resposta.get("message", "Erro: falha ao solicitar senha")),
                font=("Arial", 13, "bold"),
                fg="#dc2626",
            )
            self.instante.config(text="", fg="#6b7280")
        else:
            self.visor_label.config(
                text=str(resposta.get("seaValue", "")),
                font=("Arial", 28, "bold"),
                fg="#111827",
            )
            instant_date = str(resposta.get("instantDate", ""))
            self.instante.config(
                text=f"Gerada em {formatar_data_hora(instant_date)}",
                fg="#6b7280",
            )
        self._definir_estado_botoes(True)


if __name__ == "__main__":
    root = tk.Tk()
    app = TerminalSenhasApp(root)
    root.mainloop()
