SET LINESIZE 200
SET PAGESIZE 50
SET ECHO ON
COLUMN titre FORMAT A20
COLUMN genres FORMAT A40
COLUMN table_name FORMAT A20

SPOOL docs/captures/01_tables.txt
SELECT table_name FROM user_tables ORDER BY table_name;
SPOOL OFF

SPOOL docs/captures/02_counts.txt
SELECT (SELECT COUNT(*) FROM FILM)        AS nb_films,
       (SELECT COUNT(*) FROM GENRE)       AS nb_genres,
       (SELECT COUNT(*) FROM UTILISATEUR) AS nb_users,
       (SELECT COUNT(*) FROM NOTE)        AS nb_notes,
       (SELECT COUNT(*) FROM FILM_GENRE)  AS nb_liens
FROM dual;
SPOOL OFF