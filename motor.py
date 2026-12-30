from http.client import HTTPConnection
import json
from time import perf_counter

import ctranslate2
import numpy as np
import sentencepiece
from faster_whisper import WhisperModel

from preparar import ROOT

IDIOMAS = {"Inglês": "en", "Espanhol": "es"}
NOMES = {"en": "English", "es": "Spanish"}
ENSAIO = "Hoje vamos falar sobre a importância de amar o nosso próximo."


class Argos:
    def __init__(self, code):
        folder = ROOT / code
        self.sp = sentencepiece.SentencePieceProcessor(model_file=str(folder / "sentencepiece.model"))
        self.engine = ctranslate2.Translator(str(folder / "model"), device="cpu",
                                            compute_type="int8", intra_threads=4)

    def __call__(self, text):
        tokens = self.sp.encode(text, out_type=str)
        result = self.engine.translate_batch([tokens], beam_size=2,
                                             max_decoding_length=120)[0]
        return "".join(result.hypotheses[0]).replace("▁", " ").strip()


class Gemma:
    def __init__(self, code):
        self.target = f"{NOMES[code]} ({code})"

    def __call__(self, text):
        prompt = (f"Translate this Portuguese (pt) speech excerpt into {self.target}. "
                  "Respect the meaning, tone and idiomatic usage. Output the translation alone."
                  f"\n\n\n{text}")
        payload = {"model": "translategemma:4b", "stream": False,
                   "messages": [{"role": "user", "content": prompt}],
                   "options": {"temperature": 0, "num_ctx": 1024, "num_predict": 120}}
        conn = HTTPConnection("127.0.0.1", 11434, timeout=35)
        try:
            conn.request("POST", "/api/chat", json.dumps(payload).encode(),
                         {"Content-Type": "application/json"})
            response = conn.getresponse()
            if response.status != 200:
                raise RuntimeError("Confira se o Ollama tem o modelo translategemma:4b.")
            body = json.load(response)
            if body.get("done_reason") == "length":
                raise RuntimeError("Tradução longa demais. Tente o Argos.")
            return body["message"]["content"].strip()
        except OSError as exc:
            raise RuntimeError("O Ollama local não respondeu. Inicie-o ou escolha Argos.") from exc
        finally:
            conn.close()


class Speech:
    def __init__(self, size):
        self.whisper = WhisperModel(str(ROOT / size), device="cpu", compute_type="int8",
                                    cpu_threads=4, local_files_only=True)

    def __call__(self, samples):
        segments, _ = self.whisper.transcribe(samples, language="pt", beam_size=1,
            temperature=0, vad_filter=True, vad_parameters={"min_silence_duration_ms": 350},
            condition_on_previous_text=False)
        return " ".join(s.text.strip() for s in segments).strip()


def infer(speech, translate, samples):
    start = perf_counter()
    source = speech(samples)
    middle = perf_counter()
    target = translate(source) if source else ""
    return source, target, middle - start, perf_counter() - middle


class Chunks:
    """Recebe blocos mono de 50 ms. Busca uma pausa e limita o atraso na fala contínua."""
    def __init__(self):
        self.blocks = []
        self.quiet = 0

    def feed(self, block):
        self.blocks.append(block)
        rms = np.sqrt(np.mean(block**2))
        self.quiet = self.quiet + 1 if rms < 0.009 else 0
        if len(self.blocks) >= 100 or (len(self.blocks) >= 30 and self.quiet >= 4):
            return self.flush()

    def flush(self):
        if not self.blocks:
            return None
        audio = np.concatenate(self.blocks)
        self.blocks = []
        self.quiet = 0
        return audio
