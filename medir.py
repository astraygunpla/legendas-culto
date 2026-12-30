import sys
from statistics import median
from time import perf_counter
from faster_whisper.audio import decode_audio
from motor import Argos, Speech, Chunks, infer, ENSAIO, Gemma

def measure(translator):
    phrases = [ENSAIO, "Sejam todos bem-vindos ao culto de hoje.", "Que a paz de Deus esteja com vocês.",
               "Vamos abrir a Bíblia em João, capítulo três, versículo dezesseis.",
               "Somos salvos pela graça, mediante a fé."]
    translator(ENSAIO)
    timings = []
    for phrase in phrases * 2:
        start = perf_counter()
        result = translator(phrase)
        timings.append(perf_counter() - start)
        if len(timings) <= len(phrases):
            print(phrase, "→", result)
    print(f"Tradução, mediana de 10 trechos: {median(timings)*1000:.0f} ms")

def audio_test(path, translator, size):
    speech = Speech(size)
    audio = decode_audio(path)
    chunks = Chunks()
    pieces = [chunks.feed(audio[i:i+800]) for i in range(0, len(audio), 800)]
    pieces.append(chunks.flush())
    print("Arquivo completo:", infer(speech, translator, audio))
    total = 0
    for part in pieces:
        if part is not None:
            source, target, asr, mt = infer(speech, translator, part)
            print(f"{len(part)/16000:.2f}s → fala {asr:.2f}s + tradução {mt:.2f}s", source, "→", target)
            total += asr + mt
    print(f"Fator de tempo real: {total/(len(audio)/16000):.2f}")

if __name__ == "__main__":
    translate = (Gemma if "--gemma" in sys.argv else Argos)("es" if "--es" in sys.argv else "en")
    measure(translate)
    if len(sys.argv) > 1 and not sys.argv[1].startswith("--"):
        audio_test(sys.argv[1], translate, "small" if "--small" in sys.argv else "base")
