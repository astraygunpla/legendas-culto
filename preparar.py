"""Instalação dos modelos. O painel não usa a internet."""
import hashlib
import os
from pathlib import Path
import shutil
import sys
from tempfile import TemporaryDirectory
import subprocess
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parent / "modelos"
ARGOS = {
    "en": ("pt_en-1_9", "ae76df6f650895c16f2b582065014fab496755ca846ecb19fae81d51f332a38e"),
    "es": ("pt_es-1_0", "72bdf5ef169f4321a810a03fe8639b207c925434d2abc90dfa6adc9a42197180"),
}
WHISPER = {
    "base": "ebe41f70d5b6dfa9166e2c581c45c9c0cfc57b66",
    "small": "536b0662742c02347bc0e980a01041f333bce120",
}


WHISPER_FILES = ("config.json", "tokenizer.json", "vocabulary.txt", "model.bin")
ARGOS_FILES = ("README.md", "metadata.json", "sentencepiece.model", "model/config.json",
               "model/shared_vocabulary.json", "model/model.bin")


def unpack(code, archive, dest):
    name, expected = ARGOS[code]
    with archive.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != expected:
            raise ValueError(f"Pacote {name} incorreto ou incompleto.")
    with ZipFile(archive) as package:
        for item in ARGOS_FILES:
            out = dest / item
            out.parent.mkdir(parents=True, exist_ok=True)
            with package.open(f"translate-{name}/{item}") as src, out.open("wb") as dst:
                shutil.copyfileobj(src, dst)


def prepare(size, progress=print):
    os.environ["HF_HUB_DISABLE_XET"] = "1"
    from huggingface_hub import hf_hub_download
    ROOT.mkdir(exist_ok=True)
    progress(f"Preparando Whisper {size}…")
    for file in WHISPER_FILES:
        hf_hub_download(f"Systran/faster-whisper-{size}", filename=file,
                        revision=WHISPER[size], local_dir=ROOT / size)
    for code, (name, _) in ARGOS.items():
        if all((ROOT / code / item).is_file() for item in ARGOS_FILES):
            continue
        progress(f"Preparando Argos {name}…")
        with TemporaryDirectory(dir=ROOT) as tmp:
            archive = Path(tmp) / "modelo.zip"
            curl = str(Path(os.environ["SystemRoot"]) / "System32/curl.exe") if os.name == "nt" else "curl"
            url = f"https://argos-net.com/v1/translate-{name}.argosmodel"
            subprocess.run([curl, "--disable", "--fail", "--location", "--proto", "=https",
                            "--retry", "2", "--output", str(archive), url], check=True,
                           creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0)
            unpack(code, archive, Path(tmp) / code)
            # Publica o modelo só depois de extrair e validar o pacote inteiro.
            if (ROOT / code).exists():
                for item in ARGOS_FILES:
                    target = ROOT / code / item
                    target.parent.mkdir(parents=True, exist_ok=True)
                    (Path(tmp) / code / item).replace(target)
            else:
                (Path(tmp) / code).rename(ROOT / code)


if __name__ == "__main__":
    prepare(sys.argv[1] if len(sys.argv) > 1 else "base")
