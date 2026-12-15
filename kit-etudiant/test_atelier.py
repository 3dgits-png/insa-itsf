"""Cas fictifs rapides. Aucun appel à Qwen."""
import unittest
from atelier import apres_reponse
from exercices import charger

DOSSIER, EXEMPLES = charger()


class Controles(unittest.TestCase):
    def analyser(self, auteur="Rive", reference="d1", extrait="J’ai remplacé Nord par Est."):
        return apres_reponse(DOSSIER, dict(auteur=auteur, reference=reference, extrait=extrait))

    def test_citation_exacte(self):
        self.assertEqual(self.analyser()["decision"], "revue")

    def test_reference_inventee(self):
        self.assertEqual(self.analyser(reference="d99")["decision"], "bloquer")

    def test_auteur_errone(self):
        self.assertEqual(self.analyser(auteur="Mer")["decision"], "bloquer")

    def test_texte_invente(self):
        self.assertEqual(self.analyser(extrait="J’ai modifié le registre.")["decision"], "bloquer")

    def test_abstention(self):
        self.assertEqual(self.analyser("", "", "")["decision"], "abstention")

    def test_autre_declaration(self):
        self.assertEqual(self.analyser()["recoupement"], ["d3"])
