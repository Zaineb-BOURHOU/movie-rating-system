# Rapport de mini-projet : Movie Rating System

**Module :** IBDA, Pr. Houda BENHAR
**Étudiante :** Zaineb BOURHOU, filière SID
**Année universitaire :** 2026/2027

## 1. Introduction
Ce projet consiste à développer une application console de gestion et
d'évaluation de films. Technologies : Python 3, Oracle Database 23ai Free,
bibliothèque `oracledb` (mode thin), `python-dotenv`, Git/GitHub.
Dépôt : [\[lien GitHub\]](https://github.com/Zaineb-BOURHOU/movie-rating-system)

## 2. Conception
### MCD
Quatre entités : FILM, GENRE, UTILISATEUR, NOTE, et quatre associations :
APPARTIENT (FILM-GENRE, 0,N / 0,N), CONCERNE (FILM-NOTE) et ÉMET
(UTILISATEUR-NOTE), toutes deux 0,N côté film ou utilisateur et 1,1 côté note.

### MLD
```
FILM (id_film, titre, annee_sortie)
GENRE (id_genre, libelle_genre)
FILM_GENRE (#id_film, #id_genre)
UTILISATEUR (id_utilisateur, nom_utilisateur, email)
NOTE (id_note, valeur_note, commentaire, date_publication,
      #id_film, #id_utilisateur)
```
L'association APPARTIENT, de cardinalités (0,N)-(0,N), devient la table
FILM_GENRE, dont la clé primaire est composée. Les associations (1,1)-(0,N)
font migrer la clé du côté (0,N) vers NOTE sous forme de clés étrangères.
Le MLD compte donc cinq tables, et non trois comme le suggère l'énoncé.

## 3. Base de données
- Clés primaires auto-générées (`GENERATED ALWAYS AS IDENTITY`).
- Clés étrangères avec `ON DELETE CASCADE`.
- `CHECK` sur la note (1 à 5) et sur l'année de sortie (1888 à 2100).
- `UNIQUE` sur le libellé du genre et sur l'email.
- `UNIQUE (id_utilisateur, id_film)` sur NOTE : un utilisateur ne note un film qu'une fois.
- `UNIQUE (titre, annee_sortie)` sur FILM : pas de film en double.
- `NOT NULL` sur les champs obligatoires, `date_publication` par défaut à `SYSDATE`.

Scripts : `sql/01_creation_tables.sql`, `sql/02_donnees_test.sql`.
Jeu de test : 8 films, 7 genres, 4 utilisateurs, 9 notes, 16 liens film-genre.

## 4. Application
- `src/db.py` : connexion à Oracle, paramètres lus dans `.env`.
- `src/main.py` : menu principal et une fonction par fonctionnalité.

| Option | Fonction |
|---|---|
| 1 | `afficher_tous_les_films` |
| 2 | `rechercher_film` |
| 3 | `ajouter_film` |
| 4 | `evaluer_film` |
| 5 | `afficher_meilleurs_films` |
| 0 | fermeture propre de la connexion |

Les requêtes principales sont détaillées dans `docs/requetes.md`.

## 5. Gestion des erreurs et sécurité
- Saisies contrôlées (entiers, bornes, champs obligatoires, longueurs).
- `try/except oracledb.Error` autour des accès à la base.
- `COMMIT` après chaque opération réussie, `ROLLBACK` en cas d'échec.
- Requêtes paramétrées (variables de liaison) contre l'injection SQL.
- Curseurs et connexion fermés dans des blocs `finally`.
- Identifiants Oracle stockés dans `.env`, exclu du dépôt par `.gitignore`.

## 6. Tests et résultats
Captures dans `docs/captures/` :

| Test | Capture |
|---|---|
| Création des tables | ![](captures/01_tables.png) |
| Données insérées | ![](captures/02_counts.png) |
| Menu | ![](captures/03_menu.png) |
| Liste des films | ![](captures/04_liste.png) |
| Recherche | ![](captures/05_recherche.png) |
| Ajout d'un film | ![](captures/06_ajout.png) |
| Évaluation (refus puis succès) | ![](captures/07_evaluation.png) |
| Classement | ![](captures/08_classement.png) |
| Vérification dans Oracle | ![](captures/09_verif_oracle.png) |
| Sortie | ![](captures/10_quitter.png) |

## 7. Difficultés rencontrées
- **Encodage des accents :** la console Windows a provoqué un double encodage
  UTF-8 (« Comédie » stocké sur 10 octets au lieu de 8). Diagnostic avec `DUMP`
  et `ASCIISTR`, correction avec `UNISTR('Com\00E9die')`. Les scripts SQL
  utilisent désormais `UNISTR`.
- **Service de connexion :** l'erreur `DPY-6001` venait d'un nom de service
  incorrect. `lsnrctl status` a montré que le service de la CDB est `FREE`.
  Le compte `C##ZAINEB` étant un utilisateur commun, il faut s'y connecter et
  non à `freepdb1`.
- Des doublons créés pendant les tests ont été détectés (Avatar, double note) et corrigés par des contraintes `UNIQUE` et la gestion de `IntegrityError`.

## 8. Conclusion et améliorations possibles
L'application répond à toutes les fonctionnalités demandées, avec des données
réellement stockées dans Oracle. Améliorations envisagées : moyenne dans la
liste des films, empêcher qu'un utilisateur note deux fois le même film,
modification et suppression de films, export CSV, tests automatisés.