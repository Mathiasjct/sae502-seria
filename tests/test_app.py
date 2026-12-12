"""Tests de l'application et du générateur, sans base ni conteneur (base simulée).

Lancement : python tests/test_app.py   (ou pytest tests)
"""
import datetime
import io
import os
import sys
from contextlib import contextmanager
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

import yaml
from openpyxl import load_workbook

RACINE = Path(__file__).parents[1]
sys.path.insert(0, str(RACINE / "roles/app/files"))
sys.path.insert(0, str(RACINE / "roles/generator/files"))
os.environ.update(DB_HOST="x", DB_NAME="x", DB_USER="x", DB_PASSWORD="x", GENERATOR_URL="http://gen:8001")

import app as seria  # noqa: E402
import generator  # noqa: E402

REF = yaml.safe_load((RACINE / "inventory/group_vars/all/referentiel.yml").read_text(encoding="utf-8"))
EMPREINTE = "0123456789abcdef" * 4


class FauxCurseur:
    """Répond aux requêtes de l'application à partir du référentiel YAML."""

    def __init__(self, stock):
        self.stock, self.resultat = stock, None

    def execute(self, sql, params=()):
        s = " ".join(sql.split())
        if "FROM ref_meta" in s:
            self.resultat = [{"empreinte": EMPREINTE, "capacite": REF["referentiel_capacite_troncon"]}]
        elif "FROM ref_noeud" in s:
            self.resultat = REF["referentiel_noeuds"]
        elif "FROM ref_cable" in s:
            self.resultat = [{"code": c["code"]} for c in REF["referentiel_cables"]]
        elif "FROM ref_troncon" in s:
            self.resultat = [{**t, "cable": c["code"]} for c in REF["referentiel_cables"] for t in c["troncons"]]
        elif "FROM ref_soudure" in s:
            self.resultat = REF["referentiel_soudures"]
        elif "INSERT INTO demande" in s:
            self.resultat = [{"id": 1}]
        elif "INSERT INTO dossier" in s:
            numero = f"DOS-{len(self.stock) + 1:04d}"
            self.stock[numero] = {"ref": numero, "cable": params[1], "client": params[2], "statut": params[3],
                                  "type_ingenierie": params[4], "empreinte": params[5],
                                  "resultat": params[6].adapted, "cree_le": datetime.datetime(2026, 12, 7, 15, 0)}
            self.resultat = [{"ref": numero}]
        elif "FROM dossier WHERE ref" in s:
            self.resultat = [self.stock[params[0]]] if params[0] in self.stock else []
        elif "FROM dossier" in s:
            self.resultat = [{**d, "fibre": str(d["resultat"].get("fibre_depart") or "") or None}
                             for d in self.stock.values()]
        else:
            self.resultat = [{"?column?": 1}]

    def fetchone(self):
        return self.resultat[0] if self.resultat else None

    def fetchall(self):
        return self.resultat


def client_de_test():
    stock = {}

    @contextmanager
    def faux_db():
        yield FauxCurseur(stock)

    def faux_post(url, json=None, timeout=None):
        return SimpleNamespace(status_code=200, content=generator.classeur(json).read())

    patchs = [mock.patch.object(seria, "db", faux_db), mock.patch.object(seria.requests, "post", faux_post)]
    for p in patchs:
        p.start()
    return seria.app.test_client(), stock, patchs


def test_parcours_complet():
    c, stock, patchs = client_de_test()
    try:
        page = c.get("/")
        assert page.status_code == 200 and "CAB-05" in page.get_data(as_text=True)
        assert len(c.get("/api/cables").get_json()) == 5

        # calcul à blanc : n'enregistre rien
        blanc = c.get("/api/cables/CAB-03/chemin").get_json()
        assert blanc["statut"] == "ok" and stock == {}

        # une demande par cas : dossier enregistré, résultat figé
        r = c.post("/api/demandes", json={"cable": "CAB-03", "client": "Entreprise Charlie"})
        assert r.status_code == 201 and r.get_json()["ref"] == "DOS-0001"
        assert c.post("/api/demandes", json={"cable": "CAB-04", "client": "Entreprise Delta"}).get_json()["statut"] == "echec"
        assert stock["DOS-0001"]["resultat"]["etapes"][0]["regle"] == "P3"
        assert c.post("/api/demandes", data={"cable": "CAB-01", "client": "X"}).status_code == 303

        # validations
        assert c.post("/api/demandes", json={"cable": "CAB-99", "client": "X"}).status_code == 404
        assert c.post("/api/demandes", json={"cable": "CAB-01", "client": " "}).status_code == 400

        # pages et classeur
        assert "P3 : F1" in c.get("/dossiers/DOS-0001").get_data(as_text=True)
        assert "aucune fibre libre" in c.get("/dossiers/DOS-0002").get_data(as_text=True)
        assert c.get("/dossiers/DOS-0099").status_code == 404

        xlsx = c.get("/api/dossiers/DOS-0001/xlsx")
        assert xlsx.status_code == 200 and xlsx.mimetype == seria.XLSX
        wb = load_workbook(io.BytesIO(xlsx.data))
        assert wb.sheetnames == ["Synoptique", "Dossier travaux"]
        lignes = [[v for v in r if v is not None] for r in wb["Dossier travaux"].iter_rows(values_only=True)]
        assert any("Soudure à créer" in l for l in lignes)
        # horodatage de la base (UTC, 15:00) affiché à l'heure de Paris (16:00 en hiver)
        synoptique = [[v for v in r if v is not None] for r in wb["Synoptique"].iter_rows(values_only=True)]
        assert ["Date de la demande", "07/12/2026 16:00"] in synoptique
        assert "07/12/2026 à 16:00" in c.get("/dossiers/DOS-0001").get_data(as_text=True)
        echec = load_workbook(io.BytesIO(c.get("/api/dossiers/DOS-0002/xlsx").data))
        assert any("BPE-42" in str(v) for r in echec["Dossier travaux"].iter_rows(values_only=True) for v in r)
    finally:
        for p in patchs:
            p.stop()


if __name__ == "__main__":
    test_parcours_complet()
    print("OK : test_parcours_complet")
