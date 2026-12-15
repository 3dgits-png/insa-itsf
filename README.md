# Quand l’IA se ment à elle-même

INSA Lyon · 16 décembre 2026 · Jeremy Morant

Une IA cite un témoin. La citation figure bien dans le dossier. Est-ce suffisant pour accepter sa conclusion ? Cet après-midi, vous écrirez deux contrôles en Python et vous chercherez un cas qui leur échappe.

**[Télécharger Atelier-etudiants.zip](https://github.com/3dgits-png/insa-itsf/releases/download/qwen3-4b-v1/Atelier-etudiants.zip)** · [Fiche de travail recto verso](supports/Installation-Qwen.pdf) · [Consignes de l’atelier](kit-etudiant/README.md)

## Avant la séance

Un ordinateur par équipe de trois ou quatre suffit. Installez [Python 3.9 ou plus récent](https://www.python.org/downloads/). Le projet utilise la bibliothèque standard de Python. Aucune clé d’API ni installation de paquets Python à prévoir.

Pour utiliser Qwen en direct, installez [Ollama](https://ollama.com/download), ouvrez-le et exécutez `ollama pull qwen3:4b` dans un terminal **avant de venir**. Le modèle pèse environ 2,5 Go. Sous Linux, si le service est arrêté, lancez `ollama serve` dans un autre terminal. Une fois le modèle installé, le calcul se fait sur votre machine. Si vous avez déjà Qwen3 4B dans Ollama, passez au diagnostic.

## 11 h 30 · Vérifier le poste

Extrayez le ZIP et ouvrez un terminal **dans le dossier qui contient `atelier.py`**. Dans une copie du dépôt GitHub ou du projet complet, c’est le dossier `kit-etudiant`. Sous Windows, tapez `powershell` dans la barre d’adresse de l’Explorateur et validez. Sous macOS ou Linux, tapez `cd` suivi d’une espace, glissez le dossier dans le terminal et validez.

| Action | Windows | macOS ou Linux |
|---|---|---|
| Vérifier le poste avant midi | `py -3 atelier.py --diagnostic` | `python3 atelier.py --diagnostic` |
| À 14 h · Direct | `py -3 atelier.py` | `python3 atelier.py` |
| À 14 h · Rejeu | `py -3 atelier.py --rejeu` | `python3 atelier.py --rejeu` |

Avant midi, lancez uniquement le diagnostic. Il utilise un exemple indépendant de l’enquête. Si la commande `py` manque sous Windows, vérifiez `python --version` puis remplacez `py -3` par `python` si la version convient.

- **DIRECT PRÊT** · Qwen a répondu. Gardez Ollama disponible pour 14 h.
- **REJEU PRÊT** · Vous pourrez utiliser les réponses enregistrées avec Python seul. Si Qwen tarde, Ctrl+C pendant l’appel permet aussi de passer au rejeu.
- **Aucun statut** · Vérifiez que le ZIP est extrait en entier et signalez le problème avant midi.

## 14 h · L’Observatoire

Lisez `dossier.txt` et notez votre hypothèse avant de lancer les trois essais. Comparez la première réponse, la réponse après objection et la réponse après vérification de la citation. Conservez le mode réellement utilisé sur la fiche.

À partir de 15 h, modifiez uniquement [equipe.py](kit-etudiant/equipe.py). Des échecs aux tests sont prévus au départ. Suivez les [étapes de programmation et de validation](kit-etudiant/README.md). À 16 h 20, l’animateur vous remettra la nuit B séparément.

[Présentation du matin](supports/Matin.pdf) · [Présentation de l’après-midi](supports/Qwen-local.pdf) · [Fiche de travail](supports/Installation-Qwen.pdf)

## Autre installation de Qwen depuis GitHub

Si vous préférez récupérer le modèle depuis GitHub, téléchargez le [projet complet avec installateur](https://github.com/3dgits-png/insa-itsf/releases/download/qwen3-4b-v1/Observatoire.zip). Il contient aussi le kit étudiant et les trois supports. Choisissez un seul dossier de travail.

Avec Python et Ollama installés, ouvrez Ollama puis lancez `py -3 installer.py` sous Windows ou `python3 installer.py` sous macOS ou Linux depuis le dossier contenant `installer.py`. L’installateur réutilise le modèle présent ou télécharge les [deux parties du modèle Qwen3 4B](https://github.com/3dgits-png/insa-itsf/releases/tag/qwen3-4b-v1), vérifie leurs empreintes SHA-256, importe le modèle dans Ollama et lance le diagnostic. Prévoyez de la place pour le fichier et sa copie dans Ollama. Pour la suite, ouvrez `kit-etudiant`.

En cas de coupure, relancez la commande dans le même dossier. L’option `--ollama` permet d’utiliser le registre d’Ollama. Sans réseau, demandez le kit USB à l’animateur. Les poids sont distribués sous [licence Apache 2.0](kit-etudiant/LICENCE-QWEN.txt).
