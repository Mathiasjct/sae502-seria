"""Seria fictif : référentiel réseau, calcul du chemin fibre et dossiers de raccordement.

- le référentiel (câbles, tronçons, soudures, adresses) est chargé en base par le rôle Ansible « seed » ;
- une demande = un câble + un client : le chemin est calculé UNE fois, puis le dossier est enregistré
  avec son résultat, la date et l'empreinte du référentiel utilisé (il n'est jamais recalculé) ;
- le classeur Excel (synoptique + dossier travaux) est produit par le service générateur.
"""
import datetime
import os
from contextlib import contextmanager
from zoneinfo import ZoneInfo

import psycopg2
import psycopg2.extras
import requests
from flask import Flask, Response, abort, jsonify, redirect, render_template, request

from chemin import ReferentielIncoherent, calculer, troncons_ordonnes

app = Flask(__name__)
XLSX = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
PARIS = ZoneInfo("Europe/Paris")


def heure_locale(instant, format_="%d/%m/%Y %H:%M"):
    """Affiche un horodatage de la base (UTC) à l'heure de Paris."""
    if instant.tzinfo is None:
        instant = instant.replace(tzinfo=datetime.timezone.utc)
    return instant.astimezone(PARIS).strftime(format_)


app.jinja_env.filters["heure"] = heure_locale


@contextmanager
def db():
    conn = psycopg2.connect(
        host=os.environ["DB_HOST"], dbname=os.environ["DB_NAME"],
        user=os.environ["DB_USER"], password=os.environ["DB_PASSWORD"], connect_timeout=3)
    try:
        with conn, conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
            yield cur
    finally:
        conn.close()


def charger_referentiel(cur):
    """Reconstruit, depuis la base, le dictionnaire attendu par le calcul du chemin."""
    cur.execute("SELECT empreinte, capacite FROM ref_meta WHERE id = 1")
    meta = cur.fetchone()
    if not meta:
        raise ReferentielIncoherent("référentiel non chargé (rôle seed non exécuté)")
    cur.execute("SELECT code, type, adresse FROM ref_noeud ORDER BY code")
    noeuds = cur.fetchall()
    cur.execute("SELECT code FROM ref_cable ORDER BY code")
    codes = [r["code"] for r in cur.fetchall()]
    cur.execute("SELECT code, cable, ordre, origine, extremite, longueur_m, occupees "
                "FROM ref_troncon ORDER BY cable, ordre")
    par_cable = {c: [] for c in codes}
    for t in cur.fetchall():
        par_cable[t["cable"]].append({k: t[k] for k in
                                      ("code", "ordre", "origine", "extremite", "longueur_m", "occupees")})
    cur.execute("SELECT noeud, de_troncon, de_fibre, vers_troncon, vers_fibre FROM ref_soudure")
    return {
        "referentiel_capacite_troncon": meta["capacite"],
        "referentiel_noeuds": noeuds,
        "referentiel_cables": [{"code": c, "troncons": par_cable[c]} for c in codes],
        "referentiel_soudures": cur.fetchall(),
        "_empreinte": meta["empreinte"],
    }


def resume_cable(ref, code):
    troncons = troncons_ordonnes(ref, code)
    noeuds = {n["code"]: n for n in ref["referentiel_noeuds"]}
    return {
        "code": code,
        "nro": troncons[0]["origine"],
        "pto": troncons[-1]["extremite"],
        "adresse_client": noeuds[troncons[-1]["extremite"]]["adresse"],
        "longueur_m": sum(t["longueur_m"] for t in troncons),
        "nb_troncons": len(troncons),
        "fibres_libres_depart": ref["referentiel_capacite_troncon"] - len(troncons[0]["occupees"]),
    }


def enrichir(ref, res):
    """Ajoute au résultat de calcul ce qu'il faut pour le dossier : tronçons, fibres, adresses."""
    troncons = troncons_ordonnes(ref, res["cable"])
    noeuds = {n["code"]: n for n in ref["referentiel_noeuds"]}
    fibres = [None] * len(troncons)
    if res["statut"] == "ok":
        fibres = [res["fibre_depart"]] + [e["vers"] for e in res["etapes"]]
    res["segments"] = [
        {"ordre": t["ordre"], "code": t["code"], "origine": t["origine"], "extremite": t["extremite"],
         "longueur_m": t["longueur_m"], "fibre": f}
        for t, f in zip(troncons, fibres)]
    codes = [troncons[0]["origine"]] + [t["extremite"] for t in troncons]
    res["noeuds"] = [{"code": c, "type": noeuds[c]["type"], "adresse": noeuds[c]["adresse"]} for c in codes]
    return res


def calculer_cable(cur, code):
    ref = charger_referentiel(cur)
    if code not in [c["code"] for c in ref["referentiel_cables"]]:
        abort(404, description="câble inconnu")
    res = enrichir(ref, calculer(ref, code))
    return ref, res


@app.errorhandler(ReferentielIncoherent)
def referentiel_incoherent(err):
    return jsonify(error=str(err)), 422


@app.errorhandler(404)
def non_trouve(err):
    if request.path.startswith("/api/"):
        return jsonify(error=getattr(err, "description", "introuvable")), 404
    return render_template("dossier.html", dossier=None), 404


@app.get("/health")
def health():
    """Santé de l'application : vérifie aussi la connexion à la base."""
    try:
        with db() as cur:
            cur.execute("SELECT 1")
    except psycopg2.Error:
        return jsonify(status="degraded", db="indisponible"), 503
    return jsonify(status="ok", db="ok")


def liste_dossiers(cur):
    cur.execute("SELECT ref, cable, client, statut, type_ingenierie, cree_le, "
                "resultat->>'fibre_depart' AS fibre FROM dossier ORDER BY id DESC")
    return cur.fetchall()


@app.get("/")
def index():
    with db() as cur:
        ref = charger_referentiel(cur)
        cables = [resume_cable(ref, c["code"]) for c in ref["referentiel_cables"]]
        dossiers = liste_dossiers(cur)
    return render_template("index.html", cables=cables, dossiers=dossiers, empreinte=ref["_empreinte"][:12])


@app.get("/api/cables")
def api_cables():
    with db() as cur:
        ref = charger_referentiel(cur)
        return jsonify([resume_cable(ref, c["code"]) for c in ref["referentiel_cables"]])


@app.get("/api/cables/<code>/chemin")
def api_chemin(code):
    """Calcul à blanc : n'enregistre rien."""
    with db() as cur:
        return jsonify(calculer_cable(cur, code)[1])


@app.post("/api/demandes")
def creer_demande():
    """Crée une demande et enregistre son dossier avec le résultat du calcul (figé)."""
    donnees = request.get_json(silent=True) or request.form
    code = (donnees.get("cable") or "").strip()
    client = (donnees.get("client") or "").strip()
    if not code or not client or len(client) > 100:
        return jsonify(error="champs « cable » et « client » (100 caractères max) obligatoires"), 400
    with db() as cur:
        ref, res = calculer_cable(cur, code)
        cur.execute("INSERT INTO demande (cable, client) VALUES (%s, %s) RETURNING id", (code, client))
        demande_id = cur.fetchone()["id"]
        cur.execute(
            "INSERT INTO dossier (demande_id, cable, client, statut, type_ingenierie, empreinte, resultat) "
            "VALUES (%s, %s, %s, %s, %s, %s, %s) RETURNING ref",
            (demande_id, code, client, res["statut"], res["type_ingenierie"], ref["_empreinte"],
             psycopg2.extras.Json(res)))
        numero = cur.fetchone()["ref"]
    if request.is_json:
        return jsonify(ref=numero, statut=res["statut"], type_ingenierie=res["type_ingenierie"]), 201
    return redirect(f"/dossiers/{numero}", code=303)


def lire_dossier(cur, numero):
    cur.execute("SELECT ref, cable, client, statut, type_ingenierie, empreinte, resultat, cree_le "
                "FROM dossier WHERE ref = %s", (numero,))
    ligne = cur.fetchone()
    if not ligne:
        abort(404, description="dossier inconnu")
    return ligne


@app.get("/api/dossiers")
def api_dossiers():
    with db() as cur:
        return jsonify(liste_dossiers(cur))


@app.get("/api/dossiers/<numero>")
def api_dossier(numero):
    with db() as cur:
        return jsonify(lire_dossier(cur, numero))


def schema_svg(dossier):
    """Positions du synoptique (SVG) à partir du résultat enregistré."""
    res = dossier["resultat"]
    pas, x0, y = 230, 90, 90
    etapes = {e["boitier"]: e for e in res.get("etapes", [])}
    noeuds = [{"x": x0 + i * pas, "y": y, **n, "etape": etapes.get(n["code"])}
              for i, n in enumerate(res["noeuds"])]
    liens = [{"x1": noeuds[i]["x"] + 70, "x2": noeuds[i + 1]["x"] - 70, "y": y, **s}
             for i, s in enumerate(res["segments"])]
    return {"noeuds": noeuds, "liens": liens, "largeur": x0 * 2 + pas * (len(noeuds) - 1)}


@app.get("/dossiers/<numero>")
def page_dossier(numero):
    with db() as cur:
        dossier = lire_dossier(cur, numero)
    return render_template("dossier.html", dossier=dossier, svg=schema_svg(dossier))


@app.get("/api/dossiers/<numero>/xlsx")
def telecharger(numero):
    """Classeur Excel du dossier, généré depuis le résultat enregistré (jamais recalculé)."""
    with db() as cur:
        dossier = lire_dossier(cur, numero)
    charge = {**dossier, "cree_le": heure_locale(dossier["cree_le"])}
    try:
        resp = requests.post(os.environ["GENERATOR_URL"] + "/generate", json=charge, timeout=10)
    except requests.RequestException:
        return jsonify(error="générateur indisponible"), 502
    if resp.status_code != 200:
        return jsonify(error="échec de la génération"), 502
    return Response(resp.content, mimetype=XLSX,
                    headers={"Content-Disposition": f"attachment; filename=dossier_{numero}.xlsx"})
