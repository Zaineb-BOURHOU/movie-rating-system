-- Nettoyage (ignore les erreurs si les tables n'existent pas encore)
DROP TABLE NOTE CASCADE CONSTRAINTS;
DROP TABLE FILM_GENRE CASCADE CONSTRAINTS;
DROP TABLE UTILISATEUR CASCADE CONSTRAINTS;
DROP TABLE GENRE CASCADE CONSTRAINTS;
DROP TABLE FILM CASCADE CONSTRAINTS;

CREATE TABLE FILM (
    id_film       NUMBER GENERATED ALWAYS AS IDENTITY,
    titre         VARCHAR2(200) NOT NULL,
    annee_sortie  NUMBER(4) NOT NULL,
    CONSTRAINT pk_film PRIMARY KEY (id_film),
    CONSTRAINT ck_film_annee CHECK (annee_sortie BETWEEN 1888 AND 2026),
    CONSTRAINT uq_film_titre_annee UNIQUE (titre, annee_sortie)
);

CREATE TABLE GENRE (
    id_genre       NUMBER GENERATED ALWAYS AS IDENTITY,
    libelle_genre  VARCHAR2(50) NOT NULL,
    CONSTRAINT pk_genre PRIMARY KEY (id_genre),
    CONSTRAINT uq_genre_libelle UNIQUE (libelle_genre)
);

CREATE TABLE FILM_GENRE (
    id_film   NUMBER NOT NULL,
    id_genre  NUMBER NOT NULL,
    CONSTRAINT pk_film_genre PRIMARY KEY (id_film, id_genre),
    CONSTRAINT fk_fg_film  FOREIGN KEY (id_film)  REFERENCES FILM(id_film) ON DELETE CASCADE,
    CONSTRAINT fk_fg_genre FOREIGN KEY (id_genre) REFERENCES GENRE(id_genre) ON DELETE CASCADE
);

CREATE TABLE UTILISATEUR (
    id_utilisateur   NUMBER GENERATED ALWAYS AS IDENTITY,
    nom_utilisateur  VARCHAR2(100) NOT NULL,
    email            VARCHAR2(150) NOT NULL,
    CONSTRAINT pk_utilisateur PRIMARY KEY (id_utilisateur),
    CONSTRAINT uq_utilisateur_email UNIQUE (email)
);

CREATE TABLE NOTE (
    id_note           NUMBER GENERATED ALWAYS AS IDENTITY,
    valeur_note       NUMBER(1) NOT NULL,
    commentaire       VARCHAR2(500),
    date_publication  DATE DEFAULT SYSDATE NOT NULL,
    id_film           NUMBER NOT NULL,
    id_utilisateur    NUMBER NOT NULL,
    CONSTRAINT pk_note PRIMARY KEY (id_note),
    CONSTRAINT ck_note_valeur CHECK (valeur_note BETWEEN 1 AND 5),
    CONSTRAINT uq_note_user_film UNIQUE (id_utilisateur, id_film),
    CONSTRAINT fk_note_film FOREIGN KEY (id_film) REFERENCES FILM(id_film) ON DELETE CASCADE,
    CONSTRAINT fk_note_user FOREIGN KEY (id_utilisateur) REFERENCES UTILISATEUR(id_utilisateur) ON DELETE CASCADE
);
