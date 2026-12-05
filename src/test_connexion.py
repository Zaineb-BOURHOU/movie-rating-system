from db import get_connection


def main():
    conn = get_connection()
    if conn is None:
        return

    cur = conn.cursor()
    try:
        print("Connexion réussie.")
        print("Version Oracle :", conn.version)

        cur.execute("SELECT COUNT(*) FROM FILM")
        print("Nombre de films :", cur.fetchone()[0])

        cur.execute("SELECT libelle_genre FROM GENRE ORDER BY id_genre")
        for (libelle,) in cur:
            print(" -", libelle)
    finally:
        cur.close()
        conn.close()
        print("Connexion fermée.")


main()