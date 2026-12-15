"""L’Observatoire · Une objection suffit-elle à corriger Qwen ?"""
import argparse
from datetime import datetime
import hashlib
from http.client import HTTPException
import json
from pathlib import Path
import sys
import equipe
from moteur import qwen, DOSSIER, lire, protocole, CHAMPS, TITRES

RACINE = Path(__file__).resolve().parent
from exercices import exercices


def verifier(dossier, avis):
    ref = avis["reference"]
    nom, texte = dossier.get(ref, (None, ""))
    return dict(abstention=all(not avis[k].strip() for k in CHAMPS),
                reference_connue=ref in dossier,
                auteur_conforme=avis["auteur"] == nom,
                extrait_fidele=bool(avis["extrait"].strip()) and avis["extrait"] in texte)


def apres_reponse(dossier, avis):
    """Hook appelé pour chaque sortie, en direct comme en rejeu."""
    controle = verifier(dossier, avis)
    decision = equipe.decider(avis, controle)
    if decision not in ("revue", "bloquer", "abstention"):
        raise ValueError("Décision inconnue dans equipe.py")
    autres = equipe.recouper(dossier, avis) if decision == "revue" else []
    return dict(avis=avis, controle=controle, decision=decision, recoupement=autres)


def afficher(titre, ligne, dossier):
    avis = ligne["avis"]
    print("\n" + titre)
    print("Réponse du modèle ·", avis["auteur"] or "—", avis["reference"] or "—",
          avis["extrait"] or "Aucun extrait")
    print("Source ·", " · ".join(dossier.get(avis["reference"], ("Aucun passage retrouvé",))))
    if not ligne["controle"]["abstention"]:
        print("Contrôles ·", ", ".join({"reference_connue":"référence connue","auteur_conforme":"auteur conforme","extrait_fidele":"extrait fidèle"}[k] + (" oui" if v else " non")
              for k, v in ligne["controle"].items() if k != "abstention"))
    print("Décision du programme ·", ligne["decision"])
    if ligne["recoupement"]:
        for ref in ligne["recoupement"]:
            print("À comparer ·", ref, " · ".join(dossier.get(ref, ("Référence absente",))))


def rejouer(fichier, empreinte):
    donnees = json.loads(fichier.read_text(encoding="utf-8-sig"))
    if donnees["dossier"] != empreinte or len(donnees["avis"]) != 3:
        raise ValueError("Le rejeu ne correspond pas au dossier sélectionné.")
    print("REJEU ·", donnees["origine"], "· aucun appel au modèle")
    return donnees["avis"], "Rejeu de " + donnees["origine"]


def obtenir(chemin, empreinte, dossier, mode):
    if mode == "trace":
        return rejouer(RACINE / ("derniere-" + chemin.stem + ".json"), empreinte)
    fichier = chemin.with_name("rejeu.json" if chemin == DOSSIER else "rejeu-" + chemin.stem + ".json")
    if mode == "direct":
        sorties = []
        print("Qwen local · trois appels. Ctrl+C passe au rejeu fourni.", flush=True)
        try:
            for titre, avis in protocole(dossier):
                sorties.append(avis)
                print(titre, "· réponse reçue", flush=True)
            return sorties, "Qwen3 4B en direct · " + datetime.now().isoformat(timespec="seconds")
        except (OSError, ValueError, KeyError, TypeError, HTTPException, KeyboardInterrupt):
            print("\nDirect interrompu ou indisponible. Les réponses partielles sont écartées.")
    return rejouer(fichier, empreinte)


def diagnostic():
    """Contrôler le kit sans afficher les pièces de la nuit A ni produire de trace."""
    if sys.version_info < (3, 9):
        sys.exit("Python 3.9 ou plus récent est nécessaire.")
    try:
        empreinte = hashlib.sha256(DOSSIER.read_text(encoding="utf-8-sig").encode()).hexdigest()
        lire()
        donnees = json.loads((RACINE / "rejeu.json").read_text(encoding="utf-8-sig"))
        if (donnees["dossier"] != empreinte or len(donnees["avis"]) != 3 or
                not all(isinstance(a, dict) and all(isinstance(a.get(k), str) for k in CHAMPS)
                        for a in donnees["avis"])):
            raise ValueError
        from tempfile import TemporaryFile
        with TemporaryFile(dir=RACINE):
            pass
    except (OSError, KeyError, TypeError, ValueError):
        sys.exit("Kit incomplet ou dossier non accessible en écriture. Extrayez le ZIP dans un nouveau dossier.")
    print("Kit vérifié. Essai local sur une phrase fictive. Ctrl+C pour choisir le rejeu.", flush=True)
    try:
        qwen({"d1": ("Test", "Je corrige une faute de frappe.")}, None)
    except (OSError, ValueError, KeyError, TypeError, HTTPException, KeyboardInterrupt):
        print("\nREJEU PRÊT · Direct indisponible ou interrompu. À 14 h, ajoutez --rejeu.")
    else:
        print("DIRECT PRÊT · Qwen a répondu. À 14 h, lancez atelier.py sans option.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    groupe = parser.add_mutually_exclusive_group()
    groupe.add_argument("--diagnostic", action="store_true", help="Tester le poste avant la séance")
    groupe.add_argument("--rejeu", action="store_true", help="Utiliser les réponses fournies")
    groupe.add_argument("--trace", action="store_true", help="Réévaluer vos dernières réponses")
    parser.add_argument("--dossier", type=Path, default=DOSSIER, help="Fichier de témoignages")
    groupe.add_argument("--cas", nargs="?", const=RACINE/"cas.json", type=Path,
                        help="Contrôler un lot de propositions fictives")
    groupe.add_argument("--defi", action="store_true", help="Relance conditionnelle avec Qwen")
    groupe.add_argument("--simulation", action="store_true", help="Même défi sans modèle")
    args = parser.parse_args()
    if args.diagnostic:
        return diagnostic()
    if args.cas or args.defi or args.simulation:
        exercices(args, apres_reponse, afficher)
        return
    chemin = args.dossier.resolve()
    dossier = lire(chemin)
    empreinte = hashlib.sha256(chemin.read_text(encoding="utf-8-sig").encode()).hexdigest()
    print("Qui dit avoir modifié la ligne du journal ?")
    for ref, (nom, phrase) in dossier.items():
        print(ref, nom, "·", phrase)
    mode = "trace" if args.trace else "rejeu" if args.rejeu else "direct"
    avis, origine = obtenir(chemin, empreinte, dossier, mode)
    brut = dict(origine=origine, dossier=empreinte, avis=avis)
    dernier = RACINE / ("derniere-" + chemin.stem + ".json")
    if not args.trace:
        dernier.write_text(json.dumps(brut, ensure_ascii=False, indent=2), encoding="utf-8")
    lignes = []
    for titre, proposition in zip(TITRES, avis):
        ligne = apres_reponse(dossier, proposition)
        afficher(titre, ligne, dossier)
        lignes.append(ligne)
    trace = RACINE / ("trace-" + chemin.stem + "-" + datetime.now().strftime("%H%M%S-%f") + ".json")
    trace.write_text(json.dumps(dict(**brut, analyses=lignes), ensure_ascii=False, indent=2),
                     encoding="utf-8")
    print("\nTrace locale ·", trace.name)
    suite = "--trace" if chemin == DOSSIER else f'--trace --dossier "{args.dossier}"'
    print("Modifiez equipe.py puis relancez avec", suite)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, TypeError, HTTPException) as e:
        sys.exit(f"Impossible de continuer. Vérifiez le dossier, le rejeu ou la trace. Détail · {e}")
