SET LINESIZE 200
SET PAGESIZE 50
SET ECHO ON
COLUMN titre FORMAT A20
COLUMN nom_utilisateur FORMAT A15
COLUMN commentaire FORMAT A30

SPOOL docs/captures/09_verif_oracle.txt
SELECT n.id_note, f.titre, u.nom_utilisateur, n.valeur_note,
       n.commentaire, n.date_publication
FROM NOTE n
JOIN FILM f ON f.id_film = n.id_film
JOIN UTILISATEUR u ON u.id_utilisateur = n.id_utilisateur
ORDER BY n.id_note DESC
FETCH FIRST 3 ROWS ONLY;
SPOOL OFF