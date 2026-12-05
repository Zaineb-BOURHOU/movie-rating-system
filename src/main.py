import oracledb
from db import get_connection

LARGEUR = 32


# ---------- Utilitaires d'affichage et de saisie ----------

def titre_section(titre):
    print("\n" + "=" * LARGEUR)
    print(f" {titre}")
    print("=" * LARGEUR)


def saisir_entier(message, minimum=None, maximum=None):
    """Demande un entier, redemande tant que la saisie est invalide."""
    while True:
        valeur = input(message).strip()
        try:
            nombre = int(valeur)
        except ValueError:
            print("Saisie invalide : entre un nombre entier.")
            continue
        if minimum is not None and nombre < minimum:
            print(f"La valeur doit être au moins {minimum}.")
            continue
        if maximum is not None and nombre > maximum:
            print(f"La valeur doit être au plus {maximum}.")
            continue
        return nombre


def saisir_texte(message, obligatoire=True, longueur_max=None):
    """Demande un texte, redemande si obligatoire et vide ou trop long."""
    while True:
        texte = input(message).strip()
        if obligatoire and not texte:
            print("Ce champ est obligatoire.")
            continue
        if longueur_max and len(texte) > longueur_max:
            print(f"Maximum {longueur_max} caractères.")
            continue
        return texte


def afficher_films(lignes):
    """Affiche une liste de films (id, titre, année, genres) sous forme de tableau."""
    print(f"\n{'ID':<5}{'Titre':<28}{'Année':<8}Genres")
    print("-" * 70)
    for id_film, titre, annee, genres in lignes:
        print(f"{id_film:<5}{titre:<28}{annee:<8}{genres or '-'}")


# ---------- 1. Afficher tous les films ----------

def afficher_tous_les_films(conn):
    titre_section("LISTE DES FILMS")
    sql = """
        SELECT f.id_film, f.titre, f.annee_sortie,
               LISTAGG(g.libelle_genre, ', ')
                   WITHIN GROUP (ORDER BY g.libelle_genre) AS genres
        FROM FILM f
        LEFT JOIN FILM_GENRE fg ON f.id_film = fg.id_film
        LEFT JOIN GENRE g ON g.id_genre = fg.id_genre
        GROUP BY f.id_film, f.titre, f.annee_sortie
        ORDER BY f.id_film
    """
    cur = conn.cursor()
    try:
        cur.execute(sql)
        lignes = cur.fetchall()
    finally:
        cur.close()

    if not lignes:
        print("Aucun film enregistré.")
    else:
        afficher_films(lignes)


# ---------- 2. Rechercher un film ----------

def rechercher_film(conn):
    titre_section("RECHERCHER UN FILM")
    mot_cle = saisir_texte("Titre ou mot-clé : ")
    sql = """
        SELECT f.id_film, f.titre, f.annee_sortie,
               LISTAGG(g.libelle_genre, ', ')
                   WITHIN GROUP (ORDER BY g.libelle_genre) AS genres
        FROM FILM f
        LEFT JOIN FILM_GENRE fg ON f.id_film = fg.id_film
        LEFT JOIN GENRE g ON g.id_genre = fg.id_genre
        WHERE UPPER(f.titre) LIKE UPPER('%' || :mot_cle || '%')
        GROUP BY f.id_film, f.titre, f.annee_sortie
        ORDER BY f.titre
    """
    cur = conn.cursor()
    try:
        cur.execute(sql, mot_cle=mot_cle)
        lignes = cur.fetchall()
    finally:
        cur.close()

    if not lignes:
        print(f"Aucun film trouvé pour « {mot_cle} ».")
    else:
        afficher_films(lignes)


# ---------- 3. Ajouter un nouveau film ----------

def ajouter_film(conn):
    titre_section("AJOUTER UN FILM")
    titre = saisir_texte("Titre : ", longueur_max=200)
    annee = saisir_entier("Année de sortie : ", 1888, 2100)
    saisie_genres = saisir_texte(
        "Genres (séparés par des virgules) : ", obligatoire=False
    )

    # Nettoyage : suppression des vides et des doublons (insensible à la casse)
    genres = []
    for g in saisie_genres.split(","):
        g = g.strip()
        if g and g.lower() not in [x.lower() for x in genres]:
            genres.append(g[:50])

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
        print(f"Film « {titre} » ({annee}) ajouté avec succès (id {id_film}).")
    except oracledb.IntegrityError as e:
        conn.rollback()
        if "UQ_FILM_TITRE_ANNEE" in str(e).upper():
            print(f"Le film « {titre} » ({annee}) existe déjà.")
        else:
            print(f"Données refusées par la base : {e}")
    except oracledb.Error as e:
        conn.rollback()
        print(f"Erreur lors de l'ajout, opération annulée : {e}")
    finally:
        cur.close()


# ---------- 4. Évaluer un film ----------

def evaluer_film(conn):
    titre_section("ÉVALUER UN FILM")
    cur = conn.cursor()
    try:
        # 1) Utilisateur
        cur.execute(
            "SELECT id_utilisateur, nom_utilisateur FROM UTILISATEUR "
            "ORDER BY id_utilisateur"
        )
        utilisateurs = cur.fetchall()
        if not utilisateurs:
            print("Aucun utilisateur enregistré.")
            return
        print("Liste des utilisateurs :")
        for id_u, nom in utilisateurs:
            print(f"  {id_u}. {nom}")
        ids_u = [u[0] for u in utilisateurs]
        while True:
            id_utilisateur = saisir_entier("Choisir votre identifiant : ")
            if id_utilisateur in ids_u:
                break
            print("Identifiant inconnu.")

        # 2) Film
        cur.execute(
            "SELECT id_film, titre, annee_sortie FROM FILM ORDER BY id_film"
        )
        films = cur.fetchall()
        if not films:
            print("Aucun film enregistré.")
            return
        print("\nListe des films :")
        for id_f, titre, annee in films:
            print(f"  {id_f}. {titre} ({annee})")
        ids_f = [f[0] for f in films]
        while True:
            id_film = saisir_entier("Choisir un film : ")
            if id_film in ids_f:
                break
            print("Identifiant de film inconnu.")

        # 3) Note et commentaire
        valeur = saisir_entier("Attribuer une note (1 à 5) : ", 1, 5)
        commentaire = saisir_texte(
            "Ajouter un commentaire (facultatif) : ",
            obligatoire=False, longueur_max=500,
        )

        # 4) Enregistrement
        cur.execute(
            """INSERT INTO NOTE (valeur_note, commentaire, id_film, id_utilisateur)
               VALUES (:valeur, :commentaire, :id_film, :id_utilisateur)""",
            valeur=valeur,
            commentaire=commentaire or None,
            id_film=id_film,
            id_utilisateur=id_utilisateur,
        )
        conn.commit()
        print("Votre évaluation a été enregistrée avec succès.")
    except oracledb.IntegrityError as e:
        conn.rollback()
        if "UQ_NOTE_USER_FILM" in str(e).upper():
            print("Vous avez déjà noté ce film. Une seule note par film est autorisée.")
        else:
            print(f"Données refusées par la base : {e}")
    except oracledb.Error as e:
        conn.rollback()
        print(f"Erreur lors de l'enregistrement, opération annulée : {e}")
    finally:
        cur.close()


# ---------- 5. Films les mieux notés ----------

def afficher_meilleurs_films(conn):
    titre_section("FILMS LES MIEUX NOTÉS")
    sql = """
        SELECT f.titre, f.annee_sortie,
               ROUND(AVG(n.valeur_note), 2) AS moyenne,
               COUNT(n.id_note) AS nb_notes
        FROM FILM f
        JOIN NOTE n ON n.id_film = f.id_film
        GROUP BY f.id_film, f.titre, f.annee_sortie
        ORDER BY moyenne DESC, nb_notes DESC, f.titre
    """
    cur = conn.cursor()
    try:
        cur.execute(sql)
        lignes = cur.fetchall()
    finally:
        cur.close()

    if not lignes:
        print("Aucune note enregistrée.")
        return

    print(f"\n{'#':<4}{'Titre':<28}{'Année':<8}{'Moyenne':<10}Notes")
    print("-" * 60)
    for rang, (titre, annee, moyenne, nb) in enumerate(lignes, start=1):
        print(f"{rang:<4}{titre:<28}{annee:<8}{moyenne:<10}{nb}")


# ---------- Menu principal ----------

def afficher_menu():
    print("\n" + "=" * LARGEUR)
    print(" MOVIE RATING SYSTEM")
    print("=" * LARGEUR)
    print("1. Afficher tous les films")
    print("2. Rechercher un film")
    print("3. Ajouter un nouveau film")
    print("4. Évaluer un film")
    print("5. Afficher les films les mieux notés")
    print("0. Quitter")
    print("=" * LARGEUR)


def main():
    conn = get_connection()
    if conn is None:
        print("Impossible de démarrer : connexion à la base échouée.")
        return

    actions = {
        1: afficher_tous_les_films,
        2: rechercher_film,
        3: ajouter_film,
        4: evaluer_film,
        5: afficher_meilleurs_films,
    }

    try:
        while True:
            afficher_menu()
            choix = saisir_entier("Votre choix : ", 0, 5)
            if choix == 0:
                break
            try:
                actions[choix](conn)
            except oracledb.Error as e:
                print(f"Erreur Oracle : {e}")
    except (KeyboardInterrupt, EOFError):
        print("\nInterruption par l'utilisateur.")
    finally:
        conn.close()
        print("Connexion fermée. Au revoir !")


if __name__ == "__main__":
    main()