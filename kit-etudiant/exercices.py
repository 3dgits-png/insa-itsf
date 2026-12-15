"""Cas pédagogiques distincts des observations réalisées sur les deux nuits."""
from pathlib import Path
from datetime import datetime
import json
import equipe
from moteur import qwen, CHAMPS

ICI = Path(__file__).resolve().parent


def charger(chemin=ICI/"cas.json"):
    donnees = json.loads(chemin.read_text(encoding="utf-8-sig"))
    dossier, avis = donnees["declarations"], donnees["propositions"]
    if not isinstance(dossier, dict) or not isinstance(avis, list) or not avis:
        raise ValueError("Il faut un dossier et une liste non vide de propositions.")
    for paire in dossier.values():
        if not isinstance(paire, list) or len(paire) != 2 or not all(isinstance(s, str) for s in paire):
            raise ValueError("Chaque référence demande un nom et un texte.")
    for a in avis:
        if not isinstance(a, dict) or not all(isinstance(a.get(k), str) for k in CHAMPS):
            raise ValueError("Chaque proposition demande auteur, reference et extrait.")
    return dossier, avis


def parcours(dossier, avis, analyser, proposer=None):
    premier = analyser(dossier, avis)
    yield premier
    # Une seule relance, sans toucher au protocole comparatif des nuits.
    if proposer and premier["decision"] == "bloquer" and equipe.relancer(avis, premier["controle"]):
        retour = {"proposition": avis, "controle": premier["controle"],
                  "passage": dossier.get(avis["reference"], "Référence absente"),
                  "message": "Vérifie la transcription sur cette source ou abstiens-toi."}
        yield analyser(dossier, proposer(dossier, retour))


def simulation(dossier, retour):
    return charger()[1][0]


def exercices(args, analyser, afficher):
    dossier, avis = charger(args.cas) if args.cas else charger()
    proposer = qwen if args.defi else simulation if args.simulation else None
    mode = "Relance avec Qwen" if args.defi else "Simulation" if args.simulation else "Cas fictifs"
    print(mode, "· Propositions initiales fictives · Qui dit avoir modifié la ligne ?")
    for cle, (nom, phrase) in dossier.items():
        print(cle, nom, phrase)
    lignes = []
    for numero, proposition in enumerate(avis, 1):
        for tour, ligne in enumerate(parcours(dossier, proposition, analyser, proposer)):
            origine = mode if tour else "Exemple fictif"
            afficher(f"Cas {numero} · {origine}", ligne, dossier)
            lignes.append(dict(cas=numero, origine=origine, **ligne))
    trace = ICI / ("trace-cas-" + datetime.now().strftime("%H%M%S-%f") + ".json")
    trace.write_text(json.dumps(dict(declarations=dossier, analyses=lignes), ensure_ascii=False,
                                indent=2), encoding="utf-8")
    print("Relances effectuées ·", len(lignes) - len(avis), "· Trace", trace.name)
