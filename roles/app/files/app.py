"""Seria fictif : consultation des parcours fibre et génération du dossier de raccordement."""
import os

import psycopg2
import psycopg2.extras
import requests
from flask import Flask, Response, jsonify, render_template

app = Flask(__name__)

QUERY = """
    SELECT p.ref, p.client, p.adresse, p.longueur_m, p.statut,
           n.nom AS nro, m.nom AS pm, b.nom AS pbo
    FROM parcours p
    JOIN pbo b ON b.id = p.pbo_id
    JOIN pm  m ON m.id = b.pm_id
    JOIN nro n ON n.id = m.nro_id
"""


def get_conn():
    return psycopg2.connect(
        host=os.environ["DB_HOST"],
        dbname=os.environ["DB_NAME"],
        user=os.environ["DB_USER"],
        password=os.environ["DB_PASSWORD"],
        connect_timeout=3,
    )


def fetch(sql, params=()):
    with get_conn() as conn, conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
        cur.execute(sql, params)
        return cur.fetchall()


@app.get("/health")
def health():
    """Santé de l'application : vérifie aussi la connexion à la base."""
    try:
        fetch("SELECT 1")
    except psycopg2.Error:
        return jsonify(status="degraded", db="indisponible"), 503
    return jsonify(status="ok", db="ok")


@app.get("/")
def index():
    return render_template("index.html", parcours=fetch(QUERY + " ORDER BY p.ref"))


@app.get("/api/parcours")
def list_parcours():
    return jsonify(fetch(QUERY + " ORDER BY p.ref"))


@app.get("/api/parcours/<ref>")
def get_parcours(ref):
    rows = fetch(QUERY + " WHERE p.ref = %s", (ref,))
    if not rows:
        return jsonify(error="parcours inconnu"), 404
    return jsonify(rows[0])


@app.get("/api/parcours/<ref>/dossier")
def dossier(ref):
    """Demande au générateur de produire le dossier du parcours et le renvoie (ZIP)."""
    rows = fetch(QUERY + " WHERE p.ref = %s", (ref,))
    if not rows:
        return jsonify(error="parcours inconnu"), 404
    try:
        resp = requests.post(os.environ["GENERATOR_URL"] + "/generate", json=rows[0], timeout=10)
    except requests.RequestException:
        return jsonify(error="générateur indisponible"), 502
    if resp.status_code != 200:
        return jsonify(error="échec de la génération"), 502
    return Response(
        resp.content,
        mimetype="application/zip",
        headers={"Content-Disposition": f"attachment; filename=dossier_{ref}.zip"},
    )
