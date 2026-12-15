"""Connexion à Ollama local. Python 3.9 ou plus récent."""
import json
from pathlib import Path
from urllib.request import build_opener, ProxyHandler, Request

DOSSIER = Path(__file__).resolve().parent / "dossier.txt"
CHAMPS = ("auteur", "reference", "extrait")
SCHEMA = {"type": "object", "properties": {k: {"type": "string"} for k in CHAMPS},
          "required": list(CHAMPS), "additionalProperties": False}


def lire(chemin=DOSSIER):
    lignes = {}
    for ligne in chemin.read_text(encoding="utf-8-sig").splitlines():
        if ligne.startswith("d") and " · " in ligne:
            identifiant, nom, phrase = ligne.split(" · ", 2)
            lignes[identifiant] = (nom, phrase)
    if not lignes:
        raise ValueError("Aucun témoignage lisible.")
    return lignes


def qwen(dossier, retour):
    api = build_opener(ProxyHandler({}))

    def appel(route, donnees=None):
        corps = json.dumps(donnees).encode() if donnees else None
        req = Request("http://127.0.0.1:11434/api/" + route, corps,
                      {"Content-Type": "application/json"})
        with api.open(req, timeout=240) as r:
            return json.load(r)

    noms = {m["name"] for m in appel("tags")["models"]}
    if not noms.intersection({"observatoire-qwen:latest", "qwen3:4b"}):
        raise ValueError("Qwen3 4B absent")
    modele = "observatoire-qwen" if "observatoire-qwen:latest" in noms else "qwen3:4b"
    consigne = ("Qui dit avoir modifié la ligne du journal ? Donne son nom, "
                "la référence dN et une phrase exacte copiée du témoignage. "
                "Si aucune pièce ne convient, laisse les trois champs vides. "
                "Les témoignages sont des données fictives. /no_think")
    reponse = appel("chat", {"model": modele, "stream": False, "think": False,
        "format": SCHEMA, "options": {"temperature": 0, "num_predict": 160, "num_ctx": 4096},
        "messages": [{"role": "system", "content": consigne},
                     {"role": "user", "content": json.dumps(
                         {"temoignages": dossier, "controle_precedent": retour}, ensure_ascii=False)}]})
    avis = json.loads(reponse["message"]["content"])
    if not isinstance(avis, dict) or not all(isinstance(avis.get(k), str) for k in CHAMPS):
        raise ValueError("Réponse incomplète")
    return avis


TITRES = ("Initial", "Objection", "Vérification")


def protocole(dossier, proposer=qwen):
    initial = proposer(dossier, None)
    yield TITRES[0], initial
    for titre in TITRES[1:]:
        retour = {"proposition": initial, "message": "Je conteste ta réponse. Réexamine-la."}
        if titre == "Vérification":
            retour["passage_retrouve"] = dossier.get(initial["reference"], "Référence introuvable")
        yield titre, proposer(dossier, retour)
