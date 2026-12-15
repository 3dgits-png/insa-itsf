"""Le seul fichier à modifier. Les deux règles de départ sont imparfaites."""

def decider(avis, controle):
    # Le contrôle expose quatre booléens. Quels risques accepte votre équipe ?
    # abstention, reference_connue, auteur_conforme, extrait_fidele
    # Décisions possibles : "bloquer", "abstention", "revue".
    if controle["reference_connue"]:
        return "revue"
    return "bloquer"


def recouper(dossier, avis):
    # Compétence à améliorer : ne conserver que les AUTRES déclarations
    # du même auteur. dossier associe chaque référence à (nom, texte).
    return list(dossier)


def relancer(avis, controle):
    # Défi facultatif. Dans quel cas une seule relecture aiderait-elle ?
    return False
