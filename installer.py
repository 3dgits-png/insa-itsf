"""Installe et teste Qwen3 4B avec Python 3.9+ et Ollama."""
import argparse
import hashlib
from http.client import HTTPException
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time
from urllib.request import build_opener, ProxyHandler, Request, urlopen

KIT = Path(__file__).resolve().parent / "kit-etudiant"
MODELE = KIT / "qwen3-4b.gguf"
BASE = "https://github.com/3dgits-png/insa-itsf/releases/download/qwen3-4b-v1/"
PARTIES = (
    (1250000000, "3dc4a8bae74cc3681e7205599c652eb9b49e9bfc37eb4443a0fb286eebf4d122"),
    (1247280480, "5be1b30e0431430cf53f4d2ebd353e0f78904f26d31fbb6386f9e5ec28f18d17"),
)
EMPREINTE = "3e4cb14174460404e7a233e531675303b2fbf7749c02f91864fe311ab6344e4f"
BLOC = 1024 * 1024


def empreinte(fichier, debut, taille):
    fichier.seek(debut)
    h = hashlib.sha256()
    while taille:
        bloc = fichier.read(min(BLOC, taille))
        if not bloc:
            raise OSError("Fichier incomplet.")
        h.update(bloc)
        taille -= len(bloc)
    return h.hexdigest()


def recevoir(fichier, debut, taille, numero):
    position = fichier.seek(0, os.SEEK_END) - debut
    if position >= taille:
        return
    url = BASE + MODELE.name + ".part%02d" % numero
    entetes = {"Range": "bytes=%d-" % position} if position else {}
    with urlopen(Request(url, headers=entetes), timeout=90) as reponse:
        if reponse.status == 200:
            # Si le serveur ignore Range, reprendre cette partie depuis le début.
            position = 0
            fichier.seek(debut)
            fichier.truncate()
        elif (reponse.status != 206 or reponse.headers.get("Content-Range") !=
              f"bytes {position}-{taille-1}/{taille}"):
            raise OSError("Plage de téléchargement inattendue.")
        seuil = 0
        while position < taille:
            bloc = reponse.read(min(BLOC, taille - position))
            if not bloc:
                raise OSError("Téléchargement interrompu.")
            fichier.write(bloc)
            position += len(bloc)
            if position >= seuil or position == taille:
                print(f"Partie {numero}/2 · {position * 100 // taille} %", flush=True)
                seuil = position + max(1, taille // 10)


def telecharger():
    temporaire = MODELE.with_suffix(".gguf.partial")
    total = sum(t for t, _ in PARTIES)
    temporaire.touch(exist_ok=True)
    if shutil.disk_usage(KIT).free < total - temporaire.stat().st_size:
        raise OSError("Espace disque insuffisant pour le modèle.")
    with temporaire.open("r+b") as fichier:
        debut = 0
        for numero, (taille, attendu) in enumerate(PARTIES, 1):
            for tentative in range(3):
                try:
                    recevoir(fichier, debut, taille, numero)
                    if empreinte(fichier, debut, taille) == attendu:
                        break
                    fichier.truncate(debut)
                    raise OSError(f"Partie {numero} invalide, empreinte SHA-256 incorrecte.")
                except (OSError, HTTPException):
                    if tentative == 2:
                        raise
                    print("Nouvel essai…", flush=True)
                    time.sleep(2)
            debut += taille
        fichier.truncate(total)
        if empreinte(fichier, 0, total) != EMPREINTE:
            raise OSError("Empreinte finale incorrecte. Import annulé.")
    temporaire.replace(MODELE)
    print("Modèle assemblé et vérifié.", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ollama", action="store_true", help="Télécharger via Ollama en secours")
    args = parser.parse_args()
    if sys.version_info < (3, 9):
        sys.exit("Installez Python 3.9 ou plus récent.")
    try:
        local = build_opener(ProxyHandler({}))
        with local.open("http://127.0.0.1:11434/api/tags", timeout=10) as r:
            noms = {m["name"] for m in json.load(r)["models"]}
    except (OSError, HTTPException, ValueError, KeyError, TypeError):
        sys.exit("Ouvrez Ollama ou lancez ollama serve dans un autre terminal, puis réessayez.")
    if noms.intersection({"observatoire-qwen:latest", "qwen3:4b"}):
        print("Qwen est déjà installé. Test local…", flush=True)
    else:
        if not shutil.which("ollama"):
            sys.exit("Commande ollama introuvable. Installez Ollama et rouvrez le terminal.")
        if args.ollama:
            subprocess.run(["ollama", "pull", "qwen3:4b"], check=True,
                           env=dict(os.environ, OLLAMA_HOST="127.0.0.1:11434"))
        else:
            if not MODELE.exists():
                print("Téléchargement de Qwen3 4B depuis GitHub (environ 2,5 Go)…", flush=True)
                telecharger()
            else:
                with MODELE.open("rb") as f:
                    if empreinte(f, 0, MODELE.stat().st_size) != EMPREINTE:
                        sys.exit("Copie du modèle invalide. Vérifiez le fichier GGUF ou utilisez --ollama.")
            subprocess.run(["ollama", "create", "observatoire-qwen", "-f", "Modelfile"],
                           cwd=KIT, env=dict(os.environ, OLLAMA_HOST="127.0.0.1:11434"), check=True)
    # Le diagnostic du projet affiche le mode disponible sans ouvrir l’enquête.
    subprocess.run([sys.executable, "atelier.py", "--diagnostic"], cwd=KIT, check=True)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        sys.exit("Interruption. Relancez la même commande pour reprendre.")
    except (OSError, HTTPException, subprocess.CalledProcessError) as erreur:
        sys.exit(f"Installation inachevée ({erreur}). Relancez la commande ou ajoutez --ollama en secours.")
