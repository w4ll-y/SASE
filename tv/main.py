import threading
import tkinter as tk
from datetime import datetime
from cliente_rede import escutar_servidor


def formatar_data_hora(valor: str) -> str:
    try:
        data = datetime.fromisoformat(valor.replace("Z", "+00:00"))
        return data.astimezone().strftime("%d/%m/%Y %H:%M:%S")
    except (ValueError, TypeError):
        return valor


class TerminalVisualizacaoApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Terminal de Visualização (TV) - SASE")
        self.root.geometry("820x480")
        self.root.minsize(720, 420)
        self.root.configure(bg="#0f172a")

        self.historico: list[str] = []
        self._criar_widgets()
        self._iniciar_rede()

    def _criar_widgets(self) -> None:
        # Cabeçalho
        topo = tk.Frame(self.root, bg="#1e293b", height=54)
        topo.pack(fill="x")
        topo.pack_propagate(False)

        tk.Label(
            topo,
            text="PAINEL DE CHAMADAS - SASE",
            font=("Arial", 15, "bold"),
            bg="#1e293b",
            fg="#f8fafc",
        ).pack(side="left", padx=20)

        self.status_label = tk.Label(
            topo,
            text="Iniciando...",
            font=("Arial", 11, "bold"),
            bg="#1e293b",
            fg="#fbbf24",
        )
        self.status_label.pack(side="right", padx=20)

        # Área principal dividida em Destaque (esquerda) e Histórico (direita)
        corpo = tk.Frame(self.root, bg="#0f172a")
        corpo.pack(expand=True, fill="both", padx=20, pady=20)

        # Card da Senha Atual
        card_atual = tk.Frame(
            corpo,
            bg="#1e293b",
            highlightbackground="#334155",
            highlightthickness=2,
        )
        card_atual.pack(side="left", expand=True, fill="both", padx=(0, 12))

        tk.Label(
            card_atual,
            text="SENHA ATUAL",
            font=("Arial", 16, "bold"),
            bg="#1e293b",
            fg="#94a3b8",
        ).pack(pady=(35, 10))

        self.senha_label = tk.Label(
            card_atual,
            text="---",
            font=("Arial", 76, "bold"),
            bg="#1e293b",
            fg="#38bdf8",
        )
        self.senha_label.pack(expand=True)

        self.guiche_label = tk.Label(
            card_atual,
            text="GUICHÊ: ---",
            font=("Arial", 22, "bold"),
            bg="#1e293b",
            fg="#e2e8f0",
        )
        self.guiche_label.pack(pady=(10, 8))

        self.data_label = tk.Label(
            card_atual,
            text="",
            font=("Arial", 12),
            bg="#1e293b",
            fg="#94a3b8",
        )
        self.data_label.pack(pady=(0, 28))

        # Card do Histórico
        card_hist = tk.Frame(
            corpo,
            bg="#1e293b",
            highlightbackground="#334155",
            highlightthickness=2,
            width=250,
        )
        card_hist.pack(side="right", fill="y")
        card_hist.pack_propagate(False)

        tk.Label(
            card_hist,
            text="ÚLTIMAS CHAMADAS",
            font=("Arial", 12, "bold"),
            bg="#1e293b",
            fg="#94a3b8",
        ).pack(pady=(20, 12))

        self.lista_hist_frame = tk.Frame(card_hist, bg="#1e293b")
        self.lista_hist_frame.pack(fill="both", expand=True, padx=15)

    def _iniciar_rede(self) -> None:
        thread = threading.Thread(
            target=escutar_servidor,
            args=(self._agendar_nova_chamada, self._agendar_status),
            daemon=True,
        )
        thread.start()

    def _agendar_status(self, texto: str, conectado: bool) -> None:
        self.root.after(0, self._atualizar_status, texto, conectado)

    def _atualizar_status(self, texto: str, conectado: bool) -> None:
        cor = "#34d399" if conectado else "#f87171"
        self.status_label.config(text=texto, fg=cor)

    def _agendar_nova_chamada(self, payload: dict) -> None:
        self.root.after(0, self._exibir_chamada, payload)

    def _exibir_chamada(self, payload: dict) -> None:
        senha = str(payload.get("sea", "---")).strip()
        guiche = str(payload.get("ta", "---")).strip()
        instant_date = str(payload.get("instantDate", "")).strip()
        data_formatada = formatar_data_hora(instant_date) if instant_date else ""

        # Destaca visualmente em amarelo/âmbar se for senha Preferencial (P)
        cor_senha = "#fbbf24" if senha.upper().startswith("P") else "#38bdf8"

        self.senha_label.config(text=senha, fg=cor_senha)
        self.guiche_label.config(text=f"GUICHÊ: {guiche}")
        self.data_label.config(
            text=f"Enviada em {data_formatada}" if data_formatada else ""
        )
        self.root.bell()

        # Atualiza histórico (mantém até 6 itens mais recentes)
        registro = f"{senha}  •  GUICHÊ: {guiche}"
        self.historico.insert(0, registro)
        self.historico = self.historico[:6]

        for widget in self.lista_hist_frame.winfo_children():
            widget.destroy()

        for item in self.historico:
            tk.Label(
                self.lista_hist_frame,
                text=item,
                font=("Arial", 12, "bold"),
                bg="#0f172a",
                fg="#cbd5e1",
                pady=8,
            ).pack(fill="x", pady=4)


if __name__ == "__main__":
    root = tk.Tk()
    app = TerminalVisualizacaoApp(root)
    root.mainloop()