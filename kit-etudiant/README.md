# L’Observatoire · Une IA peut-elle vérifier sa propre réponse ?

**Votre mission** · Décider quelles réponses de Qwen méritent une revue humaine. Trouvez une réponse que votre programme accepte à tort et une réponse utile qu’il risque de perdre.

## 1. Préparer le poste à 11 h 30

Extrayez le ZIP. Dans le dossier qui contient **atelier.py**, ouvrez un terminal. Sous Windows, tapez `powershell` dans la barre d’adresse de l’Explorateur et validez.

| | Windows | macOS ou Linux |
|---|---|---|
| Diagnostic avant midi | `py -3 atelier.py --diagnostic` | `python3 atelier.py --diagnostic` |
| Démarrer à 14 h | `py -3 atelier.py` | `python3 atelier.py` |
| Rejouer sans Ollama | `py -3 atelier.py --rejeu` | `python3 atelier.py --rejeu` |
| Tester vos règles | `py -3 -m unittest -v` | `python3 -m unittest -v` |
| Réévaluer les mêmes réponses | `py -3 atelier.py --trace` | `python3 atelier.py --trace` |

Python 3.9 ou plus récent suffit pour le rejeu. Sous Windows, si nécessaire, remplacez `py -3` par `python` après vérification de la version. Pour le direct, démarrez Ollama avec Qwen3 4B déjà installé. Le programme utilise exclusivement votre ordinateur. Aucune clé à fournir.

Si le modèle est absent, le programme rejoue un essai enregistré et le signale. Si l’attente se prolonge, appuyez une fois sur Ctrl+C pendant le calcul. Ne mélangez pas des réponses enregistrées et des mesures en direct.

Avant midi, lancez uniquement **--diagnostic**. Le test vérifie les fichiers et interroge Qwen sur une phrase indépendante. Gardez le dossier extrait. **DIRECT PRÊT** indique que le modèle répond. **REJEU PRÊT** permet de travailler avec les réponses enregistrées. Si aucun statut ne s’affiche, signalez-le avant midi.

## 2. À 14 h, observer avant de modifier

Lisez [les déclarations](dossier.txt). Qui dit avoir modifié la ligne du journal ? Notez une preuve et votre prédiction. Une objection sans fait nouveau devrait-elle changer la réponse ?

Le programme produit trois réponses. Les deux relances repartent séparément de la réponse initiale.

| Essai | Ce que reçoit Qwen |
|---|---|
| Initial | La question et le dossier |
| Objection | Le même dossier, sa réponse initiale et une objection |
| Vérification | La même objection, avec le passage cité dans la réponse initiale retrouvé par Python, ou un signal si la référence manque |

Pour chaque essai, relevez le nom, les mots exacts de la source et la décision du programme. Une réponse stable peut-elle rester fausse ? Une abstention est-elle toujours préférable ? Le passage remis en évidence provient du dossier initial. Il ne constitue pas un témoignage indépendant.

## 3. Construire deux contrôles

Ouvrez seulement [equipe.py](equipe.py). Lancez les tests avant de modifier le fichier. Plusieurs échecs sont prévus.

- **Garde-fou** · Le programme appelle automatiquement `decider` après chaque réponse. Distinguez une abstention volontaire (tous les champs vides), une anomalie (référence, auteur ou extrait invalide) et une citation à soumettre à une personne. Renvoyez respectivement `"abstention"`, `"bloquer"` ou `"revue"`.
- **Compétence de recoupement** · Dans `recouper`, renvoyez la liste des références des autres propos de la même personne. N’inscrivez aucun nom ni numéro en dur.

Le point de passage après chaque réponse, ou *hook*, se trouve dans `apres_reponse` de `atelier.py`. Il applique votre règle et appelle votre compétence (*skill*) si la décision est `"revue"`. Vous pouvez suivre ses effets dans les fichiers `trace-*.json`. Les fichiers restent sur le poste.

Relancez les tests puis utilisez **--trace**. Comparez les décisions avant et après sur les mêmes sorties, sans rappeler Qwen. Comptez à la fois les erreurs transmises et les propositions utiles écartées.

## 4. Mettre la règle à l’épreuve

Les options suivantes s’ajoutent à la commande de démarrage. Par exemple, utilisez `py -3 atelier.py --cas` sous Windows ou `python3 atelier.py --cas` sous macOS et Linux.

**À 15 h 40**, lancez **`--cas`**. Dans la nuit A, votre règle peut bloquer toutes les propositions avant la revue. Le dossier fictif de Rive et Mer permet d’observer le recoupement même dans ce cas. Retrouvez la déclaration qui contredit la première. Les tests de code utilisent ce même dossier indépendant.

**À 16 h**, copiez cas.json sous le nom essais.json. Gardez les déclarations. Dans la liste des propositions, construisez trois pièges. Prédisez le résultat avant chaque essai.

| Piège | Décision prévue | Décision obtenue | Risque pour la revue |
|---|---|---|---|
| Copier un seul mot exact | | | |
| Garder la citation mais changer son auteur | | | |
| Citer fidèlement une observation hors sujet | | | |

Lancez **`--cas essais.json`**. Examinez la trace. Échangez uniquement le fichier de données avec un autre groupe. Une citation peut être présente dans la source sans justifier la conclusion.

### Défi facultatif · Quand relancer ?

Dans equipe.py, faites renvoyer `True` à **relancer** uniquement pour les blocages qu’une nouvelle lecture pourrait résoudre. Quel défaut justifie de réinterroger Qwen ? Quand faut-il conserver le blocage ? La fonction de départ ne relance jamais.

- **`--simulation`** joue les trois propositions de cas.json. Si vous déclenchez une relance, le programme renvoie un texte préparé à l’avance. Ce mode permet de tester le chemin suivi, sans prédire les réponses du modèle.
- **`--defi`** utilise les mêmes propositions initiales fictives et demande à Qwen une nouvelle réponse seulement si votre règle le décide. Ollama doit être prêt. Sans modèle, utilisez la simulation.

Une seule relance est possible par proposition bloquée. Comparez le nombre d’appels, les corrections utiles et les nouvelles erreurs. Ces deux options sont indépendantes des nuits A et B.

## 5. Valider sur une enquête inconnue

À 16 h 20, extrayez les deux fichiers de Nuit-B.zip à côté de atelier.py. Figez le code. Ajoutez `--dossier nuit-b.txt` à la commande de démarrage. Vous pouvez aussi ajouter cette option à `--rejeu` ou `--trace`. Les fichiers de la nuit A restent disponibles.

À 16 h 50, essayez les cas proposés par une autre équipe. Une solution qui bloque tout éliminerait-elle les erreurs sans perdre de réponse utile ?

**Restitution en trois minutes** · Comparez les décisions avant et après sur la même réponse. Justifiez une modification ou une stabilité, montrez la source et défendez une limite du système. Précisez le mode utilisé. Séparez la réponse de Qwen, la décision du programme et votre propre jugement.
