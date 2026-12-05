import oracledb


class ErreurMetier(Exception):
    """Erreur compréhensible par l'utilisateur (doublon, etc.)."""


def _select(conn, sql, **params):
    cur = conn.cursor()
    try:
        cur.execute(sql, **params)
        return cur.fetchall()
    finally:
        cur.close()


TRIS = {
    "titre": "f.titre",
    "annee": "f.annee_sortie DESC, f.titre",
    "note": "moyenne DESC NULLS LAST, nb_notes DESC, f.titre",
}


def lister_films(conn, mot_cle="", id_genre=0, tri="titre"):
    ordre = TRIS.get(tri, TRIS["titre"])
    sql = f"""
        SELECT f.id_film, f.titre, f.annee_sortie,
               (SELECT LISTAGG(g.libelle_genre, ', ')
                       WITHIN GROUP (ORDER BY g.libelle_genre)
                FROM FILM_GENRE fg JOIN GENRE g ON g.id_genre = fg.id_genre
                WHERE fg.id_film = f.id_film) AS genres,
               (SELECT ROUND(AVG(n.valeur_note), 2)
                FROM NOTE n WHERE n.id_film = f.id_film) AS moyenne,
               (SELECT COUNT(*) FROM NOTE n WHERE n.id_film = f.id_film) AS nb_notes
        FROM FILM f
        WHERE UPPER(f.titre) LIKE UPPER('%' || :mot_cle || '%')
          AND (:id_genre = 0 OR EXISTS (
                SELECT 1 FROM FILM_GENRE fg2
                WHERE fg2.id_film = f.id_film AND fg2.id_genre = :id_genre))
        ORDER BY {ordre}
    """
    return _select(conn, sql, mot_cle=mot_cle, id_genre=id_genre)


def lister_utilisateurs(conn):
    return _select(conn, "SELECT id_utilisateur, nom_utilisateur "
                         "FROM UTILISATEUR ORDER BY id_utilisateur")


def lister_films_simple(conn):
    return _select(conn, "SELECT id_film, titre, annee_sortie "
                         "FROM FILM ORDER BY titre")


def classement(conn):
    return _select(conn, """
        SELECT f.titre, f.annee_sortie,
               ROUND(AVG(n.valeur_note), 2) AS moyenne,
               COUNT(n.id_note) AS nb_notes
        FROM FILM f
        JOIN NOTE n ON n.id_film = f.id_film
        GROUP BY f.id_film, f.titre, f.annee_sortie
        ORDER BY moyenne DESC, nb_notes DESC, f.titre
    """)


def ajouter_film(conn, titre, annee, genres):
    cur = conn.cursor()
    try:
        id_film_var = cur.var(int)
        cur.execute(
            """INSERT INTO FILM (titre, annee_sortie)
               VALUES (:titre, :annee)
               RETURNING id_film INTO :id_film""",
            titre=titre, annee=annee, id_film=id_film_var,
        )
        id_film = id_film_var.getvalue()[0]

        for libelle in genres:
            cur.execute(
                "SELECT id_genre FROM GENRE WHERE UPPER(libelle_genre) = UPPER(:l)",
                l=libelle,
            )
            ligne = cur.fetchone()
            if ligne:
                id_genre = ligne[0]
            else:
                id_genre_var = cur.var(int)
                cur.execute(
                    """INSERT INTO GENRE (libelle_genre) VALUES (:l)
                       RETURNING id_genre INTO :id_genre""",
                    l=libelle, id_genre=id_genre_var,
                )
                id_genre = id_genre_var.getvalue()[0]
            cur.execute(
                "INSERT INTO FILM_GENRE (id_film, id_genre) VALUES (:f, :g)",
                f=id_film, g=id_genre,
            )
        conn.commit()
        return id_film
    except oracledb.IntegrityError as e:
        conn.rollback()
        if "UQ_FILM_TITRE_ANNEE" in str(e).upper():
            raise ErreurMetier(f"Le film « {titre} » ({annee}) existe déjà.")
        raise
    except oracledb.Error:
        conn.rollback()
        raise
    finally:
        cur.close()


def noter_film(conn, id_film, id_utilisateur, valeur, commentaire):
    cur = conn.cursor()
    try:
        cur.execute(
            """INSERT INTO NOTE (valeur_note, commentaire, id_film, id_utilisateur)
               VALUES (:valeur, :commentaire, :id_film, :id_utilisateur)""",
            valeur=valeur, commentaire=commentaire,
            id_film=id_film, id_utilisateur=id_utilisateur,
        )
        conn.commit()
    except oracledb.IntegrityError as e:
        conn.rollback()
        if "UQ_NOTE_USER_FILM" in str(e).upper():
            raise ErreurMetier("Vous avez déjà noté ce film.")
        raise
    except oracledb.Error:
        conn.rollback()
        raise
    finally:
        cur.close()


def lister_genres(conn):
    return _select(conn, "SELECT id_genre, libelle_genre FROM GENRE "
                         "ORDER BY libelle_genre")


def get_film(conn, id_film):
    lignes = _select(conn, """
        SELECT f.id_film, f.titre, f.annee_sortie,
               (SELECT LISTAGG(g.libelle_genre, ', ')
                       WITHIN GROUP (ORDER BY g.libelle_genre)
                FROM FILM_GENRE fg JOIN GENRE g ON g.id_genre = fg.id_genre
                WHERE fg.id_film = f.id_film) AS genres,
               (SELECT ROUND(AVG(n.valeur_note), 2)
                FROM NOTE n WHERE n.id_film = f.id_film) AS moyenne,
               (SELECT COUNT(*) FROM NOTE n WHERE n.id_film = f.id_film) AS nb_notes
        FROM FILM f WHERE f.id_film = :id_film
    """, id_film=id_film)
    return lignes[0] if lignes else None


def lister_notes(conn, id_film):
    return _select(conn, """
        SELECT u.nom_utilisateur, n.valeur_note, n.commentaire, n.date_publication
        FROM NOTE n JOIN UTILISATEUR u ON u.id_utilisateur = n.id_utilisateur
        WHERE n.id_film = :id_film
        ORDER BY n.date_publication DESC, n.id_note DESC
    """, id_film=id_film)