SELECT f.id_film,
       f.titre,
       f.annee_sortie,
       LISTAGG(g.libelle_genre, ', ') WITHIN GROUP (ORDER BY g.libelle_genre) AS genres
FROM FILM f
LEFT JOIN FILM_GENRE fg ON f.id_film = fg.id_film
LEFT JOIN GENRE g ON g.id_genre = fg.id_genre
GROUP BY f.id_film, f.titre, f.annee_sortie
ORDER BY f.id_film;

SELECT f.id_film,
       f.titre,
       f.annee_sortie,
       LISTAGG(g.libelle_genre, ', ') WITHIN GROUP (ORDER BY g.libelle_genre) AS genres
FROM FILM f
LEFT JOIN FILM_GENRE fg ON f.id_film = fg.id_film
LEFT JOIN GENRE g ON g.id_genre = fg.id_genre
WHERE UPPER(f.titre) LIKE UPPER('%' || :mot_cle || '%')
GROUP BY f.id_film, f.titre, f.annee_sortie
ORDER BY f.titre;

SELECT f.id_film,
       f.titre,
       f.annee_sortie,
       ROUND(AVG(n.valeur_note), 2) AS moyenne,
       COUNT(n.id_note)             AS nb_notes
FROM FILM f
JOIN NOTE n ON n.id_film = f.id_film
GROUP BY f.id_film, f.titre, f.annee_sortie
ORDER BY moyenne DESC, nb_notes DESC, f.titre;