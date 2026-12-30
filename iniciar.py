"""Entrada do aplicativo para Windows, com instalação dos modelos por usuário."""
import os
from pathlib import Path
import queue
import sys
import threading
import tkinter as tk
from tkinter import messagebox, ttk
import traceback

import preparar

DATA = Path(os.environ["LOCALAPPDATA"]) / "Legendas do Culto"
preparar.ROOT = DATA / "modelos"


def ready():
    files = {lang: preparar.ARGOS_FILES for lang in preparar.ARGOS}
    files["base"] = preparar.WHISPER_FILES
    return all((preparar.ROOT / folder / name).is_file()
               for folder, names in files.items() for name in names)


def download(root, test):
    window = tk.Toplevel(root)
    window.title("Legendas do Culto")
    window.resizable(False, False)
    frame = ttk.Frame(window, padding=24)
    frame.pack()
    ttk.Label(frame, text="Preparando as legendas", font=("Segoe UI", 15, "bold")).pack(anchor="w")
    ttk.Label(frame, text="O primeiro uso baixa cerca de 270 MB de modelos.\n"
              "Mantenha a conexão até o painel abrir.", padding=(0, 12)).pack(anchor="w")
    bar = ttk.Progressbar(frame, mode="indeterminate", length=380)
    bar.pack()
    bar.start()
    status = tk.StringVar(value="Conectando…")
    ttk.Label(frame, textvariable=status).pack(anchor="w", pady=(10, 0))
    events = queue.SimpleQueue()
    finished = False
    failure = None

    def run():
        try:
            preparar.prepare("base", events.put)
        except Exception as exc:
            events.put(exc)
        else:
            events.put(None)

    def start():
        threading.Thread(target=run, daemon=True).start()

    def poll():
        nonlocal finished, failure
        while not events.empty():
            event = events.get()
            if event is None:
                finished = True
                window.destroy()
                return
            if isinstance(event, Exception):
                if test:
                    failure = event
                    window.destroy()
                    return
                if not messagebox.askretrycancel("Falha no download",
                        f"Confira a conexão e tente novamente.\n\n{str(event)[:400]}", parent=window):
                    window.destroy()
                    return
                start()
            else:
                status.set(event)
        window.after(100, poll)

    start()
    poll()
    root.wait_window(window)
    if failure:
        raise failure
    return finished


def main():
    DATA.mkdir(parents=True, exist_ok=True)
    test = "--teste" in sys.argv
    root = tk.Tk()
    root.withdraw()
    if not ready() and not download(root, test):
        root.destroy()
        return
    os.environ["HF_HUB_OFFLINE"] = "1"
    import painel
    if test:
        root.destroy()
        import unittest
        import testar
        import numpy as np
        from motor import Speech
        Speech("base")(np.zeros(32000, dtype="float32"))
        suite = unittest.defaultTestLoader.loadTestsFromModule(testar)
        result = unittest.TextTestRunner(verbosity=2).run(suite)
        if not result.wasSuccessful():
            raise RuntimeError("Falha nos testes")
        return
    painel.Panel(root)
    root.deiconify()
    root.mainloop()


if __name__ == "__main__":
    testing = "--teste" in sys.argv
    output = Path(sys.executable).with_name("teste.log") if testing else os.devnull
    with open(output, "w", encoding="utf-8") as log:
        sys.stdout = sys.stderr = log
        try:
            main()
        except Exception as exc:
            if testing:
                traceback.print_exc()
            else:
                messagebox.showerror("Legendas do Culto", f"Não foi possível iniciar o painel.\n\n{exc}")
            sys.exit(1)
        finally:
            sys.stdout = sys.stderr = None
