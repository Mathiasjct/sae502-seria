"""Service de génération du dossier de raccordement.

Reçoit un dossier (JSON : câble, client, résultat du calcul du chemin) et renvoie un classeur Excel
de deux onglets :
  - « Synoptique »      : la chaîne NRO -> boîtiers -> site client, tronçon par tronçon, avec la fibre
                          utilisée et l'adresse de chaque extrémité ;
  - « Dossier travaux » : le type d'ingénierie et les soudures à réaliser (ou le motif d'échec).
"""
import io

from flask import Flask, jsonify, request, send_file
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill

app = Flask(__name__)

REQUIRED = ("ref", "cable", "client", "statut", "type_ingenierie", "resultat")
HEADER_FILL = PatternFill("solid", fgColor="1F4E78")
HEADER_FONT = Font(bold=True, color="FFFFFF")
XLSX = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"


def entete(ws, ligne):
    for cell in ws[ligne]:
        if cell.value is not None:
            cell.fill = HEADER_FILL
            cell.font = HEADER_FONT
            cell.alignment = Alignment(horizontal="center", wrap_text=True)


def largeurs(ws, valeurs):
    for col, largeur in zip("ABCDEFG", valeurs):
        ws.column_dimensions[col].width = largeur


def onglet_synoptique(wb, d):
    ws = wb.active
    ws.title = "Synoptique"
    res = d["resultat"]
    for libelle, valeur in (
            ("Dossier", d["ref"]), ("Câble", d["cable"]), ("Client", d["client"]),
            ("Date de la demande", d.get("cree_le", "")),
            ("Référentiel (empreinte)", str(d.get("empreinte", ""))[:12]),
            ("Résultat", "Chemin trouvé" if d["statut"] == "ok" else "Échec : aucune fibre exploitable")):
        ws.append([libelle, valeur])
        ws.cell(ws.max_row, 1).font = Font(bold=True)
    ws.append([])
    ws.append(["Ordre", "Tronçon", "Origine", "Extrémité", "Longueur (m)", "Fibre", "Adresse de l'extrémité"])
    entete(ws, ws.max_row)
    adresses = {n["code"]: n["adresse"] for n in res["noeuds"]}
    for s in res["segments"]:
        ws.append([s["ordre"], s["code"], s["origine"], s["extremite"], s["longueur_m"],
                   f"F{s['fibre']}" if s["fibre"] else "-", adresses[s["extremite"]]])
    ws.append([])
    ws.append(["", "", "", "Total", sum(s["longueur_m"] for s in res["segments"])])
    ws.cell(ws.max_row, 4).font = Font(bold=True)
    ws.cell(ws.max_row, 5).font = Font(bold=True)
    largeurs(ws, (24, 14, 12, 12, 14, 8, 60))


def onglet_travaux(wb, d):
    ws = wb.create_sheet("Dossier travaux")
    res = d["resultat"]
    ws.append(["Type d'ingénierie", d["type_ingenierie"]])
    ws.append(["Statut", "Chemin validé" if d["statut"] == "ok" else "En échec"])
    for ligne in (1, 2):
        ws.cell(ligne, 1).font = Font(bold=True)
    if d["statut"] != "ok":
        ws.append(["Motif", res.get("motif", "")])
        ws.cell(3, 1).font = Font(bold=True)
        ws.append([])
        ws.append(["Action demandée", "Étude complémentaire avant tout raccordement"])
        ws.cell(5, 1).font = Font(bold=True)
        largeurs(ws, (24, 90))
        return
    ws.append(["Fibre de départ", f"F{res['fibre_depart']}"])
    ws.cell(3, 1).font = Font(bold=True)
    ws.append([])
    ws.append(["Boîtier", "Adresse", "Règle", "Fibre entrante", "Fibre sortante", "Action"])
    entete(ws, ws.max_row)
    adresses = {n["code"]: n["adresse"] for n in res["noeuds"]}
    for e in res["etapes"]:
        ws.append([e["boitier"], adresses[e["boitier"]], e["regle"], f"F{e['de']}", f"F{e['vers']}",
                   "Soudure à créer" if e["a_creer"] else "Soudure existante"])
    ws.append([])
    nb = sum(1 for e in res["etapes"] if e["a_creer"])
    ws.append(["Soudures à créer", nb])
    ws.cell(ws.max_row, 1).font = Font(bold=True)
    largeurs(ws, (24, 60, 8, 16, 16, 20))


def classeur(d):
    wb = Workbook()
    onglet_synoptique(wb, d)
    onglet_travaux(wb, d)
    tampon = io.BytesIO()
    wb.save(tampon)
    tampon.seek(0)
    return tampon


@app.get("/health")
def health():
    return jsonify(status="ok")


@app.post("/generate")
def generate():
    data = request.get_json(silent=True) or {}
    manquants = [k for k in REQUIRED if k not in data]
    if manquants:
        return jsonify(error="champs manquants", champs=manquants), 400
    return send_file(classeur(data), mimetype=XLSX, as_attachment=True,
                     download_name=f"dossier_{data['ref']}.xlsx")
