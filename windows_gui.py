import queue
import threading
import tkinter as tk
from tkinter import filedialog, ttk

from transcript_core import TranscriptError, fetch_transcript, get_video_id, list_languages, preferred_language


BG = "#0b1020"
PANEL = "#121c2e"
FIELD = "#0d1627"
TEXT = "#f2f5fb"
MUTED = "#9aa9be"
BLUE = "#4e8dff"


class App:
    def __init__(self, root):
        self.root = root
        self.root.title("Transcripción YouTube")
        self.root.geometry("700x660")
        self.root.minsize(540, 520)
        self.root.configure(bg=BG)
        self.languages = []
        self.loading = False
        self.results = queue.Queue()
        self._build()
        self.root.after(80, self._drain_results)

    def _build(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TCombobox", fieldbackground=FIELD, background=FIELD, foreground=TEXT, padding=7)

        outer = tk.Frame(self.root, bg=BG, padx=24, pady=22)
        outer.pack(fill="both", expand=True)
        tk.Label(outer, text="Obtener transcripción", bg=BG, fg=TEXT,
                 font=("Segoe UI", 21, "bold")).pack(anchor="w")
        tk.Label(outer, text="Pega una URL de YouTube. Se priorizan los subtítulos en español.",
                 bg=BG, fg=MUTED, font=("Segoe UI", 10)).pack(anchor="w", pady=(6, 18))

        panel = tk.Frame(outer, bg=PANEL, padx=18, pady=17, highlightbackground="#293a54", highlightthickness=1)
        panel.pack(fill="both", expand=True)
        tk.Label(panel, text="ENLACE DEL VÍDEO", bg=PANEL, fg=MUTED,
                 font=("Segoe UI", 9, "bold")).pack(anchor="w")
        self.url_entry = tk.Entry(panel, bg=FIELD, fg=TEXT, insertbackground=TEXT, relief="flat",
                                  font=("Segoe UI", 10), highlightthickness=1,
                                  highlightbackground="#2b3c57", highlightcolor=BLUE)
        self.url_entry.pack(fill="x", ipady=11, pady=(8, 10))
        self.url_entry.bind("<Return>", lambda _event: self.extract())
        self.button = tk.Button(panel, text="Obtener transcripción", command=self.extract,
                                bg=BLUE, fg="white", activebackground="#3979ed", activeforeground="white",
                                relief="flat", font=("Segoe UI", 10, "bold"), cursor="hand2", pady=10)
        self.button.pack(fill="x")
        self.status = tk.Label(panel, text="", bg=PANEL, fg=MUTED, anchor="w", justify="left",
                               font=("Segoe UI", 9), wraplength=600)
        self.status.pack(fill="x", pady=(9, 10))

        self.language = ttk.Combobox(panel, state="disabled")
        self.language.pack(fill="x", pady=(0, 9))
        self.language.bind("<<ComboboxSelected>>", self._select_language)
        self.current_language = ""

        output_frame = tk.Frame(panel, bg=FIELD, highlightbackground="#293a54", highlightthickness=1)
        output_frame.pack(fill="both", expand=True)
        self.output = tk.Text(output_frame, bg=FIELD, fg="#dce5f2", insertbackground=TEXT,
                              relief="flat", wrap="word", font=("Segoe UI", 10), padx=12, pady=10)
        scroll = ttk.Scrollbar(output_frame, command=self.output.yview)
        self.output.configure(yscrollcommand=scroll.set, state="disabled")
        self.output.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")

        actions = tk.Frame(panel, bg=PANEL)
        actions.pack(fill="x", pady=(11, 0))
        tk.Label(actions, text="Enzo de Jorge", bg=PANEL, fg=MUTED, font=("Segoe UI", 9)).pack(side="left", pady=7)
        self.copy_btn = tk.Button(actions, text="Copiar", command=self.copy_text, state="disabled",
                                  bg="#1d2c43", fg=TEXT, relief="flat", font=("Segoe UI", 9, "bold"), padx=13, pady=8)
        self.copy_btn.pack(side="right")
        self.save_btn = tk.Button(actions, text="Guardar TXT", command=self.save_text, state="disabled",
                                  bg="#1d2c43", fg=TEXT, relief="flat", font=("Segoe UI", 9, "bold"), padx=13, pady=8)
        self.save_btn.pack(side="right", padx=(0, 8))

    def extract(self, language=None):
        if self.loading:
            return
        self._clear_result()
        video_id = get_video_id(self.url_entry.get())
        if not video_id:
            self.status.configure(text="Introduce una URL válida de YouTube.", fg="#ff999f")
            return
        self.loading = True
        self.button.configure(state="disabled", text="Obteniendo…")
        self.status.configure(text="Buscando subtítulos en YouTube…", fg="#8eb6ff")
        threading.Thread(target=self._worker, args=(video_id, language or ""), daemon=True).start()

    def _worker(self, video_id, language):
        try:
            languages = list_languages(video_id)
            selected = language if any(item["code"] == language for item in languages) else preferred_language(languages)
            text = fetch_transcript(video_id, selected)
            self.results.put(("result", (text, languages, selected)))
        except TranscriptError as error:
            self.results.put(("error", str(error)))
        except Exception:
            self.results.put(("error", "No se pudo obtener la transcripción. Inténtalo de nuevo."))

    def _drain_results(self):
        """Apply worker results on Tk's main thread; Tk calls from workers are unsafe."""
        try:
            while True:
                kind, payload = self.results.get_nowait()
                if kind == "result":
                    self._show_result(*payload)
                else:
                    self._show_error(payload)
        except queue.Empty:
            pass
        except tk.TclError:
            return
        try:
            if self.root.winfo_exists():
                self.root.after(80, self._drain_results)
        except tk.TclError:
            pass

    def _clear_result(self):
        self.languages = []
        self.current_language = ""
        self.language.configure(state="disabled", values=())
        self.output.configure(state="normal")
        self.output.delete("1.0", "end")
        self.output.configure(state="disabled")
        self.copy_btn.configure(state="disabled")
        self.save_btn.configure(state="disabled")

    def _show_result(self, text, languages, selected):
        self.loading = False
        self.button.configure(state="normal", text="Obtener transcripción")
        self.languages = languages
        codes = [item["code"] for item in languages]
        labels = [item["name"] + (" · automática" if item["generated"] else "") for item in languages]
        self.current_language = selected
        self.language.configure(state="readonly", values=labels)
        self.language.current(codes.index(selected))
        self.output.configure(state="normal")
        self.output.delete("1.0", "end")
        self.output.insert("1.0", text)
        self.output.configure(state="disabled")
        count = len(text.split())
        self.status.configure(text=f"Lista · {count:,} palabras · {len(languages)} idiomas disponibles".replace(",", "."), fg="#70d7a4")
        self.copy_btn.configure(state="normal")
        self.save_btn.configure(state="normal")

    def _show_error(self, message):
        self.loading = False
        self._clear_result()
        self.button.configure(state="normal", text="Obtener transcripción")
        self.status.configure(text=message, fg="#ff999f")

    def _select_language(self, _event):
        index = self.language.current()
        if index >= 0:
            code = self.languages[index]["code"]
            if code != self.current_language:
                self.extract(code)

    def copy_text(self):
        self.root.clipboard_clear()
        self.root.clipboard_append(self.output.get("1.0", "end-1c"))
        self.status.configure(text="Transcripción copiada.", fg="#70d7a4")

    def save_text(self):
        path = filedialog.asksaveasfilename(defaultextension=".txt", initialfile="transcripcion.txt",
                                            filetypes=[("Archivo de texto", "*.txt")])
        if path:
            try:
                with open(path, "w", encoding="utf-8") as file:
                    file.write(self.output.get("1.0", "end-1c"))
                self.status.configure(text="TXT guardado correctamente.", fg="#70d7a4")
            except OSError as error:
                self.status.configure(text=f"No se pudo guardar: {error}", fg="#ff999f")


if __name__ == "__main__":
    window = tk.Tk()
    App(window)
    window.mainloop()
