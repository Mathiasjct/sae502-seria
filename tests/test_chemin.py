"""Tests des règles de calcul du chemin sur le référentiel fictif (inventory/group_vars/all/referentiel.yml)."""
import copy
import sys
from pathlib import Path

import pytest
import yaml

RACINE = Path(__file__).parents[1]
sys.path.insert(0, str(RACINE / "roles/app/files"))

from chemin import ReferentielIncoherent, calculer  # noqa: E402

REF = yaml.safe_load((RACINE / "inventory/group_vars/all/referentiel.yml").read_text(encoding="utf-8"))


def regles(res):
    return [(e["boitier"], e["regle"], e["de"], e["vers"]) for e in res["etapes"]]


def test_p1_fibre_deja_soudee():
    res = calculer(REF, "CAB-01")
    assert res["statut"] == "ok" and res["fibre_depart"] == 1
    assert regles(res) == [("BPE-11", "P1", 1, 1), ("BPE-12", "P1", 1, 1)]
    assert res["soudures_a_creer"] == []
    assert res["type_ingenierie"] == "Réutilisation de fibre existante"
    assert (res["depart"], res["arrivee"], res["longueur_m"]) == ("NRO-01", "PTO-A", 1400)


def test_p2_soudures_droites():
    res = calculer(REF, "CAB-02")
    assert regles(res) == [("BPE-21", "P2", 1, 1), ("BPE-22", "P2", 1, 1)]
    assert len(res["soudures_a_creer"]) == 2


def test_p3_soudure_croisee():
    res = calculer(REF, "CAB-03")
    assert regles(res) == [("BPE-31", "P3", 1, 3), ("BPE-32", "P2", 3, 3)]


def test_aucune_fibre_disponible():
    res = calculer(REF, "CAB-04")
    assert res["statut"] == "echec"
    assert "CAB-04-T3" in res["motif"] and "BPE-42" in res["motif"]
    assert res["type_ingenierie"] == "Étude complémentaire (saturation)"


def test_choix_entre_plusieurs_fibres():
    res = calculer(REF, "CAB-05")
    assert res["fibre_depart"] == 2 and res["soudures_a_creer"] == []
    par_fibre = {c["fibre"]: c for c in res["candidats"]}
    assert par_fibre[1]["valide"] and par_fibre[1]["soudures_a_creer"] == 2
    assert not par_fibre[3]["valide"] and "BPE-51" in par_fibre[3]["rejet"]


def test_resultat_deterministe():
    assert calculer(REF, "CAB-05") == calculer(REF, "CAB-05")


def test_referentiel_incoherent_refuse():
    ref = copy.deepcopy(REF)
    ref["referentiel_cables"][0]["troncons"][1]["origine"] = "BPE-99"
    with pytest.raises(ReferentielIncoherent):
        calculer(ref, "CAB-01")
