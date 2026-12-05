# Présentation des principales requêtes SQL

## 1. Afficher tous les films
**Objectif :** lister les films avec leurs genres sur une seule ligne.

```sql
SELECT f.id_film, f.titre, f.annee_sortie,
       LISTAGG(g.libelle_genre, ', ')
           WITHIN GROUP (ORDER BY g.libelle_genre) AS genres
FROM FILM f
LEFT JOIN FILM_GENRE fg ON f.id_film = fg.id_film
LEFT JOIN GENRE g ON g.id_genre = fg.id_genre
GROUP BY f.id_film, f.titre, f.annee_sortie
ORDER BY f.id_film;
```

**Notions :** double jointure externe, `LISTAGG`, `GROUP BY`. Le `LEFT JOIN`
conserve les films qui n'ont pas encore de genre.

## 2. Rechercher un film
**Objectif :** trouver un film par titre ou mot-clé, sans tenir compte de la casse.

```sql
SELECT f.id_film, f.titre, f.annee_sortie,
       LISTAGG(g.libelle_genre, ', ')
           WITHIN GROUP (ORDER BY g.libelle_genre) AS genres
FROM FILM f
LEFT JOIN FILM_GENRE fg ON f.id_film = fg.id_film
LEFT JOIN GENRE g ON g.id_genre = fg.id_genre
WHERE UPPER(f.titre) LIKE UPPER('%' || :mot_cle || '%')
GROUP BY f.id_film, f.titre, f.annee_sortie
ORDER BY f.titre;
```

**Notions :** `LIKE`, `UPPER`, variable de liaison `:mot_cle` (requête
paramétrée qui protège contre l'injection SQL).

## 3. Ajouter un film
**Objectif :** créer un film, ses genres éventuellement nouveaux et les liens
associés, dans une seule transaction.

```sql
INSERT INTO FILM (titre, annee_sortie)
VALUES (:titre, :annee)
RETURNING id_film INTO :id_film;

SELECT id_genre FROM GENRE WHERE UPPER(libelle_genre) = UPPER(:l);

INSERT INTO GENRE (libelle_genre) VALUES (:l)
RETURNING id_genre INTO :id_genre;

INSERT INTO FILM_GENRE (id_film, id_genre) VALUES (:f, :g);
```

**Notions :** `INSERT ... RETURNING`, clés générées automatiquement
(`IDENTITY`), `COMMIT` en fin d'opération et `ROLLBACK` en cas d'erreur.

## 4. Évaluer un film
**Objectif :** enregistrer la note d'un utilisateur pour un film.

```sql
SELECT id_utilisateur, nom_utilisateur FROM UTILISATEUR ORDER BY id_utilisateur;
SELECT id_film, titre, annee_sortie FROM FILM ORDER BY id_film;

INSERT INTO NOTE (valeur_note, commentaire, id_film, id_utilisateur)
VALUES (:valeur, :commentaire, :id_film, :id_utilisateur);
```

**Notions :** `INSERT` paramétré, clés étrangères, contrainte
`CHECK (valeur_note BETWEEN 1 AND 5)` qui refuse toute note hors intervalle
même si l'application ne la contrôlait pas.

## 5. Classement des films
**Objectif :** classer les films par note moyenne, calculée par Oracle.

```sql
SELECT f.titre, f.annee_sortie,
       ROUND(AVG(n.valeur_note), 2) AS moyenne,
       COUNT(n.id_note) AS nb_notes
FROM FILM f
JOIN NOTE n ON n.id_film = f.id_film
GROUP BY f.id_film, f.titre, f.annee_sortie
ORDER BY moyenne DESC, nb_notes DESC, f.titre;
```

**Notions :** jointure, `AVG`, `COUNT`, `GROUP BY`, tri sur plusieurs critères.
Le `JOIN` simple exclut les films sans note, qui n'ont pas de moyenne.