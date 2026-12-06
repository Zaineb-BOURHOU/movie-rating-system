# Movie Rating System

Application console de gestion et d'évaluation de films, développée en Python
avec une base de données Oracle (module IBDA).

## Fonctionnalités
1. Afficher tous les films avec leurs genres
2. Rechercher un film par titre ou mot-clé
3. Ajouter un film (avec ses genres)
4. Évaluer un film (note de 1 à 5 et commentaire)
5. Afficher le classement par note moyenne

## Interface web (bonus)
`python src/app.py` puis ouvrir http://127.0.0.1:5000

## Prérequis
- Python 3.8+
- Oracle Database (testé avec Oracle 23ai Free, service `FREE`)

## Installation
```bash
git clone [<url-du-depot>](https://github.com/Zaineb-BOURHOU/movie-rating-system.git)
cd movie-rating-system
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```
1. Copier `.env.example` en `.env` et renseigner les paramètres de connexion.
2. Dans SQL*Plus ou SQL Developer, exécuter `@sql/00_all.sql`.
3. Lancer l'application : `python src/main.py`

## Structure
```
sql/    scripts de création, données de test, requêtes
src/    code Python (db.py, main.py)
docs/   rapport, présentation des requêtes, captures d'écran
```

## Sécurité
Les identifiants ne sont jamais versionnés : le fichier `.env` est dans `.gitignore`.
