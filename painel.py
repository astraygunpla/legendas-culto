import math
import queue
import threading
import tkinter as tk
from tkinter import ttk
from tkinter.font import Font
from time import monotonic

import numpy as np
from scipy.signal import resample_poly
import sounddevice as sd

from motor import Argos, Chunks, ENSAIO, Gemma, IDIOMAS, Speech, infer
from preparar import ROOT, WHISPER


def convert(audio, rate):
    if rate == 16000:
        return audio
    divisor = math.gcd(rate, 16000)
    return resample_poly(audio, 16000 // divisor, rate // divisor).astype("float32")


def listen(device, speech, translator, stop, send):
    rate = round(sd.query_devices(device, "input")["default_samplerate"])
    chunks = Chunks()
    pending = queue.Queue(maxsize=1)
    dropped = threading.Event()

    def capture(data, frames, timing, status):
        if stop.is_set():
            raise sd.CallbackStop
        if status:
            dropped.set()
        segment = chunks.feed(data[:, 0].copy())
        if segment is None:
            return
        if pending.full():
            try:
                pending.get_nowait()
                dropped.set()
            except queue.Empty:
                pass
        pending.put_nowait((monotonic(), segment))

    with sd.InputStream(device=device, samplerate=rate, channels=1, dtype="float32",
                        blocksize=round(rate / 20), callback=capture) as stream:
        send("status", "Ao vivo · aguardando fala")
        while not stop.is_set():
            if not stream.active:
                raise RuntimeError("Entrada desconectada. Confira a mesa e reinicie.")
            try:
                end, samples = pending.get(timeout=0.2)
            except queue.Empty:
                continue
            pt, target, asr, mt = infer(speech, translator, convert(samples, rate))
            if dropped.is_set() or monotonic() - end > 6:
                send("status", "Atraso ou perda de áudio. Use Base + Argos e feche outros programas.")
                dropped.clear()
                continue
            if target:
                send("caption", pt, target, f"Ao vivo · fala {asr:.2f} s · tradução {mt:.2f} s")


def worker(size, backend, code, device, rehearsal, stop, events):
    def send(*args):
        if not stop.is_set():
            events.put(args)
    try:
        translator = (Argos if backend == "Argos" else Gemma)(code)
        start = monotonic()
        example = translator(ENSAIO)
        if rehearsal:
            send("caption", ENSAIO, example, f"Ensaio de tradução · {monotonic()-start:.2f} s")
        elif not stop.is_set():
            speech = Speech(size)
            speech(np.zeros(16000, dtype="float32"))
            if not stop.is_set():
                listen(device, speech, translator, stop, send)
    except Exception as exc:
        send("status", f"Falha · {exc}")
    finally:
        events.put(("done",))


class Panel:
    def __init__(self, root):
        self.root = root
        self.stop = threading.Event()
        self.events = queue.SimpleQueue()
        self.projector = None
        self.hidden = False
        self.expires = 0
        self.status = tk.StringVar(value="Em espera")
        self.original = tk.StringVar()
        self.translation = tk.StringVar()
        root.title("Legendas do culto  ·  Português do Brasil")
        root.minsize(780, 525)
        frame = ttk.Frame(root, padding=22)
        frame.pack(fill="both", expand=True)
        frame.columnconfigure(0, weight=1)
        frame.rowconfigure(5, weight=1)
        ttk.Label(frame, text="Legendas do culto", font=("Segoe UI", 19, "bold")).grid(sticky="w")
        ttk.Label(frame, textvariable=self.status, wraplength=720).grid(sticky="w", pady=(3,16))
        devices = sd.query_devices()
        self.inputs = {f"{i} · {d['name']} ({sd.query_hostapis(d['hostapi'])['name']})": i
                       for i, d in enumerate(devices) if d["max_input_channels"] > 0}
        self.selectors = []
        def picker(parent, name, choices, width):
            ttk.Label(parent, text=name).pack(side="left", padx=(0,6))
            box = ttk.Combobox(parent, values=list(choices), state="readonly", width=width)
            box.pack(side="left", padx=(0,12), expand=True, fill="x")
            if choices:
                box.current(0)
            self.selectors.append(box)
            return box

        row = ttk.Frame(frame)
        row.grid(sticky="ew", pady=5)
        self.input = picker(row, "Microfone ou mesa", self.inputs, 55)
        if sd.default.device[0] in self.inputs.values():
            self.input.current(list(self.inputs.values()).index(sd.default.device[0]))
        row = ttk.Frame(frame)
        row.grid(sticky="ew", pady=5)
        self.size = picker(row, "Whisper", [s for s in WHISPER if (ROOT / s / "model.bin").exists()], 7)
        self.backend = picker(row, "Tradutor", ["Argos", "TranslateGemma 4B"], 20)
        self.language = picker(row, "Idioma", IDIOMAS, 12)
        self.language.bind("<<ComboboxSelected>>", lambda _: self.clear())
        row = ttk.Frame(frame)
        row.grid(sticky="ew", pady=15)
        self.live = ttk.Button(row, text="Iniciar ao vivo", command=lambda: self.start(False))
        self.demo = ttk.Button(row, text="Testar tradução", command=lambda: self.start(True))
        self.end = ttk.Button(row, text="Parar", command=self.cancel, state="disabled")
        self.hide = ttk.Button(row, text="Ocultar · F8", command=self.blackout)
        for button in (self.live, self.demo, self.end, self.hide,
                       ttk.Button(row, text="Projeção", command=self.project)):
            button.pack(side="left", expand=True, fill="x", padx=2)
        tk.Label(frame, textvariable=self.translation, bg="black", fg="white", wraplength=690,
                 font=("Segoe UI", 21, "bold"), pady=15).grid(sticky="nsew")
        ttk.Label(frame, textvariable=self.original, wraplength=715, font=("Segoe UI", 12)).grid(
            sticky="w", pady=(10,5))
        ttk.Label(frame, text="Arraste a projeção para o datashow e pressione F11. Esc sai da tela cheia.").grid(sticky="w")
        root.bind_all("<F8>", lambda _: self.blackout())
        root.protocol("WM_DELETE_WINDOW", self.quit)
        self.poll()

    def start(self, rehearsal):
        if not rehearsal and (not self.input.get() or not self.size.get()):
            self.status.set("Confira o microfone e a instalação do Whisper. Reabra o painel.")
            return
        self.clear()
        self.stop.clear()
        self.status.set("Preparando modelos…")
        for w in [self.live, self.demo, *self.selectors]:
            w.configure(state="disabled")
        self.end.configure(state="normal")
        args = (self.size.get(), self.backend.get(), IDIOMAS[self.language.get()],
                self.inputs.get(self.input.get()), rehearsal, self.stop, self.events)
        threading.Thread(target=worker, args=args, daemon=True).start()

    def cancel(self):
        self.stop.set()
        self.clear()
        self.status.set("Parando…")

    def quit(self):
        self.stop.set()
        self.root.destroy()

    def clear(self):
        self.original.set("")
        self.translation.set("")
        self.expires = 0
        self.paint()

    def poll(self):
        while not self.events.empty():
            kind, *data = self.events.get()
            if kind == "done":
                self.end.configure(state="disabled")
                for widget in self.selectors:
                    widget.configure(state="readonly")
                for widget in (self.live, self.demo):
                    widget.configure(state="normal")
                if self.stop.is_set():
                    self.status.set("Em espera")
            elif not self.stop.is_set():
                if kind == "caption":
                    self.original.set(data[0])
                    self.translation.set(data[1])
                    self.expires = monotonic() + 10
                    self.paint()
                elif data[-1].startswith("Falha"):
                    self.clear()
                self.status.set(data[-1])
        if self.expires and monotonic() >= self.expires:
            self.clear()
        self.root.after(50, self.poll)

    def blackout(self):
        self.hidden = not self.hidden
        self.hide.configure(text="Mostrar · F8" if self.hidden else "Ocultar · F8")
        self.paint()

    def project(self):
        if self.projector:
            self.projector.lift()
            return
        win = self.projector = tk.Toplevel(self.root, background="black")
        win.title("Datashow · F11 para tela cheia")
        win.geometry("800x450")
        self.last_draw = None
        self.font = Font(family="Segoe UI", weight="bold", size=-40)
        self.label = tk.Label(win, fg="white", bg="black", font=self.font)
        self.label.place(relx=0.5, rely=0.5, anchor="center")
        win.bind("<F11>", lambda _: win.attributes("-fullscreen", not win.attributes("-fullscreen")))
        win.bind("<Escape>", lambda _: win.attributes("-fullscreen", False))
        win.bind("<Configure>", lambda e: self.paint() if e.widget == win else None)
        win.protocol("WM_DELETE_WINDOW", self.close_projector)

    def close_projector(self):
        self.projector.destroy()
        self.projector = None

    def paint(self):
        if not self.projector:
            return
        w, h = self.projector.winfo_width(), self.projector.winfo_height()
        text = "" if self.hidden else self.translation.get()
        if (w, h, text) == self.last_draw:
            return
        self.last_draw = (w, h, text)
        self.label.configure(text=text, wraplength=max(1, int(w*0.89)))
        size = max(12, int(min(w*0.051, h*0.095)))
        self.font.configure(size=-size)
        while size > 12 and self.label.winfo_reqheight() > h*0.86:
            size -= 2
            self.font.configure(size=-size)


if __name__ == "__main__":
    root = tk.Tk()
    Panel(root)
    root.mainloop()
