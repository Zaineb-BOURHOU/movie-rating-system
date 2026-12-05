-- ===== GENRES =====
INSERT INTO GENRE (libelle_genre) VALUES ('Science-fiction');
INSERT INTO GENRE (libelle_genre) VALUES ('Drame');
INSERT INTO GENRE (libelle_genre) VALUES ('Action');
INSERT INTO GENRE (libelle_genre) VALUES ('Romance');
INSERT INTO GENRE (libelle_genre) VALUES ('Thriller');
INSERT INTO GENRE (libelle_genre) VALUES (UNISTR('Com\00E9die'));
INSERT INTO GENRE (libelle_genre) VALUES ('Animation');

-- ===== FILMS =====
INSERT INTO FILM (titre, annee_sortie) VALUES ('Inception', 2010);
INSERT INTO FILM (titre, annee_sortie) VALUES ('Titanic', 1997);
INSERT INTO FILM (titre, annee_sortie) VALUES ('Interstellar', 2014);
INSERT INTO FILM (titre, annee_sortie) VALUES ('The Dark Knight', 2008);
INSERT INTO FILM (titre, annee_sortie) VALUES ('Forrest Gump', 1994);
INSERT INTO FILM (titre, annee_sortie) VALUES ('Parasite', 2019);
INSERT INTO FILM (titre, annee_sortie) VALUES ('The Matrix', 1999);
INSERT INTO FILM (titre, annee_sortie) VALUES ('Toy Story', 1995);

-- ===== FILM_GENRE =====
INSERT INTO FILM_GENRE (id_film, id_genre)
SELECT f.id_film, g.id_genre FROM FILM f, GENRE g
WHERE (f.titre, g.libelle_genre) IN (
    ('Inception', 'Science-fiction'),
    ('Inception', 'Thriller'),
    ('Titanic', 'Drame'),
    ('Titanic', 'Romance'),
    ('Interstellar', 'Science-fiction'),
    ('Interstellar', 'Drame'),
    ('The Dark Knight', 'Action'),
    ('The Dark Knight', 'Thriller'),
    ('Forrest Gump', 'Drame'),
    ('Forrest Gump', UNISTR('Com\00E9die')),
    ('Parasite', 'Thriller'),
    ('Parasite', 'Drame'),
    ('The Matrix', 'Science-fiction'),
    ('The Matrix', 'Action'),
    ('Toy Story', 'Animation'),
    ('Toy Story', UNISTR('Com\00E9die'))
);

-- ===== UTILISATEURS =====
INSERT INTO UTILISATEUR (nom_utilisateur, email) VALUES ('Alice', 'alice@mail.com');
INSERT INTO UTILISATEUR (nom_utilisateur, email) VALUES ('Bob', 'bob@mail.com');
INSERT INTO UTILISATEUR (nom_utilisateur, email) VALUES ('Mohamed', 'mohamed@mail.com');
INSERT INTO UTILISATEUR (nom_utilisateur, email) VALUES ('Zaineb', 'zaineb@mail.com');

-- ===== NOTES =====
INSERT INTO NOTE (valeur_note, commentaire, id_film, id_utilisateur)
SELECT 5, 'Excellent film !', f.id_film, u.id_utilisateur
FROM FILM f, UTILISATEUR u WHERE f.titre = 'Inception' AND u.nom_utilisateur = 'Alice';

INSERT INTO NOTE (valeur_note, commentaire, id_film, id_utilisateur)
SELECT 4, UNISTR('Tr\00E8s bien construit'), f.id_film, u.id_utilisateur
FROM FILM f, UTILISATEUR u WHERE f.titre = 'Inception' AND u.nom_utilisateur = 'Bob';

INSERT INTO NOTE (valeur_note, commentaire, id_film, id_utilisateur)
SELECT 4, 'Un classique', f.id_film, u.id_utilisateur
FROM FILM f, UTILISATEUR u WHERE f.titre = 'Titanic' AND u.nom_utilisateur = 'Alice';

INSERT INTO NOTE (valeur_note, commentaire, id_film, id_utilisateur)
SELECT 5, UNISTR('Magnifique et \00E9mouvant'), f.id_film, u.id_utilisateur
FROM FILM f, UTILISATEUR u WHERE f.titre = 'Interstellar' AND u.nom_utilisateur = 'Mohamed';

INSERT INTO NOTE (valeur_note, commentaire, id_film, id_utilisateur)
SELECT 5, 'Chef-d''oeuvre', f.id_film, u.id_utilisateur
FROM FILM f, UTILISATEUR u WHERE f.titre = 'The Dark Knight' AND u.nom_utilisateur = 'Bob';

INSERT INTO NOTE (valeur_note, commentaire, id_film, id_utilisateur)
SELECT 3, 'Bien mais long', f.id_film, u.id_utilisateur
FROM FILM f, UTILISATEUR u WHERE f.titre = 'Forrest Gump' AND u.nom_utilisateur = 'Mohamed';

INSERT INTO NOTE (valeur_note, commentaire, id_film, id_utilisateur)
SELECT 5, 'Brillant', f.id_film, u.id_utilisateur
FROM FILM f, UTILISATEUR u WHERE f.titre = 'Parasite' AND u.nom_utilisateur = 'Zaineb';

INSERT INTO NOTE (valeur_note, commentaire, id_film, id_utilisateur)
SELECT 4, NULL, f.id_film, u.id_utilisateur
FROM FILM f, UTILISATEUR u WHERE f.titre = 'The Matrix' AND u.nom_utilisateur = 'Zaineb';

INSERT INTO NOTE (valeur_note, commentaire, id_film, id_utilisateur)
SELECT 4, 'Parfait pour toute la famille', f.id_film, u.id_utilisateur
FROM FILM f, UTILISATEUR u WHERE f.titre = 'Toy Story' AND u.nom_utilisateur = 'Alice';

COMMIT;