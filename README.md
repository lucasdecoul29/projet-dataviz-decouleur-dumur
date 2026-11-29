# Projet DataViz – Divvy Bike Sharing

**Mastère Big Data & IA – M1**  
**Projet : De la donnée massive au tableau de bord décisionnel**

## 1. Présentation du projet

### 1.1 Contexte

Ce projet consiste à exploiter les données de déplacements du système de vélos en libre-service **Divvy**, situé à Chicago, aux États-Unis.

L'objectif est de transformer un volume important de données brutes en informations exploitables pour aider un responsable marketing et fidélisation à mieux cibler ses campagnes de conversion des utilisateurs occasionnels vers les abonnements annuels.

### 1.2 Problématique décisionnelle

**Dans quelles stations et à quelles périodes concentrer les campagnes de conversion des utilisateurs occasionnels ?**

Pour répondre à cette problématique, le projet repose sur plusieurs dimensions d'analyse :

- **Temporelle :** identifier les mois et périodes de forte activité des utilisateurs occasionnels.
- **Géographique :** repérer les stations concentrant un volume important de trajets occasionnels.
- **Comportementale :** comparer les habitudes des utilisateurs selon les types de véhicules utilisés.
- **Comparative :** étudier l'évolution des comportements entre 2024 et 2025.

### 1.3 Persona

Notre persona est un **responsable marketing et fidélisation de Divvy**.

Son objectif est de développer le nombre d'abonnements annuels en comprenant les habitudes des utilisateurs occasionnels.

Il souhaite notamment identifier les stations à fort potentiel de conversion, déterminer les périodes les plus favorables aux campagnes marketing et adapter ses actions aux habitudes des utilisateurs.

## 2. Présentation du jeu de données

### 2.1 Source

Les données historiques sont publiquement mises à disposition par Divvy sous forme de fichiers CSV mensuels.

Sources :
- [Divvy – System Data](https://divvybikes.com/system-data)
- [Divvy Trip Data – Archive des fichiers](https://divvy-tripdata.s3.amazonaws.com/index.html)
- [Divvy – Informations sur le service](https://divvybikes.com/)

### 2.2 Période et volume

L'étude porte sur les déplacements effectués entre **janvier 2024 et décembre 2025**, soit 24 mois de données.

Après consolidation des fichiers mensuels, le jeu de données contient **11 413 562 trajets** dans la couche Bronze.

### 2.3 Description des principales variables

| Variable | Description |
|---|---|
| `ride_id` | Identifiant du trajet |
| `rideable_type` | Type de véhicule utilisé |
| `started_at` | Date et heure de départ |
| `ended_at` | Date et heure d'arrivée |
| `start_station_name` | Nom de la station de départ |
| `end_station_name` | Nom de la station d'arrivée |
| `start_lat` / `start_lng` | Coordonnées géographiques du départ |
| `end_lat` / `end_lng` | Coordonnées géographiques de l'arrivée |
| `member_casual` | Catégorie de l'utilisateur : abonné ou occasionnel |

## 3. Architecture technique

Le projet repose sur une architecture Data Lake organisée en trois couches : Bronze, Silver et Gold.

### 3.1 Technologies utilisées

| Technologie | Utilisation |
|---|---|
| Docker Compose | Orchestration des services |
| Jupyter Notebook | Exécution des notebooks |
| Apache Spark / PySpark | Traitement des données massives |
| Delta Lake | Stockage des tables au format Delta |
| RustFS | Stockage objet du Data Lake |
| PostgreSQL | Stockage des tables analytiques Gold |
| Adminer | Administration de PostgreSQL |
| Python | Traitement et exploration des données |
| Streamlit | Tableau de bord décisionnel |
| RDF / SPARQL | Modélisation et interrogation des données sémantiques |

### 3.2 Organisation des couches

- **Bronze :** stockage des données brutes issues des fichiers CSV au format Delta.
- **Silver :** nettoyage, normalisation et typage des données afin de les rendre exploitables.
- **Gold :** agrégation des données et préparation des indicateurs destinés à l'analyse et à la visualisation.

Les données sont stockées dans RustFS. Les tables Gold sont également exportées dans PostgreSQL afin d'être exploitées par le tableau de bord Streamlit.

## 4. Qualité et préparation des données

### 4.1 Couche Bronze

Les 24 fichiers mensuels sont consolidés et enregistrés dans le Data Lake au format Delta.

Volume obtenu : **11 413 562 trajets**.

### 4.2 Couche Silver

La couche Silver applique plusieurs règles de nettoyage et de transformation :

- Suppression des identifiants de trajets dupliqués. Les 211 doublons détectés correspondaient à des trajets identiques après normalisation des horodatages à la seconde près.
- Suppression des trajets présentant une durée nulle ou négative, à l'exception de 72 trajets concernés par le changement d'heure, conservés avec une durée `NULL`.
- Conservation des trajets dont les stations de départ ou d'arrivée sont manquantes, car ils restent exploitables pour les analyses temporelles et comportementales.
- Conservation des coordonnées d'arrivée manquantes.
- Conversion des dates en timestamps et des coordonnées géographiques en valeurs numériques.

Au total, **891 lignes ont été supprimées** : 211 doublons et 680 trajets présentant une durée invalide.

Volume obtenu : **11 412 671 trajets**.

### 4.3 Couche Gold

La couche Gold transforme les données Silver en trois tables analytiques :

| Table | Description |
|---|---|
| `gold_station_period` | Analyse des trajets par station et période |
| `gold_monthly_overview` | Évolution mensuelle des trajets selon la catégorie d'utilisateur et le type de véhicule |
| `gold_station_ranking` | Classement des stations selon le volume de trajets occasionnels et leur part dans le trafic total |

Un seuil minimal de 500 trajets sur la période étudiée est appliqué au classement des stations afin de limiter les effets des faibles volumes.

**Volumes obtenus :**

| Table | Nombre de lignes |
|---|---:|
| `gold_station_period` | 2 334 505 |
| `gold_monthly_overview` | 100 |
| `gold_station_ranking` | 1 034 |

Les tables Gold sont enregistrées dans RustFS au format Delta et exportées dans PostgreSQL.

## 5. Couche sémantique

Le projet comprend également une modélisation sémantique des données à l'aide de RDF et de SPARQL.

Cette partie comprend :
- Une ontologie décrivant les concepts et relations du domaine Divvy.
- Un graphe RDF construit à partir des données du projet.
- Trois requêtes SPARQL permettant d'interroger les données sémantiques.

Le graphe généré contient **10 765 triples**.

Pour les instructions détaillées concernant l'ontologie, le graphe RDF et les requêtes SPARQL, consulter le fichier `semantic/README.md`.

## 6. Installation et exécution du projet

### 6.1 Prérequis

Avant de commencer, les éléments suivants doivent être installés :

- Git
- Docker Desktop avec Docker Compose
- Python 3

### 6.2 Récupération du projet

Cloner le dépôt GitHub :

```bash
git clone https://github.com/lucasdecoul29/projet-dataviz-decouleur-dumur.git
```

Accéder au dossier du projet :

```bash
cd projet-dataviz-decouleur-dumur
```

### 6.3 Téléchargement des données

Les fichiers CSV ne sont pas inclus dans le dépôt GitHub afin de limiter sa taille.

Le script `scripts/download_data.py` permet de télécharger automatiquement les 24 fichiers mensuels couvrant la période 2024-2025.

Depuis la racine du projet, exécuter :

```bash
python scripts/download_data.py
```

Les fichiers CSV sont automatiquement téléchargés et extraits dans le dossier `data/raw/`.

Le script ne télécharge pas à nouveau les fichiers CSV déjà présents.

Avant de poursuivre, vérifier que les 24 fichiers mensuels sont bien présents dans `data/raw/`.

### 6.4 Démarrage des services Docker

Depuis la racine du projet, démarrer les services :

```bash
docker compose up -d
```

Cette commande démarre les services suivants :

| Service | Adresse | Fonction |
|---|---|---|
| Jupyter | http://localhost:8888 | Exécution des notebooks |
| RustFS | http://localhost:9001 | Interface du stockage objet |
| PostgreSQL | localhost:5432 | Base de données |
| Adminer | http://localhost:8080 | Administration de PostgreSQL |

Pour récupérer le token d'accès à Jupyter si nécessaire :

```bash
docker compose logs jupyter
```

### 6.5 Exécution du notebook de préparation

Ouvrir Jupyter à l'adresse :

http://localhost:8888

Accéder au notebook :

`preparation-donnees-bronze-silver-gold.ipynb`

Exécuter les cellules **dans l'ordre**, depuis le début du notebook.

Ce notebook réalise les opérations suivantes :

1. Initialisation de la session Spark et configuration de l'accès à RustFS.
2. Lecture des fichiers CSV et construction de la couche Bronze.
3. Nettoyage et transformation des données pour construire la couche Silver.
4. Harmonisation des identifiants des stations.
5. Agrégation des données et construction des trois tables Gold.
6. Export des tables Gold vers PostgreSQL.
7. Construction et exploitation des éléments sémantiques RDF et SPARQL.

À la fin de cette étape, les données sont disponibles dans RustFS et les tables Gold sont accessibles dans PostgreSQL.

### 6.6 Exécution du notebook d'exploration

Dans Jupyter, ouvrir :

`exploration-donnees.ipynb`

Exécuter les cellules dans l'ordre.

Ce notebook charge directement les trois tables Gold enregistrées dans RustFS et réalise :

- L'exploration temporelle des trajets.
- L'analyse de la fréquentation des stations.
- La comparaison des types de véhicules.
- La comparaison des visualisations avant/après.
- L'évolution de la fréquentation des principales stations entre 2024 et 2025.
- L'interprétation des résultats et la conclusion générale.

**Important :** le notebook d'exploration nécessite que les tables Gold aient été préalablement construites par le notebook de préparation.

## 7. Consultation des données dans PostgreSQL

Les tables Gold sont exportées dans une base PostgreSQL.

L'interface Adminer est accessible à l'adresse :

http://localhost:8080

Informations de connexion :

| Paramètre | Valeur |
|---|---|
| Système | PostgreSQL |
| Serveur | `postgres` |
| Utilisateur | `divvy` |
| Mot de passe | `divvy` |
| Base de données | `divvy` |

Les trois tables disponibles sont :

- `gold_station_period`
- `gold_monthly_overview`
- `gold_station_ranking`

## 8. Lancement du tableau de bord Streamlit

Le tableau de bord permet de consulter les principaux indicateurs et résultats de l'analyse.

Pour démarrer l'application, exécuter depuis la racine du projet :

```bash
docker compose --profile app up -d --build
```

Le tableau de bord est ensuite accessible à l'adresse :

http://localhost:8501

Il propose notamment :
- Des indicateurs clés sur les utilisateurs occasionnels.
- L'évolution mensuelle des trajets.
- Le classement des stations prioritaires.
- La répartition des trajets selon les types de véhicules.
- La comparaison des principales stations entre 2024 et 2025.
- Des filtres interactifs permettant de sélectionner les années étudiées.

Pour plus d'informations sur les KPI, consulter son README dédié dans le dossier `visualisation/README.md`.

## 9. Arrêt des services

Pour arrêter les services Docker :

```bash
docker compose down
```

Cette commande conserve les volumes Docker contenant les données de RustFS, PostgreSQL et les dépendances Spark.

**Attention :** ne pas utiliser `docker compose down -v` si l'on souhaite conserver les données générées pendant l'exécution du projet.

## 10. Structure du dépôt

```text
projet-dataviz-decouleur-dumur/
│
├── commun/
│   └── spark_utils.py
│
├── data/
│   └── raw/                         # Fichiers CSV téléchargés
│
├── scripts/
│   └── download_data.py             # Téléchargement des données Divvy
│
├── semantic/
│   ├── README.md
│   ├── ontologie-divvy.ttl
│   ├── graphe-divvy.ttl
│   └── requetes/
│       ├── 01_stations_occasionels.rq
│       ├── 02_periodes_prioritaires.rq
│       └── 03_repartition_vehicules.rq
│
├── visualisation/
│   ├── README.md
│   └── app/
│       ├── app.py
│       ├── Dockerfile
│       └── requirements.txt
│
├── preparation-donnees-bronze-silver-gold.ipynb
├── exploration-donnees.ipynb
├── docker-compose.yml
├── .gitignore
└── README.md
```

Le dossier `data/raw/` est créé automatiquement lors du téléchargement des données. Il n'est pas versionné dans Git.

## 11. Repartition du travail

Le projet a été réalisé en binôme. Nous avons globalement travaillé ensemble sur l'ensemble des questions et avons tous les deux participés aux différentes étapes du projet, de la préparation des données à la réalisation du tableau de bord.

Mon binôme ayant rencontré des problèmes techniques liés à Docker, j'ai pris en charge les opérations Git (commits et push) sur le dépôt GitHub.