"""RT3S SSTV - baixa as imagens SSTV salvas no radio (firmware SP7TQ) e salva como PNG.
Usa os modulos do projeto sptq/opengd77-rt3s-experiments. Uso nao comercial."""
import os, sys, time, threading, json
import tkinter as tk
from tkinter import ttk, filedialog, messagebox

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import opengd77_sstv as S
from opengd77_screenshot import read_area
from serial.tools import list_ports

AUTO = "Automatico"
PASTA_PADRAO = os.path.join(os.path.expanduser("~"), "Pictures", "RT3S-SSTV")
CFG = os.path.join(os.environ.get("APPDATA", os.path.expanduser("~")), "RT3S-SSTV.json")
RADIO_VIDS = (0x1FC9, 0x0483)


def carregar_cfg():
    try:
        with open(CFG, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}


def listar_portas():
    """[(device, descricao, parece_radio)]"""
    return [(p.device, p.description or "", p.vid in RADIO_VIDS) for p in list_ports.comports()]


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("RT3S SSTV")
        self.geometry("780x620")
        self.thumbs = []
        self.raw = None
        self.pasta = tk.StringVar(value=carregar_cfg().get("pasta", PASTA_PADRAO))
        self.porta = tk.StringVar(value=AUTO)

        linha1 = ttk.Frame(self, padding=(8, 8, 8, 2)); linha1.pack(fill="x")
        ttk.Label(linha1, text="Porta serial:").pack(side="left")
        self.combo = ttk.Combobox(linha1, textvariable=self.porta, state="readonly", width=34)
        self.combo.pack(side="left", padx=4)
        ttk.Button(linha1, text="Atualizar", command=self.atualizar_portas).pack(side="left")

        linha2 = ttk.Frame(self, padding=(8, 2)); linha2.pack(fill="x")
        ttk.Label(linha2, text="Salvar em:").pack(side="left")
        ttk.Label(linha2, textvariable=self.pasta, foreground="#0a5").pack(side="left", padx=4)
        ttk.Button(linha2, text="Mudar pasta...", command=self.mudar_pasta).pack(side="left")
        ttk.Button(linha2, text="Abrir pasta", command=self.abrir).pack(side="left", padx=4)

        ttk.Label(self, padding=(8, 0), foreground="#666",
                  text="Imagens com o mesmo horario e modo sao sobrescritas. "
                       "O radio guarda so as 8 mais recentes.").pack(fill="x")

        linha3 = ttk.Frame(self, padding=8); linha3.pack(fill="x")
        self.btn = ttk.Button(linha3, text="Baixar imagens do radio", command=self.baixar)
        self.btn.pack(side="left")
        self.btn_dump = ttk.Button(linha3, text="Salvar dump bruto (.bin)", command=self.salvar_dump, state="disabled")
        self.btn_dump.pack(side="left", padx=4)
        ttk.Button(linha3, text="Ler arquivo .bin...", command=self.de_arquivo).pack(side="left")

        self.prog = ttk.Progressbar(self, maximum=S.SLOTS)
        self.prog.pack(fill="x", padx=8)
        self.status = tk.StringVar(value="Radio ligado, cabo USB, modo normal. Feche o CPS antes.")
        ttk.Label(self, textvariable=self.status, padding=(8, 2)).pack(fill="x")

        corpo = ttk.Frame(self); corpo.pack(fill="both", expand=True)
        self.canvas = tk.Canvas(corpo, highlightthickness=0)
        sb = ttk.Scrollbar(corpo, orient="vertical", command=self.canvas.yview)
        self.inner = ttk.Frame(self.canvas)
        self.inner.bind("<Configure>", lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.canvas.create_window((0, 0), window=self.inner, anchor="nw")
        self.canvas.configure(yscrollcommand=sb.set)
        self.canvas.pack(side="left", fill="both", expand=True); sb.pack(side="right", fill="y")
        self.atualizar_portas()

    # ---- portas / pasta ----
    def atualizar_portas(self):
        self.mapa = {}
        itens = [AUTO]
        for dev, desc, radio in listar_portas():
            rot = f"{dev} - {desc}" + ("  (radio?)" if radio else "")
            self.mapa[rot] = dev; itens.append(rot)
        self.combo["values"] = itens
        if self.porta.get() not in itens:
            self.porta.set(AUTO)
        achou = [r for r in itens[1:] if "(radio?)" in r]
        self.status.set(f"Portas: {len(itens) - 1} encontrada(s)" +
                        (f". Provavel radio: {achou[0].split(' - ')[0]}" if achou else ". Nenhuma parece ser o radio."))

    def mudar_pasta(self):
        d = filedialog.askdirectory(initialdir=self.pasta.get() if os.path.isdir(self.pasta.get()) else None)
        if d:
            d = os.path.normpath(d); self.pasta.set(d)
            try:
                with open(CFG, "w", encoding="utf-8") as f:
                    json.dump({"pasta": d}, f)
            except OSError:
                pass

    def abrir(self):
        os.makedirs(self.pasta.get(), exist_ok=True); os.startfile(self.pasta.get())

    def _porta_escolhida(self):
        sel = self.porta.get()
        if sel != AUTO:
            return self.mapa[sel]
        cand = [d for d, _, r in listar_portas() if r]
        if len(cand) == 1:
            return cand[0]
        if not cand:
            nomes = ", ".join(f"{d}" for d, _, _ in listar_portas()) or "nenhuma"
            raise RuntimeError("Nenhuma porta do radio encontrada (portas vistas: " + nomes + "). "
                               "Ligue o radio em modo normal, confira o cabo e clique em Atualizar.")
        raise RuntimeError("Mais de uma porta candidata: " + ", ".join(cand) + ". Escolha uma na lista.")

    # ---- leitura ----
    def baixar(self):
        self.btn.state(["disabled"]); self.prog["value"] = 0
        try:
            porta = self._porta_escolhida()
        except Exception as e:
            return self.erro(str(e))
        self.status.set(f"Lendo o radio em {porta}...")
        threading.Thread(target=self._ler_radio, args=(porta,), daemon=True).start()

    def _ler_radio(self, porta):
        try:
            from opengd77_custom_data import open_port
            raw = bytearray(b"\xff" * (S.SLOTS * S.SLOT_SIZE))
            with open_port(porta) as ser:
                for s in range(S.SLOTS):
                    base = s * S.SLOT_SIZE
                    raw[base:base + S.HEADER.size] = read_area(ser, S.CPS_ACCESS_FLASH, S.STORE_ADDR + base, S.HEADER.size)
                    if S.parse_header(raw[base:]):
                        n = S.WIDTH * S.HEIGHT * 2
                        raw[base + S.PIXELS:base + S.PIXELS + n] = read_area(ser, S.CPS_ACCESS_FLASH, S.STORE_ADDR + base + S.PIXELS, n)
                    self.after(0, self.prog.configure, {"value": s + 1})
            self.after(0, self.mostrar, bytes(raw))
        except Exception as e:
            self.after(0, self.erro, f"Falha ao ler {porta}: {type(e).__name__}: {e}\n\n"
                       "Confira: radio ligado em modo normal (nao DFU), CPS/navegador fechados.")

    def de_arquivo(self):
        p = filedialog.askopenfilename(filetypes=[("Store bruto", "*.bin"), ("Todos", "*.*")])
        if p:
            with open(p, "rb") as f:
                self.mostrar(f.read())

    def salvar_dump(self):
        if not self.raw:
            return
        p = filedialog.asksaveasfilename(defaultextension=".bin", initialfile="sstv.bin",
                                         initialdir=self.pasta.get() if os.path.isdir(self.pasta.get()) else None)
        if p:
            with open(p, "wb") as f:
                f.write(self.raw)
            self.status.set(f"Dump salvo em {p}")

    def erro(self, msg):
        self.btn.state(["!disabled"]); self.status.set("Falhou.")
        messagebox.showerror("RT3S SSTV", msg)

    def mostrar(self, raw):
        self.raw = raw; self.btn.state(["!disabled"]); self.btn_dump.state(["!disabled"])
        for w in self.inner.winfo_children():
            w.destroy()
        self.thumbs.clear()
        pics = S.pictures(raw)
        if not pics:
            self.status.set("Nenhuma imagem SSTV no radio."); return
        pasta = self.pasta.get(); os.makedirs(pasta, exist_ok=True)
        for i, p in enumerate(pics):
            path = os.path.join(pasta, S.file_name(p))
            S.write_png(path, p["pixels"], 3)
            img = tk.PhotoImage(file=path); self.thumbs.append(img)
            fr = ttk.Frame(self.inner, padding=4); fr.grid(row=i // 2, column=i % 2, sticky="w")
            tk.Label(fr, image=img).pack()
            when = time.strftime("%d/%m/%Y %H:%M:%S UTC", time.gmtime(p["utc"])) if p["utc"] else f"#{p['seq']}"
            freq = f"{p['freq']/1e6:.4f} MHz" if p["freq"] else "?"
            ttk.Label(fr, text=f"{when}\n{p['mode']}  {freq}  {p['rows']}/120 linhas").pack()
        self.status.set(f"{len(pics)} imagem(ns) salvas em {pasta}")


if __name__ == "__main__":
    App().mainloop()
