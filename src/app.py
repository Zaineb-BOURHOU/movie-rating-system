import os
import oracledb
from flask import Flask, g, render_template, request, redirect, url_for, flash, abort
from markupsafe import escape

import dao
from db import get_connection

app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY", "dev-change-me")


def get_conn():
    """Une connexion Oracle par requête, fermée automatiquement à la fin."""
    if "conn" not in g:
        conn = get_connection()
        if conn is None:
            raise RuntimeError("Connexion à Oracle impossible.")
        g.conn = conn
    return g.conn


@app.teardown_appcontext
def fermer_connexion(exc):
    conn = g.pop("conn", None)
    if conn is not None:
        conn.close()


@app.errorhandler(oracledb.Error)
@app.errorhandler(RuntimeError)
def erreur_base(e):
    return f"<h1>Erreur base de données</h1><p>{escape(e)}</p>", 500


@app.route("/")
def films():
    conn = get_conn()
    mot_cle = request.args.get("q", "").strip()
    id_genre = request.args.get("genre", default=0, type=int)
    tri = request.args.get("tri", "titre")
    lignes = dao.lister_films(conn, mot_cle, id_genre, tri)
    return render_template("films.html", films=lignes, q=mot_cle,
                           genres=dao.lister_genres(conn),
                           id_genre=id_genre, tri=tri)


@app.route("/film/<int:id_film>")
def film(id_film):
    conn = get_conn()
    infos = dao.get_film(conn, id_film)
    if infos is None:
        abort(404)
    return render_template("film.html", f=infos,
                           notes=dao.lister_notes(conn, id_film))


@app.route("/ajouter", methods=["GET", "POST"])
def ajouter():
    if request.method == "POST":
        titre = request.form.get("titre", "").strip()
        try:
            annee = int(request.form.get("annee", "").strip())
        except ValueError:
            annee = None
        if not titre:
            flash("Le titre est obligatoire.", "erreur")
        elif annee is None or not 1888 <= annee <= 2100:
            flash("L'année doit être un entier entre 1888 et 2100.", "erreur")
        else:
            genres = []
            for g_ in request.form.get("genres", "").split(","):
                g_ = g_.strip()
                if g_ and g_.lower() not in [x.lower() for x in genres]:
                    genres.append(g_[:50])
            try:
                id_film = dao.ajouter_film(get_conn(), titre[:200], annee, genres)
                flash(f"Film « {titre} » ajouté (id {id_film}).", "succes")
                return redirect(url_for("films"))
            except dao.ErreurMetier as e:
                flash(str(e), "erreur")
    return render_template("ajouter.html")


@app.route("/evaluer", methods=["GET", "POST"])
def evaluer():
    conn = get_conn()
    utilisateurs = dao.lister_utilisateurs(conn)
    films_liste = dao.lister_films_simple(conn)
    if request.method == "POST":
        try:
            id_u = int(request.form["utilisateur"])
            id_f = int(request.form["film"])
            valeur = int(request.form["note"])
        except (KeyError, ValueError):
            flash("Formulaire incomplet ou invalide.", "erreur")
        else:
            if not 1 <= valeur <= 5:
                flash("La note doit être comprise entre 1 et 5.", "erreur")
            else:
                commentaire = request.form.get("commentaire", "").strip()[:500] or None
                try:
                    dao.noter_film(conn, id_f, id_u, valeur, commentaire)
                    flash("Votre évaluation a été enregistrée avec succès.", "succes")
                    return redirect(url_for("film", id_film=id_f))
                except dao.ErreurMetier as e:
                    flash(str(e), "erreur")
    choix = request.args.get("film", type=int)
    return render_template("evaluer.html", utilisateurs=utilisateurs,
                           films=films_liste, choix=choix)


@app.route("/classement")
def classement():
    return render_template("classement.html", lignes=dao.classement(get_conn()))


if __name__ == "__main__":
    app.run(debug=True)