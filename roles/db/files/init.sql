-- Schéma et données fictives de « Seria » (parcours fibre NRO -> PM -> PBO -> client).
-- Exécuté une seule fois, à la première initialisation du volume PostgreSQL.

CREATE TABLE nro (
    id  SERIAL PRIMARY KEY,
    nom TEXT NOT NULL UNIQUE,
    ville TEXT NOT NULL
);

CREATE TABLE pm (
    id     SERIAL PRIMARY KEY,
    nom    TEXT NOT NULL UNIQUE,
    nro_id INTEGER NOT NULL REFERENCES nro(id),
    capacite_fibres INTEGER NOT NULL
);

CREATE TABLE pbo (
    id    SERIAL PRIMARY KEY,
    nom   TEXT NOT NULL UNIQUE,
    pm_id INTEGER NOT NULL REFERENCES pm(id),
    nb_prises INTEGER NOT NULL
);

CREATE TABLE parcours (
    id        SERIAL PRIMARY KEY,
    ref       TEXT NOT NULL UNIQUE,
    client    TEXT NOT NULL,
    adresse   TEXT NOT NULL,
    pbo_id    INTEGER NOT NULL REFERENCES pbo(id),
    longueur_m INTEGER NOT NULL,
    statut    TEXT NOT NULL DEFAULT 'a_raccorder'
);

INSERT INTO nro (nom, ville) VALUES
    ('NRO-ROA-01', 'Roanne'),
    ('NRO-STE-01', 'Saint-Etienne');

INSERT INTO pm (nom, nro_id, capacite_fibres) VALUES
    ('PM-ROA-0101', 1, 288),
    ('PM-ROA-0102', 1, 288),
    ('PM-STE-0101', 2, 576);

INSERT INTO pbo (nom, pm_id, nb_prises) VALUES
    ('PBO-ROA-0101-A', 1, 8),
    ('PBO-ROA-0101-B', 1, 8),
    ('PBO-ROA-0102-A', 2, 12),
    ('PBO-STE-0101-A', 3, 8);

INSERT INTO parcours (ref, client, adresse, pbo_id, longueur_m, statut) VALUES
    ('PAR-0001', 'Societe Exemple SARL', '12 rue de la Gare, 42300 Roanne', 1, 180, 'a_raccorder'),
    ('PAR-0002', 'Cabinet Martin', '5 avenue de Paris, 42300 Roanne', 2, 240, 'a_raccorder'),
    ('PAR-0003', 'Garage du Centre', '30 rue Victor Hugo, 42300 Roanne', 3, 95, 'etude'),
    ('PAR-0004', 'Boulangerie Dupont', '8 place du Marche, 42000 Saint-Etienne', 4, 310, 'a_raccorder');
