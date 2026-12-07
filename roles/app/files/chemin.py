"""Calcul du chemin fibre d'un câble, du NRO au site client.

Règles appliquées à chaque boîtier, entre le tronçon courant et le suivant :
  P1 : la fibre courante est déjà soudée vers une fibre libre du tronçon suivant ;
  P2 : sinon, la fibre de même numéro est libre et non soudée -> soudure Fx -> Fx ;
  P3 : sinon, la plus petite fibre libre et non soudée -> soudure croisée Fx -> Fy.
Une fibre de départ est rejetée si sa soudure existante mène ailleurs ou vers une
fibre occupée, ou si aucune fibre n'est disponible à un boîtier.
Entre plusieurs fibres de départ valides : le moins de soudures à créer, puis le
plus petit numéro de fibre.
"""


class ReferentielIncoherent(ValueError):
    pass


def _troncons_ordonnes(ref, code_cable):
    cables = {c["code"]: c for c in ref["referentiel_cables"]}
    if code_cable not in cables:
        raise ReferentielIncoherent(f"câble inconnu : {code_cable}")
    troncons = sorted(cables[code_cable]["troncons"], key=lambda t: t["ordre"])
    if [t["ordre"] for t in troncons] != list(range(1, len(troncons) + 1)):
        raise ReferentielIncoherent(f"{code_cable} : ordres de tronçons non consécutifs")
    for courant, suivant in zip(troncons, troncons[1:]):
        if courant["extremite"] != suivant["origine"]:
            raise ReferentielIncoherent(
                f"{code_cable} : {courant['code']} ne se raccorde pas à {suivant['code']}")
    noeuds = {n["code"]: n for n in ref["referentiel_noeuds"]}
    if noeuds[troncons[0]["origine"]]["type"] != "NRO":
        raise ReferentielIncoherent(f"{code_cable} : le départ n'est pas un NRO")
    if noeuds[troncons[-1]["extremite"]]["type"] != "PTO":
        raise ReferentielIncoherent(f"{code_cable} : l'arrivée n'est pas un PTO")
    return troncons


def calculer(ref, code_cable):
    troncons = _troncons_ordonnes(ref, code_cable)
    capacite = ref["referentiel_capacite_troncon"]

    def libre(troncon, fibre):
        return 1 <= fibre <= capacite and fibre not in troncon["occupees"]

    sortantes = {(s["noeud"], s["de_troncon"], s["de_fibre"]): s
                 for s in ref["referentiel_soudures"]}
    entrantes = {(s["noeud"], s["vers_troncon"], s["vers_fibre"])
                 for s in ref["referentiel_soudures"]}

    candidats = []
    premier = troncons[0]
    for depart in [f for f in range(1, capacite + 1) if libre(premier, f)]:
        courante, etapes, rejet = depart, [], None
        for tr, suivant in zip(troncons, troncons[1:]):
            boitier = tr["extremite"]
            soudure = sortantes.get((boitier, tr["code"], courante))
            if soudure:
                if soudure["vers_troncon"] == suivant["code"] and libre(suivant, soudure["vers_fibre"]):
                    etapes.append({"boitier": boitier, "regle": "P1", "de": courante,
                                   "vers": soudure["vers_fibre"], "a_creer": False})
                    courante = soudure["vers_fibre"]
                    continue
                rejet = f"soudure existante au {boitier} vers une fibre non utilisable"
                break
            dispo = [g for g in range(1, capacite + 1)
                     if libre(suivant, g) and (boitier, suivant["code"], g) not in entrantes]
            if not dispo:
                rejet = f"aucune fibre libre et non soudée sur {suivant['code']} au {boitier}"
                break
            regle, vers = ("P2", courante) if courante in dispo else ("P3", dispo[0])
            etapes.append({"boitier": boitier, "regle": regle, "de": courante,
                           "vers": vers, "a_creer": True})
            courante = vers
        nb = sum(e["a_creer"] for e in etapes)
        candidats.append({"fibre": depart, "valide": rejet is None,
                          "soudures_a_creer": None if rejet else nb,
                          "rejet": rejet, "etapes": etapes})

    resultat = {
        "cable": code_cable,
        "depart": premier["origine"],
        "arrivee": troncons[-1]["extremite"],
        "longueur_m": sum(t["longueur_m"] for t in troncons),
        "candidats": candidats,
    }
    valides = sorted((c for c in candidats if c["valide"]),
                     key=lambda c: (c["soudures_a_creer"], c["fibre"]))
    if not valides:
        motif = candidats[0]["rejet"] if candidats else f"aucune fibre libre sur {premier['code']}"
        resultat.update(statut="echec", motif=motif,
                        type_ingenierie="Étude complémentaire (saturation)")
        return resultat
    choix = valides[0]
    resultat.update(
        statut="ok",
        fibre_depart=choix["fibre"],
        etapes=choix["etapes"],
        soudures_a_creer=[e for e in choix["etapes"] if e["a_creer"]],
        type_ingenierie=("Réutilisation de fibre existante" if choix["soudures_a_creer"] == 0
                         else "Raccordement avec soudures à créer"),
    )
    return resultat


# Alias public : l'application a besoin de la liste ordonnée des tronçons pour le synoptique.
troncons_ordonnes = _troncons_ordonnes
