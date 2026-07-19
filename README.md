# ClouDIT

Systeme distribue de calcul intensif sur infrastructure multi-GPU, avec interface web,
dans un contexte academique : le Dakar Institute of Technology (DIT).

<<<<<<< HEAD
ClouDIT permet a des utilisateurs d'ecrire ou de televerser leur propre code Python (et
leurs fichiers), puis de l'executer dans un conteneur isole sur le GPU (un NVIDIA Jetson
Thor aujourd'hui). Le resultat (sortie du script) est renvoye a l'utilisateur, avec un
suivi en temps reel. La plateforme est concue des le depart pour passer d'un seul GPU a
plusieurs GPU (voire plusieurs noeuds) sans reecriture, grace a une architecture
hexagonale stricte. L'interface reprend la charte graphique du DIT (React + TypeScript +
Tailwind, theme clair/sombre, barre laterale a deux niveaux).
=======
ClouDIT permet a des utilisateurs de televerser leur propre script Python (et leurs
fichiers) via une interface web, puis de l'executer dans un conteneur isole sur le GPU
(un NVIDIA Jetson Thor aujourd'hui). Le resultat (sortie du script) est renvoye a
l'utilisateur, avec un suivi en temps reel. La plateforme est concue des le depart pour
passer d'un seul GPU a plusieurs GPU (voire plusieurs noeuds) sans reecriture, grace a
une architecture hexagonale stricte. L'interface reprend la charte graphique du DIT
(React + TypeScript + Tailwind, theme clair/sombre, barre laterale a deux niveaux).
>>>>>>> 17b8227d94b4b57a0d88aee5551e52dc6f3da33a

---

## 1. Principes d'architecture

- **Architecture hexagonale (ports et adaptateurs)** : le coeur metier (domaine) ne
  depend d'aucune technologie. Il declare des interfaces (ports) ; les technologies
  concretes (PostgreSQL, Redpanda, MinIO, Docker, NVML, JWT) sont des adaptateurs.
- **Injection de dependances** : un unique composition root decide quelle
  implementation branche quel port. On change de strategie par configuration.
- **Isolation des services** : chaque responsabilite est un conteneur distinct ; le
  plan de controle (API, frontend) est separe du plan de calcul (worker) et des donnees.
<<<<<<< HEAD
- **Securite** : jetons JWT, mots de passe haches (bcrypt), RBAC, quotas, validation des
  entrees, CORS restreint, execution du code utilisateur en bac a sable, et acces aux
  fichiers strictement scope par utilisateur (anti-traversee de repertoire).
=======
- **Securite** : jetons JWT, mots de passe haches (bcrypt), RBAC, quotas, validation
  des entrees, CORS restreint, et surtout execution du code utilisateur en bac a sable.
>>>>>>> 17b8227d94b4b57a0d88aee5551e52dc6f3da33a

### Extensibilite 1 GPU vers N GPU

Un job n'exprime qu'un besoin (`ResourceRequest`). L'ordonnanceur (`SchedulerPort`)
l'apparie avec les GPU disponibles, et la file (Redpanda) repartit les jobs. Passer a
plusieurs GPU = changer la configuration et lancer plus de workers ; le coeur ne bouge pas.

---

## 2. Vue d'ensemble

```
<<<<<<< HEAD
   Navigateur (React/TS)
       |  HTTP + WebSocket (une seule origine via nginx)
       v
 +-------------+     REST /api                 +------------------------+
=======
   Navigateur
       |  HTTP + WebSocket (une seule origine via nginx)
       v
 +-------------+     REST /api (multipart)     +------------------------+
>>>>>>> 17b8227d94b4b57a0d88aee5551e52dc6f3da33a
 |  frontend   | ----------------------------> |   backend (API Flask)  |
 | React + TS  | <---------------------------- |   + Socket.IO          |
 +-------------+     evenements job:update     +-----------+------------+
                                                           | depose (jobs.submitted)
                                                           v
                                                +--------------------+
                                                |  Redpanda (bus)    |
                                                +---------+----------+
                                                          | consomme
                                                          v
                              +-----------------------------------------------+
                              |  worker : place le job (SchedulerPort), puis  |
                              |  lance un CONTENEUR ISOLE (Docker) par job     |
                              +-----------------------+-----------------------+
<<<<<<< HEAD
                                                      | code + datasets (MinIO)
=======
                                                      | code + fichiers (MinIO)
>>>>>>> 17b8227d94b4b57a0d88aee5551e52dc6f3da33a
                                                      | etat des jobs (PostgreSQL)
                                                      v
                                  +--------------------------------------+
                                  |   PostgreSQL          MinIO          |
                                  +--------------------------------------+
```

| Service        | Role                                                              |
|----------------|------------------------------------------------------------------|
| `frontend`     | Interface React/TS servie par nginx ; proxifie `/api`, `/socket.io`. |
<<<<<<< HEAD
| `backend`      | API REST (jobs, workspace) + Socket.IO (plan de controle).       |
=======
| `backend`      | API REST (upload multipart) + Socket.IO (plan de controle).      |
>>>>>>> 17b8227d94b4b57a0d88aee5551e52dc6f3da33a
| `worker`       | Consomme la file, place le job, lance un conteneur isole par job. |
| `bootstrap`    | Init one-shot : schema SQL, buckets, topics, admin.              |
| `sandbox-image`| Construit l'image du bac a sable, puis s'arrete.                 |
| `postgres`     | Utilisateurs et cycle de vie des jobs (source de verite).        |
| `redpanda`     | Bus d'evenements + file de jobs (compatible Kafka).              |
<<<<<<< HEAD
| `minio`        | Stockage du code, des datasets et des resultats (compatible S3). |
=======
| `minio`        | Stockage du code, des fichiers et des resultats (compatible S3). |
>>>>>>> 17b8227d94b4b57a0d88aee5551e52dc6f3da33a
| monitoring     | prometheus, grafana, node-exporter, dcgm-exporter (profil optionnel). |

---

## 3. Arborescence du projet

```
GPU/
├── backend/                      Image unique : api, worker, bootstrap
│   ├── domain/                   COEUR METIER (aucune dependance technique)
│   │   ├── entities/             ComputeJob, User, GpuDevice
│   │   ├── value_objects/        ResourceRequest, Placement, JobSpec, JobStatus, Role
│   │   ├── ports/                Interfaces (repositories, scheduler, registry, code_executor...)
<<<<<<< HEAD
│   │   ├── services/             JobPolicy, workspace_path (validation anti-traversee)
│   │   ├── events.py / errors.py
│   ├── application/use_cases/    SubmitJob, ListJobs, CancelJob, Login, Register, WorkspaceService...
│   ├── infrastructure/           ADAPTATEURS (implementent les ports)
│   │   ├── persistence/          PostgreSQL     ├── messaging/   Redpanda
│   │   ├── gpu/                  NVML + simule, schedulers single_node / cluster
│   │   ├── storage/              MinIO          ├── security/    bcrypt, JWT
│   │   └── sandbox/              Executeur Docker isole (un conteneur par job)
│   ├── interface/                controllers (auth, jobs, gpus, workspace, health), dtos, http
│   ├── composition/              config, container (DI), app_factory, socketio_bridge
│   ├── entrypoints/              api.py, worker.py, bootstrap.py
│   ├── requirements.txt          └── Dockerfile
├── frontend/                     Application React + TypeScript (Vite + Tailwind) + nginx
│   ├── src/
│   │   ├── lib/                  api, socket, types, format, workspaceApi
│   │   ├── context/              ThemeContext, AuthContext, ViewContext
│   │   ├── components/           AppShell, UploadPanel, GpuCard, PasswordField...
│   │   │   └── code/             CodeEditor (Prism), NotebookView, FileExplorer
│   │   └── pages/                Auth, Dashboard, CodeWorkspace, JobDetail
│   ├── nginx.conf                └── Dockerfile
=======
│   │   ├── services/             JobPolicy (regles metier pures)
│   │   ├── events.py             Vocabulaire des evenements et topics
│   │   └── errors.py             Erreurs metier
│   ├── application/use_cases/    SubmitJob, ListJobs, CancelJob, Login, Register...
│   ├── infrastructure/           ADAPTATEURS (implementent les ports)
│   │   ├── persistence/          PostgreSQL (users, jobs)
│   │   ├── messaging/            Redpanda (publisher, queue, consumer)
│   │   ├── gpu/                  NVML + simule ; schedulers single_node / cluster
│   │   ├── storage/              MinIO
│   │   ├── security/             bcrypt, JWT
│   │   └── sandbox/              Executeur Docker isole (un conteneur par job)
│   ├── interface/                COUCHE WEB (controllers, dtos, http/auth+errors)
│   ├── composition/              COMPOSITION ROOT (config, container, app_factory, socketio_bridge)
│   ├── entrypoints/              api.py, worker.py, bootstrap.py
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/                     Application React + TypeScript (Vite + Tailwind) + nginx
│   ├── ref/                      Template de reference (charte DIT) - conserve
│   ├── src/
│   │   ├── lib/                  client axios, socket.io, types, utils (cn)
│   │   ├── context/              ThemeContext (clair/sombre) + AuthContext
│   │   ├── components/           AppShell (sidebar), UploadPanel, GpuCard, ThemeToggle...
│   │   └── pages/                Auth (panneau glissant), Dashboard, JobDetail
│   ├── nginx.conf
│   └── Dockerfile
>>>>>>> 17b8227d94b4b57a0d88aee5551e52dc6f3da33a
├── sandbox/Dockerfile            Image du bac a sable (dependances preinstallees)
├── monitoring/prometheus.yml
├── docker-compose.yml
├── .env / .env.example
└── README.md
```

---

## 4. Prerequis

- Docker et Docker Compose v2 (`docker compose version`).
<<<<<<< HEAD
- Le worker accede au demon Docker (socket monte automatiquement) pour creer un
  conteneur isole par job.
- Developpement local hors conteneur (optionnel) : Python 3.11+ et Node 20+.
- GPU reel : hote NVIDIA (Jetson Thor) avec le NVIDIA Container Toolkit.
=======
- Le worker a besoin d'acceder au demon Docker (le socket est monte automatiquement
  par `docker-compose.yml`) pour creer un conteneur isole par job.
- Pour le developpement local hors conteneur (optionnel) : Python 3.11+ et Node 20+.
- Pour l'execution sur GPU reel : un hote NVIDIA (Jetson Thor) avec le NVIDIA
  Container Toolkit.
>>>>>>> 17b8227d94b4b57a0d88aee5551e52dc6f3da33a

---

## 5. Demarrage rapide

```bash
cd GPU
<<<<<<< HEAD
cp .env.example .env          # optionnel : un .env de dev est deja fourni
docker compose up -d --build
docker compose logs -f bootstrap
# Ouvrir : http://localhost
=======

# (Optionnel) partir du modele d'environnement ; un .env de dev est deja fourni.
cp .env.example .env

# Construire et lancer toute la plateforme.
docker compose up -d --build

# Suivre l'initialisation (bootstrap et sandbox-image se terminent seuls).
docker compose logs -f bootstrap

# Ouvrir l'interface : http://localhost
>>>>>>> 17b8227d94b4b57a0d88aee5551e52dc6f3da33a
```

### Comptes et acces par defaut

| Element                 | Valeur                    |
|-------------------------|---------------------------|
| Interface web           | http://localhost          |
| API                     | http://localhost:5000/api |
| Admin (email)           | `admin@cloudit.dit`       |
| Admin (mot de passe)    | `admin12345`              |
| Console MinIO           | http://localhost:9001     |
| Grafana (si monitoring) | http://localhost:3000     |

<<<<<<< HEAD
> Valeurs de developpement. En production : changez `JWT_SECRET`, les mots de passe et
> les cles MinIO dans `.env`.

---

## 6. Interface (sections)

La barre laterale donne acces a une section a la fois :

- **Nouveau calcul** : televersement rapide (glisser-deposer) d'un script `.py` ou d'un
  notebook `.ipynb` et de ses fichiers, puis execution.
- **Code** : un espace de travail persistant facon Jupyter. Un repertoire par
  utilisateur (code + datasets), un editeur avec coloration syntaxique (Prism), l'edition
  de notebooks `.ipynb` par cellules, l'upload/telechargement de fichiers, et l'execution
  sur le GPU avec la sortie affichee en direct.
- **Tableau de bord** : etat des GPU et liste des executions.
- **Mes executions** : historique des jobs (statut, duree, dates jj/mm/aaaa).
- **GPU** : detail de l'inventaire GPU.
=======
On peut aussi creer un compte depuis la page d'inscription (panneau glissant).

> Valeurs de developpement. En production : changez `JWT_SECRET`, les mots de passe
> et les cles MinIO dans `.env`.

---

## 6. Variables d'environnement principales

| Variable                    | Role                                                        | Defaut          |
|-----------------------------|-------------------------------------------------------------|-----------------|
| `NODE_ID`                   | Identifiant logique du noeud de calcul                      | `thor-01`       |
| `GPU_REGISTRY_MODE`         | Inventaire GPU : `auto`, `nvml`, `simulated`                | `simulated`     |
| `GPU_SIMULATED_COUNT`       | Nombre de GPU simules (pour demontrer le multi-GPU)         | `1`             |
| `SCHEDULER_STRATEGY`        | Ordonnanceur : `single_node` ou `cluster`                   | `single_node`   |
| `MAX_ACTIVE_JOBS_PER_USER`  | Quota de jobs actifs par utilisateur                        | `5`             |
| `MAX_UPLOAD_MB`             | Taille max des televersements                               | `100`           |
| `JWT_SECRET`                | Cle de signature des jetons (a changer en prod)             | dev             |
| `SANDBOX_IMAGE`             | Image d'execution du code utilisateur                       | `cloudit-sandbox:latest` |
| `SANDBOX_NETWORK`           | Reseau du conteneur (`none`, ou `bridge` pour pip)          | `none`          |
| `SANDBOX_PIP_INSTALL`       | Installer un requirements.txt fourni                        | `false`         |
| `SANDBOX_MEMORY_MB`         | Limite memoire du bac a sable (Mo)                          | `1024`          |
| `SANDBOX_GPU`               | Donner acces au GPU au code (true sur le Jetson)            | `false`         |

Liste complete et commentee dans `.env` / `.env.example`.
>>>>>>> 17b8227d94b4b57a0d88aee5551e52dc6f3da33a

---

## 7. API REST

<<<<<<< HEAD
Les routes `/api/jobs`, `/api/gpus` et `/api/workspace` exigent `Authorization: Bearer <jeton>`.

| Methode | Route                        | Description                                    |
|---------|------------------------------|------------------------------------------------|
| POST    | `/api/auth/register`         | Inscription                                    |
| POST    | `/api/auth/login`            | Connexion (jeton JWT)                          |
| GET     | `/api/gpus`                  | Etat temps reel des GPU                        |
| POST    | `/api/jobs`                  | Soumettre un job (multipart : script + fichiers) |
| GET     | `/api/jobs` / `/api/jobs/<id>` | Lister / detailler ses jobs                  |
| POST    | `/api/jobs/<id>/cancel`      | Annuler un job                                 |
| GET     | `/api/workspace/files`       | Lister les fichiers de l'espace de travail     |
| GET/PUT | `/api/workspace/file`        | Lire / ecrire un fichier (texte)               |
| POST    | `/api/workspace/upload`      | Televerser des fichiers (multipart)            |
| DELETE  | `/api/workspace/file`        | Supprimer un fichier                           |
| GET     | `/api/workspace/download`    | Telecharger un fichier                         |
| POST    | `/api/workspace/run`         | Executer l'espace de travail (snapshot + job)  |

Le canal Socket.IO (authentifie par le meme jeton) emet `job:update` a chaque transition,
uniquement a la room de l'utilisateur proprietaire.
=======
Les routes `/api/jobs` et `/api/gpus` exigent `Authorization: Bearer <jeton>`.

| Methode | Route                     | Description                                       |
|---------|---------------------------|---------------------------------------------------|
| GET     | `/api/health`             | Sonde de sante (publique)                         |
| POST    | `/api/auth/register`      | Inscription                                       |
| POST    | `/api/auth/login`         | Connexion, retourne un jeton JWT                  |
| GET     | `/api/auth/me`            | Profil de l'utilisateur connecte                  |
| GET     | `/api/gpus`               | Etat temps reel des GPU                            |
| POST    | `/api/jobs`               | Soumettre un job (multipart : script + fichiers)  |
| GET     | `/api/jobs`               | Lister ses jobs (tous, si admin)                  |
| GET     | `/api/jobs/<id>`          | Detail d'un job (resultat inclus)                 |
| POST    | `/api/jobs/<id>/cancel`   | Annuler un job                                     |

Exemple de soumission (multipart/form-data) :

```
POST /api/jobs
Content-Type: multipart/form-data

files=<main.py>        # script principal (obligatoire)
files=<data.csv>       # fichiers additionnels (optionnels)
entrypoint=main.py     # fichier a executer
gpu_count=1
max_runtime_seconds=600
```

La reponse est le job cree (statut `queued`). Le resultat (sortie du script) se
consulte via `GET /api/jobs/<id>` ou en direct via Socket.IO.

### Temps reel (Socket.IO)

Le client se connecte en fournissant le jeton JWT (`auth: { token }`). Le serveur le
range dans une room propre a son utilisateur (il ne recoit que ses propres evenements)
et emet `job:update` a chaque transition (planifie, en cours, progression, termine...).
>>>>>>> 17b8227d94b4b57a0d88aee5551e52dc6f3da33a

---

## 8. Cycle de vie d'une execution

<<<<<<< HEAD
1. L'utilisateur soumet du code (section Nouveau calcul ou Code -> Executer).
2. Les fichiers sont stockes dans MinIO ; un job est cree (`queued`) et depose dans la
   file `jobs.submitted`. Depuis la section Code, l'espace de travail est d'abord copie
   (snapshot) vers un prefixe de job ephemere.
3. Un `worker` consomme le job, demande un placement GPU (`scheduled`), telecharge le
   workspace puis passe en `running`.
4. Le worker lance un CONTENEUR ISOLE dedie (bac a sable) qui execute le script (ou le
   notebook via nbconvert) ; stdout, stderr et code de sortie sont captures.
5. Le job se termine en `succeeded` (code 0) ou `failed`. Le resultat s'affiche dans
   l'interface. L'annulation arrete le conteneur.
=======
1. L'utilisateur televerse son script Python et ses fichiers via le panneau a droite du
   tableau de bord (`POST /api/jobs`, multipart).
2. L'API stocke les fichiers sous un prefixe workspace unique dans MinIO, cree le job
   (`queued`) et le depose dans la file `jobs.submitted`.
3. Un `worker` consomme le job, demande un placement GPU (`scheduled`), telecharge le
   workspace puis passe en `running`.
4. Le worker lance un CONTENEUR ISOLE dedie (bac a sable) qui execute le script ;
   stdout, stderr et code de sortie sont captures.
5. Le job se termine en `succeeded` (code 0) ou `failed` (code non nul, delai depasse,
   erreur). Le resultat s'affiche dans l'interface. L'annulation arrete le conteneur.
6. Chaque etape est ecrite en base (source de verite) et diffusee en temps reel.
>>>>>>> 17b8227d94b4b57a0d88aee5551e52dc6f3da33a

### Gestion des dependances

On ne peut pas preinstaller tous les paquets. Strategie en trois couches :

<<<<<<< HEAD
1. **Image de base curatee** (`SANDBOX_IMAGE`, voir `sandbox/Dockerfile`) : numpy, pandas,
   scipy, scikit-learn, matplotlib, seaborn, requests, nbconvert. Couvre la majorite des
   scripts, sans reseau ni installation.
2. **requirements.txt optionnel** : si joint et si `SANDBOX_PIP_INSTALL=true` (avec
   `SANDBOX_NETWORK=bridge`), il est installe avant l'execution.
3. **Image configurable** : `SANDBOX_IMAGE` permet de fournir une image plus riche ou
   CUDA/PyTorch (Jetson) sans modifier le code.
=======
1. **Image de base curatee** (`SANDBOX_IMAGE`, voir `sandbox/Dockerfile`) : embarque la
   pile scientifique courante (numpy, pandas, scipy, scikit-learn, matplotlib,
   requests). Couvre la majorite des scripts, sans reseau ni installation.
2. **requirements.txt optionnel** : si joint et si `SANDBOX_PIP_INSTALL=true` (avec
   `SANDBOX_NETWORK=bridge`), il est installe dans le conteneur avant l'execution.
3. **Image configurable** : `SANDBOX_IMAGE` permet de fournir une image plus riche ou
   CUDA/PyTorch (sur le Jetson) sans modifier le code.
>>>>>>> 17b8227d94b4b57a0d88aee5551e52dc6f3da33a

---

## 9. Passage de 1 GPU a N GPU

<<<<<<< HEAD
1. **Demonstration sans materiel** : `GPU_SIMULATED_COUNT=4` et `MAX_GPU_PER_JOB=4`.
2. **Plusieurs GPU physiques** : `docker compose up -d --scale worker=4` (un worker par
   GPU ; Redpanda repartit les jobs).
3. **Cluster multi-noeud** : `SCHEDULER_STRATEGY=cluster`. Le coeur metier reste inchange.
=======
1. **Demonstration sans materiel** : `GPU_SIMULATED_COUNT=4` et `MAX_GPU_PER_JOB=4`
   dans `.env`. L'inventaire expose 4 GPU et l'ordonnanceur repartit les jobs.
2. **Plusieurs GPU physiques** : lancer un worker par GPU
   (`docker compose up -d --scale worker=4`). Les workers forment un groupe de
   consommateurs Redpanda ; les jobs sont repartis automatiquement.
3. **Cluster multi-noeud** : `SCHEDULER_STRATEGY=cluster`. Le `ClusterScheduler` place
   chaque job sur le noeud le moins charge capable de fournir les GPU demandes. Le coeur
   metier reste inchange : seule la configuration bascule.
>>>>>>> 17b8227d94b4b57a0d88aee5551e52dc6f3da33a

---

## 10. Securite et isolation

<<<<<<< HEAD
- **Authentification** : jetons JWT signes cote serveur ; le meme jeton authentifie l'API
  et Socket.IO. Champs mot de passe avec affichage/masquage cote interface.
- **Mots de passe** : haches avec bcrypt, jamais en clair.
- **Autorisation (RBAC)** : roles `admin` et `user` ; un utilisateur n'accede qu'a ses
  propres jobs et a son propre espace de travail.
- **Espace de travail scope** : les fichiers de chaque utilisateur vivent sous un prefixe
  strictement derive de son identite (jamais du client). Tous les chemins sont valides
  (refus de `..`, chemin absolu, octet nul, caracteres hors liste blanche) : aucune
  traversee de repertoire possible.
- **Isolation par job (bac a sable)** : chaque execution se fait dans un conteneur Docker
  dedie et ephemere, cree par le worker via le socket Docker. Verrouille : reseau
  desactive (`none` par defaut), `cap_drop ALL`, `no-new-privileges`, utilisateur
  non-root, limites memoire/CPU/PID, delai maximal (kill au-dela), suppression apres
  usage. Les fichiers sont injectes sans monter aucun chemin de l'hote. Durcissement
  supplementaire recommande en production : gVisor/Kata, FS en lecture seule, MIG/MPS.
- **Isolation reseau** : seuls `frontend` et `backend` sont destines a l'exterieur ;
  bases/bus/stockage restent internes (ports exposes en dev a fermer en prod).
- **Garde-fous** : quotas de jobs actifs, duree maximale, taille d'upload limitee, CORS
  restreint aux origines connues.
=======
- **Authentification** : jetons JWT signes cote serveur ; le meme jeton authentifie
  l'API et Socket.IO.
- **Mots de passe** : haches avec bcrypt (sel + cout), jamais en clair.
- **Autorisation (RBAC)** : roles `admin` et `user` ; un utilisateur n'accede qu'a ses
  propres jobs.
- **Isolation reseau** : seuls `frontend` et `backend` sont destines a l'exterieur ;
  bases/bus/stockage restent internes (ports exposes en dev a fermer en prod).
- **Isolation par job (bac a sable)** : le code de chaque utilisateur s'execute dans un
  conteneur Docker dedie et ephemere, cree par le worker via le socket Docker. Il est
  verrouille : reseau desactive (`none` par defaut), toutes les capabilities retirees
  (`cap_drop ALL`), `no-new-privileges`, utilisateur non-root, limites memoire/CPU/PID,
  delai maximal (kill au-dela), suppression apres usage. Les fichiers sont injectes sans
  monter aucun chemin de l'hote. Durcissement supplementaire recommande en production :
  runtime gVisor/Kata, systeme de fichiers en lecture seule, partition GPU via MIG/MPS.
- **Garde-fous** : quotas de jobs actifs, duree maximale, taille d'upload limitee,
  validation des entrees, CORS restreint.
>>>>>>> 17b8227d94b4b57a0d88aee5551e52dc6f3da33a

---

## 11. Execution sur GPU reel (Jetson Thor)

<<<<<<< HEAD
1. Installer le NVIDIA Container Toolkit.
2. Dans `docker-compose.yml`, decommenter le bloc `deploy.resources.reservations.devices`
   du service `worker`.
3. Dans `.env` : `GPU_REGISTRY_MODE=nvml` et `SANDBOX_GPU=true`.
4. Fournir une image de bac a sable CUDA : adapter `sandbox/Dockerfile` (base CUDA/PyTorch)
   ou pointer `SANDBOX_IMAGE` vers une telle image.

Le worker attribue automatiquement le(s) bon(s) GPU au conteneur (device_requests Docker
+ `CUDA_VISIBLE_DEVICES`), selon le placement de l'ordonnanceur.
=======
Par defaut, la plateforme tourne partout en mode simule/CPU. Pour exploiter le GPU :

1. Installer le NVIDIA Container Toolkit sur l'hote.
2. Dans `docker-compose.yml`, decommenter le bloc `deploy.resources.reservations.devices`
   du service `worker`.
3. Dans `.env` : `GPU_REGISTRY_MODE=nvml` et `SANDBOX_GPU=true`.
4. Fournir une image de bac a sable compatible CUDA : adapter `sandbox/Dockerfile` sur
   une base CUDA/PyTorch (JetPack), ou pointer `SANDBOX_IMAGE` vers une telle image.

Le worker attribue automatiquement le(s) bon(s) GPU au conteneur du job
(device_requests Docker + `CUDA_VISIBLE_DEVICES`), selon le placement de l'ordonnanceur.
>>>>>>> 17b8227d94b4b57a0d88aee5551e52dc6f3da33a

---

## 12. Observabilite (optionnelle)

```bash
docker compose --profile monitoring up -d
```

<<<<<<< HEAD
Prometheus (9090), Grafana (3000), node-exporter et dcgm-exporter (metriques GPU,
requiert un hote GPU).
=======
Active Prometheus (9090), Grafana (3000) et les exportateurs systeme (node-exporter) et
GPU (dcgm-exporter, requiert un hote GPU). Ces metriques peuvent aussi alimenter
l'ordonnancement et la comptabilite d'usage.
>>>>>>> 17b8227d94b4b57a0d88aee5551e52dc6f3da33a

---

## 13. Developpement local (hors Docker)

```bash
# Backend
<<<<<<< HEAD
cd backend && python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python -m entrypoints.bootstrap   # une fois
python -m entrypoints.api         # API
python -m entrypoints.worker      # worker (necessite l'acces au demon Docker)

# Frontend
cd frontend && npm install && npm run dev   # http://localhost:5173
=======
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
# Adapter les hotes (POSTGRES_HOST=localhost, KAFKA_BOOTSTRAP_SERVERS=localhost:19092, MINIO_ENDPOINT=localhost:9000)
python -m entrypoints.bootstrap   # une fois
python -m entrypoints.api         # API
python -m entrypoints.worker      # worker (autre terminal ; necessite l'acces au demon Docker)

# Frontend
cd frontend
npm install
npm run dev     # http://localhost:5173 (proxifie /api vers le backend local)
>>>>>>> 17b8227d94b4b57a0d88aee5551e52dc6f3da33a
```

---

## 14. Ou ajouter du code

- **Changer l'environnement d'execution** : adapter `sandbox/Dockerfile` ou pointer
  `SANDBOX_IMAGE` vers une autre image. Aucun code a modifier.
<<<<<<< HEAD
- **Changer de bac a sable** : implementer `CodeExecutorPort` dans `infrastructure/sandbox/`.
- **Nouvelle strategie d'ordonnancement** : implementer `SchedulerPort` dans `infrastructure/gpu/`.
- **Nouvelle route** : un use case dans `application/use_cases/`, un controleur dans
  `interface/controllers/`, enregistre dans `composition/app_factory.py`.

Regle d'or : les dependances pointent vers l'interieur. `domain/` n'importe jamais Flask,
psycopg2, Kafka, Docker ou CUDA.
=======
- **Changer de bac a sable** : implementer `CodeExecutorPort` dans
  `infrastructure/sandbox/` (gVisor, Kata...), le brancher dans `composition/container.py`.
- **Nouvelle strategie d'ordonnancement** : implementer `SchedulerPort` dans
  `infrastructure/gpu/`, le brancher dans le container.
- **Nouvelle route** : un use case dans `application/use_cases/`, un controleur dans
  `interface/controllers/`, enregistre dans `composition/app_factory.py`.

Regle d'or : les dependances pointent vers l'interieur. `domain/` n'importe jamais
Flask, psycopg2, Kafka, Docker ou CUDA.
>>>>>>> 17b8227d94b4b57a0d88aee5551e52dc6f3da33a

---

## 15. Depannage

| Symptome                                  | Piste                                                             |
|-------------------------------------------|------------------------------------------------------------------|
<<<<<<< HEAD
| Les jobs restent en `queued`              | Verifier que `worker` tourne (`docker compose logs worker`).     |
| Job en echec "image sandbox absente"      | Verifier que `sandbox-image` s'est bien construit.               |
| Le worker ne lance pas de conteneur       | Verifier le montage du socket Docker dans le service `worker`.   |
=======
| `bootstrap` boucle en attente             | Les dependances demarrent ; il reessaie seul. Voir ses logs.     |
| Les jobs restent en `queued`              | Verifier que `worker` tourne (`docker compose logs worker`).     |
| Job en echec "image sandbox absente"      | Verifier que `sandbox-image` s'est bien construit.               |
| Le worker ne peut pas lancer de conteneur | Verifier le montage du socket Docker dans le service `worker`.   |
>>>>>>> 17b8227d94b4b57a0d88aee5551e52dc6f3da33a
| Pas de mise a jour temps reel             | Verifier la connexion Socket.IO (jeton) et le service `backend`. |
| Reinitialiser completement                | `docker compose down -v` puis relancer.                          |

---

## 16. Resume

ClouDIT est une plateforme operationnelle : interface React/TypeScript a la charte DIT,
<<<<<<< HEAD
espace de travail Code type Jupyter, upload et execution de code en conteneur isole, file
de jobs, stockage objet, suivi temps reel, securite et monitoring. Sa conception
(ressource GPU abstraite derriere un port, ordonnanceur choisi par injection, file de
travail, bac a sable Docker par job) lui permet de passer d'un unique Jetson Thor a un
parc multi-GPU sans reecriture, uniquement par configuration et mise a l'echelle des
workers.
=======
API hexagonale, upload de code, file de jobs, execution en conteneur isole, stockage
objet, suivi temps reel, securite et monitoring. Sa conception (ressource GPU abstraite
derriere un port, ordonnanceur choisi par injection, file de travail, bac a sable
Docker par job) lui permet de passer d'un unique Jetson Thor a un parc multi-GPU sans
reecriture, uniquement par configuration et mise a l'echelle des workers.
>>>>>>> 17b8227d94b4b57a0d88aee5551e52dc6f3da33a
