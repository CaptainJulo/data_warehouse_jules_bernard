# Documentation - Etape 1 : Creation d'un pipeline DLT pour charger un CSV dans Snowflake

## 0) Prerequis obligatoires (avant tout le processus technique)

Avant de lancer les scripts SQL ou le pipeline Python, il faut preparer l'environnement local.

### 0.1 Outils a installer au prealable

Verifier que ces outils sont installes sur la machine:
- Python
- pip
- uv

### 0.2 Creer et activer l'environnement virtuel

Dans le terminal, a la racine du projet:

    uv venv

Activation de l'environnement:
- Windows (Git Bash):

      source .venv/Scripts/activate

- macOS / Linux:

      source .venv/bin/activate

Note:
si tu utilises PowerShell sous Windows, l'activation est generalement:

    .\.venv\Scripts\Activate.ps1

### 0.3 Installer les dependances Python

Une fois l'environnement active:

    uv pip install "dlt[snowflake]" ipykernel pandas "dlt[parquet]"

### 0.4 Configurer les credentials Snowflake dans secrets.toml

Avant d'executer les scripts et le pipeline, DLT doit connaitre les informations de connexion Snowflake.

Le fichier de configuration attendu est:
- dlt_code/.dlt/secrets.toml

Exemple de structure:

    [destination.snowflake.credentials]
    database = "movies"
    username = "extract_loader"
    password = "<MOT_DE_PASSE>"
    host = "<ACCOUNT_HOST>"
    warehouse = "dev_wh"
    role = "movies_dlt_role"

Bonnes pratiques:
- ne pas exposer le mot de passe en clair dans un depot partage,
- utiliser une valeur secrete (variable d'environnement ou gestionnaire de secrets) quand c'est possible,
- verifier la coherence entre secrets.toml et les objets crees dans Snowflake (database, warehouse, role, user).

### 0.5 Ordre logique avant execution

1. Installer Python/pip/uv.
2. Creer le venv avec uv venv.
3. Activer le venv.
4. Installer les dependances avec uv pip install.
5. Renseigner dlt_code/.dlt/secrets.toml.
6. Executer ensuite les scripts SQL de configuration Snowflake.
7. Lancer enfin le pipeline DLT Python.

## 1) Contexte et objectif

Dans cette premiere etape, l'objectif est de construire un pipeline ELT simple avec DLT (Data Load Tool) pour charger un fichier CSV local dans Snowflake.

    Le but metier est de verifier qu'une approche moderne et automatisee peut etre:
    - rapide a mettre en place,
    - simple a maintenir,
    - economique pour des clients avec un budget limite.

Cette etape sert de preuve de concept (POC): on ingere un fichier, on cree la table cible, puis on charge les donnees.

## 2) Le code utilise

    import dlt
    import pandas as pd
    from pathlib import Path
    import os


    # used for extracting data from source, in this case a local csv file
    @dlt.resource(write_disposition="replace")
    def load_csv_resource(file_path: str, **kwargs):
        df = pd.read_csv(file_path, **kwargs)
        yield df


    if __name__ == "__main__":
        # need to change to current working directory as this is where
        # dlt looks for .dlt and when using the play button in vscode
        # it will run from where you are in the terminal, not necessarily
        # where this script is resided
        working_directory = Path(__file__).resolve().parent
        project_root = working_directory.parent
        data_directory = project_root / "data"

        # if you are using files from .dlt,
        # the working directory should be the direct parent of .dlt folder
        os.chdir(working_directory)
        csv_path = data_directory / "NetflixOriginals.csv"
        data = load_csv_resource(csv_path, encoding="latin1")
        print(data)

        pipeline = dlt.pipeline(
            pipeline_name='movies',
            destination="snowflake",
            dataset_name='staging'
            )

        load_info = pipeline.run(data, table_name="netflix")

        # pretty print the information on data that was loaded
        print(load_info)

## 3) Creation d'un pipeline

### 3.1 Contexte et objectif

Dans cette seconde etape, l'objectif est de construire un pipeline ELT avec DLT (Data Load Tool) pour charger des donnees dans Snowflake (dans le dossier dlt_code).

Le but metier est de verifier qu'une approche moderne et automatisee peut etre:
- rapide a mettre en place,
- simple a maintenir,
- economique pour des clients avec un potentiel budget limite.

### 3.2 Le code utilise pour un fichier CSV

    import dlt
    import pandas as pd
    from pathlib import Path
    import os

    @dlt.resource(write_disposition="replace")
    def load_csv_resource(file_path: str, **kwargs):
        df = pd.read_csv(file_path, **kwargs)
        yield df

    if __name__ == "__main__":
        working_directory = Path(__file__).resolve().parent
        project_root = working_directory.parent
        data_directory = project_root / "data"
        os.chdir(working_directory)

        csv_path = data_directory / "NetflixOriginals.csv"
        data = load_csv_resource(csv_path, encoding="latin1")
        print(data)

        pipeline = dlt.pipeline(
            pipeline_name='movies',
            destination="snowflake",
            dataset_name='staging'
            )

        load_info = pipeline.run(data, table_name="netflix")
        print(load_info)

### 3.3 Explication bloc par bloc pour le code CSV

#### 3.3.1 Import des bibliotheques

- dlt: framework ELT qui gere l'orchestration du chargement (https://dlthub.com/docs/intro).
- pandas: lit facilement le CSV en DataFrame (https://pandas.pydata.org/docs/).
- pathlib: manipule les chemins de fichiers proprement (https://docs.python.org/3/library/pathlib.html).
- os: permet de changer le repertoire courant du script (https://docs.python.org/3/library/os.html).

#### 3.3.2 Definition de la ressource DLT

    @dlt.resource(write_disposition="replace")
    def load_csv_resource(file_path: str, **kwargs):
        df = pd.read_csv(file_path, **kwargs)
        yield df

Cette fonction represente la source de donnees.
- @dlt.resource: indique a DLT que cette fonction produit des donnees a charger.
- write_disposition="replace": la table cible sera remplacee a chaque execution.
- pd.read_csv(...): lit le fichier CSV.
- yield df: retourne le DataFrame a DLT pour le chargement.

En pratique, cette approche est utile pour les premiers tests ou les chargements complets.

#### 3.3.3 Construction des chemins et du contexte d'execution

    working_directory = Path(__file__).resolve().parent
    project_root = working_directory.parent
    data_directory = project_root / "data"
    os.chdir(working_directory)

Dans un premier temps, le script identifie son propre dossier. Ensuite, il retrouve le dossier racine du projet, puis il pointe vers le dossier data (ou se trouvent les fichiers CSV). Enfin, il force le repertoire courant pour que DLT trouve .dlt correctement.

#### 3.3.4 Lecture du CSV

    csv_path = data_directory / "NetflixOriginals.csv"
    data = load_csv_resource(csv_path, encoding="latin1")

- csv_path: chemin du fichier source.
- encoding="latin1": evite des erreurs d'encodage sur certains CSV.
- data: objet ressource qui sera donne au pipeline DLT.

#### 3.3.5 Creation du pipeline DLT

    pipeline = dlt.pipeline(
        pipeline_name='movies',
        destination="snowflake",
        dataset_name='staging'
        )

- pipeline_name: nom technique du pipeline.
- destination="snowflake": cible de chargement.
- dataset_name='staging': schema (ou zone) de destination dans Snowflake.

Ici, la logique est ELT:
- E (Extract): lecture du CSV.
- L (Load): chargement brut dans Snowflake.
- T (Transform): transformations faites ensuite dans Snowflake si besoin.

#### 3.3.6 Execution du chargement

    load_info = pipeline.run(data, table_name="netflix")
    print(load_info)

- pipeline.run(...): lance le chargement vers Snowflake.
- table_name="netflix": nom de la table creee/alimentee.
- load_info: resume technique (lignes chargees, statut, details).

### 3.4 Le code utilise pour une API (TMDB)

Le fichier [dlt_code/load_api.py](dlt_code/load_api.py) permet de charger des donnees depuis l'API TMDB vers Snowflake.

    import os
    from pathlib import Path

    import dlt
    import requests

    @dlt.resource(name="tmdb_trending_movies", write_disposition="replace")
    def tmdb_trending_movies(api_key: str, pages: int = 1):
        base_url = "https://api.themoviedb.org/3"
        endpoint = "/trending/movie/day"

        for page in range(1, pages + 1):
            r = requests.get(
                f"{base_url}{endpoint}",
                params={"api_key": api_key, "page": page},
                timeout=60
            )
            r.raise_for_status()
            payload = r.json()

            # TMDB renvoie une liste de films dans "results"
            yield payload.get("results", [])

    if __name__ == "__main__":
        # Important pour que DLT trouve le dossier .dlt
        working_directory = Path(__file__).resolve().parent
        os.chdir(working_directory)

        # Lit le secret depuis .dlt/secrets.toml
        api_key = dlt.secrets["sources.tmdb.api_key"]

        pipeline = dlt.pipeline(
            pipeline_name="movies_tmdb",
            destination="snowflake",
            dataset_name="staging"
        )

        data = tmdb_trending_movies(api_key=api_key, pages=3)
        load_info = pipeline.run(data, table_name="tmdb_trending_movies")
        print(load_info)

### 3.5 Explication bloc par bloc pour le code API

#### 3.5.1 Import des bibliotheques

- dlt: orchestration ELT vers Snowflake.
- requests: appels HTTP vers l'API TMDB.
- pathlib et os: gestion des chemins et du repertoire de travail.

Note pratique:
si requests n'est pas deja disponible, l'ajouter avec:

    uv pip install requests

#### 3.5.2 Definition de la ressource API DLT

    @dlt.resource(name="tmdb_trending_movies", write_disposition="replace")
    def tmdb_trending_movies(api_key: str, pages: int = 1):

- name="tmdb_trending_movies": nom explicite de la ressource.
- write_disposition="replace": recharge complet a chaque execution.
- api_key et pages: parametres pour controler l'appel API.

#### 3.5.3 Appel de l'API et pagination

    for page in range(1, pages + 1):
        r = requests.get(...)
        r.raise_for_status()
        payload = r.json()
        yield payload.get("results", [])

- la boucle gere la pagination TMDB.
- r.raise_for_status() force une erreur claire si l'API repond en echec.
- payload.get("results", []) recupere la liste des films.
- yield envoie les enregistrements a DLT pour le chargement.

#### 3.5.4 Gestion du repertoire de travail

    working_directory = Path(__file__).resolve().parent
    os.chdir(working_directory)

Comme pour le CSV, cette etape permet a DLT de retrouver correctement le dossier .dlt.

#### 3.5.5 Lecture du secret API dans secrets.toml

    api_key = dlt.secrets["sources.tmdb.api_key"]

La cle API TMDB est lue depuis dlt_code/.dlt/secrets.toml.

Exemple de structure minimale:

    [sources.tmdb]
    api_key = "<TMDB_API_KEY>"

#### 3.5.6 Creation du pipeline pour la source API

    pipeline = dlt.pipeline(
        pipeline_name="movies_tmdb",
        destination="snowflake",
        dataset_name="staging"
    )

- pipeline_name="movies_tmdb": pipeline dedie a la source API.
- destination="snowflake": cible de chargement.
- dataset_name="staging": schema de destination.

#### 3.5.7 Execution du chargement API

    data = tmdb_trending_movies(api_key=api_key, pages=3)
    load_info = pipeline.run(data, table_name="tmdb_trending_movies")
    print(load_info)

- pages=3: charge les 3 premieres pages TMDB pour un test.
- table_name="tmdb_trending_movies": table cible Snowflake.
- load_info: statut et details techniques du chargement.

#### 3.5.8 Ce qui change entre CSV et API

- CSV: source locale, schema souvent stable.
- API: source externe, dependance reseau, pagination, et evolution potentielle du payload.

Conclusion pratique:
les deux patterns reutilisent la meme structure DLT, ce qui facilite la maintenance et l'extension a d'autres sources.

## 4) Resultat attendu a cette etape

Si tout est configure correctement (acces Snowflake + config DLT), le script:
- lit le fichier CSV local,
- cree/remplace la table netflix dans le dataset staging,
- charge les donnees,
- affiche un retour d'execution.

## 5) Pourquoi cette etape est deja interessante pour une approche low cost

Meme sur ce cas simple, on voit deja des avantages:
- peu de code pour charger un fichier vers Snowflake,
- demarrage rapide pour un POC,
- pattern reutilisable pour d'autres fichiers,
- base solide pour automatiser ensuite (taches planifiees, plusieurs sources, monitoring).

En comparaison d'un chargement classique manuel, on gagne surtout en repetabilite et en capacite d'automatisation, ce qui reduit les couts operationnels sur la duree.

## 6) Limites a garder en tete

- write_disposition="replace" efface et recharge toute la table.
- pour de gros volumes, il faudra passer a une strategie incrementale.
- la qualite de donnees n'est pas encore controlee dans ce script (a ajouter dans les prochaines etapes).

## 7) Etape suivante : configuration Snowflake

Avant d'executer le pipeline DLT, il faut preparer l'environnement Snowflake avec 2 scripts SQL, dans cet ordre:
- 1) setup_database.sql
- 2) setup_user_role.sql

L'objectif est simple:
- creer l'espace de travail cible (base + schema),
- creer les roles et l'utilisateur technique,
- attribuer les droits minimums pour charger et lire les donnees.

### 7.1 Configuration de la base de donnees (setup_database.sql)

Script utilise:

    USE ROLE sysadmin;

    -- setup database and the staging layer
    CREATE DATABASE IF NOT EXISTS movies;

    -- staging layer is a landing zone where data is loaded
    CREATE SCHEMA IF NOT EXISTS movies.staging;

Explication simple:
- USE ROLE sysadmin: on prend un role d'administration adapte a la creation des objets techniques.
- CREATE DATABASE IF NOT EXISTS movies: cree la base movies si elle n'existe pas deja.
- CREATE SCHEMA IF NOT EXISTS movies.staging: cree un schema staging dans cette base.

Pourquoi c'est important:
- le schema staging sert de zone d'atterrissage pour les donnees chargees par DLT,
- le IF NOT EXISTS rend le script rejouable sans erreur bloquante si l'objet existe deja.

### 7.2 Configuration des roles et des droits (setup_user_role.sql)

Le script fait 3 choses: creation, attribution des privileges, controles.

#### a) Creation des roles et de l'utilisateur

    USE ROLE USERADMIN;

    CREATE ROLE IF NOT EXISTS movies_dlt_role;
    CREATE ROLE IF NOT EXISTS movies_reader;

    CREATE USER IF NOT EXISTS extract_loader
        PASSWORD = '...'
        DEFAULT_ROLE = movies_dlt_role
        DEFAULT_WAREHOUSE = dev_wh;

    GRANT ROLE movies_dlt_role TO USER extract_loader;

Explication:
- movies_dlt_role: role technique pour charger les donnees.
- movies_reader: role lecture seule pour consultation.
- extract_loader: utilisateur de service utilise par le pipeline DLT.

Bonne pratique:
- garder le mot de passe hors du versioning (secret manager, variables d'environnement, fichier non committe).

#### b) Attribution des privileges

    USE ROLE SECURITYADMIN;

    -- dlt loader role
    GRANT USAGE ON WAREHOUSE dev_wh TO ROLE movies_dlt_role;
    GRANT USAGE ON DATABASE movies TO ROLE movies_dlt_role;
    GRANT USAGE ON SCHEMA movies.staging TO ROLE movies_dlt_role;

    GRANT CREATE TABLE ON SCHEMA movies.staging TO ROLE movies_dlt_role;
    GRANT INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA movies.staging TO ROLE movies_dlt_role;
    GRANT INSERT, UPDATE, DELETE ON FUTURE TABLES IN SCHEMA movies.staging TO ROLE movies_dlt_role;

    -- reader role
    GRANT USAGE ON WAREHOUSE dev_wh TO ROLE movies_reader;
    GRANT USAGE ON DATABASE movies TO ROLE movies_reader;
    GRANT USAGE ON SCHEMA movies.staging TO ROLE movies_reader;

    GRANT SELECT ON ALL TABLES IN SCHEMA movies.staging TO ROLE movies_reader;
    GRANT SELECT ON FUTURE TABLES IN SCHEMA movies.staging TO ROLE movies_reader;

Explication:
- movies_dlt_role recoit les droits de chargement (USAGE + CREATE TABLE + INSERT/UPDATE/DELETE).
- movies_reader recoit les droits de lecture (USAGE + SELECT).
- les privileges ALL TABLES couvrent les tables deja existantes.
- les privileges FUTURE TABLES couvrent automatiquement les nouvelles tables creees ensuite.

#### c) Verification des droits

Le script se termine par des SHOW GRANTS pour verifier rapidement:
- les droits sur le schema,
- les droits futurs,
- les droits des roles,
- les droits des utilisateurs.

Cette verification est importante pour eviter les erreurs de permission au moment du lancement DLT.

## 8) Ordre d'execution recommande

1. Executer setup_database.sql.
2. Executer setup_user_role.sql.
3. Verifier les SHOW GRANTS.
4. Ensuite seulement, lancer le script Python DLT.

### 8.1 Options pratiques de chargement (date fixe, veille, merge)

Selon le besoin metier, on peut choisir entre plusieurs options de chargement:

Option A - Charger une date fixe (exemple de demonstration)
- utiliser le script dlt_code/load_csv_date.py,
- la date est fixee a 2026-03-13,
- usage: utile pour rejouer un cas de test controle.

Option B - Charger automatiquement la veille (J-1)
- utiliser le script dlt_code/load_csv_date_jminus1.py,
- la date cible est calculee automatiquement avec current_date - 1 jour,
- usage: ideal pour une automatisation quotidienne.

Option C - Faire un merge propre vers une table metier
- lancer worksheets_snowflake/merge_test_dlt.sql apres le chargement DLT,
- principe: update si la cle existe, insert sinon,
- benefice: evite les doublons et consolide une table cible stable (movies.mart).

Ordre type pour ce cas:
1. setup_database.sql
2. setup_user_role.sql
3. load_csv_date.py ou load_csv_date_jminus1.py
4. merge_test_dlt.sql

### 8.2 Options delta avec DLT

Le terme delta signifie: ne charger que ce qui est nouveau ou modifie depuis le precedent run.

Trois strategies courantes:

1) replace
- remplace toute la table a chaque execution,
- simple pour un POC,
- moins adapte aux gros volumes.

2) append
- ajoute uniquement les nouvelles lignes,
- utile si les donnees existantes ne changent pas,
- attention au risque de doublons si la source renvoie des lignes deja chargees.

3) merge (upsert)
- met a jour les lignes existantes et insere les nouvelles,
- necessite une cle metier fiable (ex: ID),
- meilleure option pour gerer les updates.

Dans ce projet, le pattern delta retenu est:
- filtrage par date (fixe ou veille) en staging,
- puis merge SQL vers la table cible en schema mart.

Ce pattern est concret, economique et facile a expliquer a un client: on ne recharge pas tout, on consolide seulement le perimetre utile.

## 9) Lien avec le script Python DLT

Cette configuration alimente directement le script Python:
- destination="snowflake" pointe vers Snowflake,
- dataset_name='staging' doit correspondre au schema movies.staging,
- l'utilisateur technique doit avoir les droits de creation/ecriture sur ce schema.

Sans cette configuration, le pipeline peut echouer avec des erreurs de droits ou d'objets introuvables.

## 10) Conclusion technique

Le processus technique est maintenant complet:
- preparation de l'environnement Python,
- configuration des credentials DLT,
- configuration Snowflake (database, schema, roles, privileges),
- execution du pipeline ELT pour charger le CSV.

## 11) Avantages de cette methode par rapport a un chargement classique Snowflake

L'objectif ici est d'evaluer si la solution est concretement interessante pour des clients avec budget limite.

### 11.1 Comparaison simple DLT vs chargement classique

Approche DLT:
- peu de code Python pour industrialiser un chargement,
- configuration centralisee (pipeline + credentials),
- execution reproductible (moins d'operations manuelles),
- bonne base pour automatiser ensuite (planification, extension multi-fichiers, supervision).

Approche classique Snowflake (scripts SQL/COPY INTO manuels):
- tres pertinente pour des besoins ponctuels ou tres simples,
- plus de manipulation manuelle au fil du temps,
- suivi d'execution souvent a construire soi-meme,
- maintenance qui peut augmenter quand les sources se multiplient.

En pratique:
DLT est souvent plus interessant des qu'on veut repeter les chargements regulierement, standardiser la methode, et limiter les couts operationnels de maintenance.

### 11.2 Avantage cle: la tracabilite native des chargements

Tu as observe des tables techniques creees pour le suivi:
- DLT_LOADS
- DLT_PIPELINE_STATE
- _DLT_VERSION

Ces tables apportent une vraie valeur pour l'exploitation:
- historique des chargements,
- etat du pipeline,
- versionnement du schema et du moteur,
- point d'appui pour audit, debug et support.

Lecture metier de ces tables:
- DLT_LOADS: permet de savoir quand un load a ete insere, avec quel identifiant, et son statut.
- DLT_PIPELINE_STATE: expose l'etat courant du pipeline, sa version et son empreinte de version.
- _DLT_VERSION: conserve des informations de version de schema/pipeline pour suivre les evolutions.

### 11.3 A propos du moment de creation de ces tables

Dans la plupart des cas, ces tables sont initialisees par DLT lors de la premiere execution du pipeline sur la destination.

Si on veut le confirmer precisement dans Snowflake, on peut verifier:
- les premieres dates presentes dans INSERTED_AT / CREATED_AT,
- l'historique des objets via les vues metadata Snowflake.

Exemples de controles utiles:

    SELECT *
    FROM staging.DLT_LOADS
    ORDER BY INSERTED_AT DESC;

    SELECT *
    FROM staging.DLT_PIPELINE_STATE
    ORDER BY CREATED_AT DESC;

    SELECT *
    FROM staging._DLT_VERSION
    ORDER BY INSERTED_AT DESC;

### 11.4 Pourquoi c'est pertinent pour des clients a budget contraint

1. Cout d'entree faible: mise en place rapide avec peu de code.
2. Automatisation progressive: on peut commencer simple, puis industrialiser sans tout refaire.
3. Moins de risque operationnel: droits et processus standardises.
4. Meilleure maintenabilite: observabilite native grace aux tables DLT.
5. Valeur long terme: reduction des taches manuelles repetitives.

### 11.5 Recommandation concrete

Pour un client qui veut charger des CSV vers Snowflake sans equipe data engineering importante:
- DLT + Snowflake est une option credible et economique,
- surtout si le besoin depasse un import ponctuel et vise une automatisation recurrente,
- avec un gain notable sur la tracabilite et le support en exploitation.
