"""Service de génération du dossier de raccordement (synoptique + feuille de route).

Reçoit un parcours au format JSON, renvoie une archive ZIP contenant :
  - synoptique.xlsx      : chaîne NRO -> PM -> PBO -> client
  - feuille_de_route.xlsx : étapes de raccordement à réaliser
"""
import io
import zipfile

from flask import Flask, jsonify, request, send_file
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill

app = Flask(__name__)

REQUIRED = ("ref", "client", "adresse", "nro", "pm", "pbo", "longueur_m")
HEADER_FILL = PatternFill("solid", fgColor="1F4E78")
HEADER_FONT = Font(bold=True, color="FFFFFF")


def style_header(ws, row):
    for cell in ws[row]:
        cell.fill = HEADER_FILL
        cell.font = HEADER_FONT
        cell.alignment = Alignment(horizontal="center")


def build_synoptique(p):
    wb = Workbook()
    ws = wb.active
    ws.title = "Synoptique"
    ws.append(["Parcours", p["ref"]])
    ws.append(["Client", p["client"]])
    ws.append(["Adresse", p["adresse"]])
    ws.append([])
    ws.append(["Maillon", "Equipement", "Detail"])
    style_header(ws, 5)
    ws.append(["1", p["nro"], "Noeud de raccordement optique"])
    ws.append(["2", p["pm"], "Point de mutualisation"])
    ws.append(["3", p["pbo"], "Point de branchement optique"])
    ws.append(["4", p["client"], f"Plateau client, {p['longueur_m']} m de cable"])
    for col, width in zip("ABC", (12, 24, 48)):
        ws.column_dimensions[col].width = width
    return wb


def build_feuille_de_route(p):
    wb = Workbook()
    ws = wb.active
    ws.title = "Feuille de route"
    ws.append(["Etape", "Action", "Lieu", "Statut"])
    style_header(ws, 1)
    steps = [
        ("Etude", "Valider le parcours et la longueur de cable", p["adresse"]),
        ("PM", f"Brassage de la fibre sur {p['pm']}", p["pm"]),
        ("PBO", f"Raccordement de la prise sur {p['pbo']}", p["pbo"]),
        ("Tirage", f"Tirer {p['longueur_m']} m de cable jusqu'au client", p["adresse"]),
        ("Recette", "Mesure de reflectometrie et mise en service", p["client"]),
    ]
    for i, (etape, action, lieu) in enumerate(steps, start=1):
        ws.append([f"{i}. {etape}", action, lieu, "A faire"])
    for col, width in zip("ABCD", (14, 56, 44, 12)):
        ws.column_dimensions[col].width = width
    return wb


def workbook_bytes(wb):
    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()


@app.get("/health")
def health():
    return jsonify(status="ok")


@app.post("/generate")
def generate():
    data = request.get_json(silent=True) or {}
    missing = [k for k in REQUIRED if k not in data]
    if missing:
        return jsonify(error="champs manquants", champs=missing), 400
    archive = io.BytesIO()
    with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("synoptique.xlsx", workbook_bytes(build_synoptique(data)))
        z.writestr("feuille_de_route.xlsx", workbook_bytes(build_feuille_de_route(data)))
    archive.seek(0)
    return send_file(archive, mimetype="application/zip", as_attachment=True,
                     download_name=f"dossier_{data['ref']}.zip")
