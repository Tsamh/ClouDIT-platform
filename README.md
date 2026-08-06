# ClouDIT

Systeme distribue de calcul intensif sur infrastructure multi-GPU, avec interface web,
dans un contexte academique : le Dakar Institute of Technology (DIT).

ClouDIT permet a des utilisateurs d'ecrire ou de televerser leur propre code Python (et
leurs fichiers), puis de l'executer dans un conteneur isole sur le GPU (un NVIDIA Jetson
Thor aujourd'hui). Le resultat (sortie du script) est renvoye a l'utilisateur, avec un
suivi en temps reel. La plateforme est concue des le depart pour passer d'un seul GPU a
plusieurs GPU (voire plusieurs noeuds) sans reecriture, grace a une architecture
hexagonale stricte. L'interface reprend la charte graphique du DIT (React + TypeScript +
Tailwind, theme clair/sombre, barre laterale a deux niveaux).

---

## Fonctionnalites cles (version actuelle)

- **Accueil** : deux volets (Charger des fichiers / Coder) ; clic sur le logo pour y revenir.
- **Nouveau calcul** : televersement de scripts .py / notebooks .ipynb + fichiers de donnees.
- **Code** : espace de travail persistant avec dossiers, editeur, notebooks executes
  NATIVEMENT (sorties cellule par cellule comme Jupyter), suivi temps reel, fichiers
  generes telechargeables, quota visible dans la sidebar.
- **Quota** : 40 executions / 24h glissantes par utilisateur (pause 1h a la limite),
  journal en base independant de la suppression des jobs.
- **Administration** : recherche des inscrits, limites par utilisateur (executions/24h,
  RAM, CPU — defauts DYNAMIQUES : ressources partagees entre utilisateurs actifs),
  application a tous / retour aux defauts, executions en cours de tous.
- **Compte** : parametres (pseudo, mot de passe avec ancien exige, notifications e-mail
  de fin d'execution), mot de passe oublie par code e-mail (hache, 15 min, 5 essais).
- **Robustesse mot de passe** : 8+ caracteres, lettre, majuscule, chiffre, special —
  verifie en direct dans l'interface ET cote serveur.
- **E-mails** : configurables via SMTP_* dans `.env` (vide = desactive).
- **Interface responsive** (telephone) avec theme clair/sombre et animations.

Deploiement production GPU : voir `DEPLOY.md`.

---

## 1. Principes d'architecture

- **Architecture hexagonale (ports et adaptateurs)** : le coeur metier (domaine) ne
  depend d'aucune technologie. Il declare des interfaces (ports) ; les technologies
  concretes (PostgreSQL, Redpanda, MinIO, Docker, NVML, JWT) sont des adaptateurs.
- **Injection de dependances** : un unique composition root decide quelle
  implementation branche quel port. On change de strategie par configuration.
- **Isolation des services** : chaque responsabilite est un conteneur distinct ; le
  plan de controle (API, frontend) est separe du plan de calcul (worker) et des donnees.
- **Securite** : jetons JWT, mots de passe haches (bcrypt), RBAC, quotas, validation des
  entrees, CORS restreint, execution du code utilisateur en bac a sable, et acces aux
  fichiers strictement scope par utilisateur (anti-traversee de repertoire).

### Extensibilite 1 GPU vers N GPU

Un job n'exprime qu'un besoin (`ResourceRequest`). L'ordonnanceur (`SchedulerPort`)
l'apparie avec les GPU disponibles, et la file (Redpanda) repartit les jobs. Passer a
plusieurs GPU = changer la configuration et lancer plus de workers ; le coeur ne bouge pas.

---

## 2. Vue d'ensemble

```
   Navigateur (React/TS)
       |  HTTP + WebSocket (une seule origine via nginx)
       v
 +-------------+     REST /api                 +------------------------+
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
                                                      | code + datasets (MinIO)
                                                      | etat des jobs (PostgreSQL)
                                                      v
                                  +--------------------------------------+
                                  |   PostgreSQL          MinIO          |
                                  +--------------------------------------+
```

| Service        | Role                                                              |
|----------------|------------------------------------------------------------------|
| `frontend`     | Interface React/TS servie par nginx ; proxifie `/api`, `/socket.io`. |
| `backend`      | API REST (jobs, workspace) + Socket.IO (plan de controle).       |
| `worker`       | Consomme la file, place le job, lance un conteneur isole par job. |
| `bootstrap`    | Init one-shot : schema SQL, buckets, topics, admin.              |
| `sandbox-image`| Construit l'image du bac a sable, puis s'arrete.                 |
| `postgres`     | Utilisateurs et cycle de vie des jobs (source de verite).        |
| `redpanda`     | Bus d'evenements + file de jobs (compatible Kafka).              |
| `minio`        | Stockage du code, des datasets et des resultats (compatible S3). |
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
├── sandbox/Dockerfile            Image du bac a sable (dependances preinstallees)
├── monitoring/prometheus.yml
├── docker-compose.yml
├── .env / .env.example
└── README.md
```

---

## 4. Prerequis

- Docker et Docker Compose v2 (`docker compose version`).
- Le worker accede au demon Docker (socket monte automatiquement) pour creer un
  conteneur isole par job.
- Developpement local hors conteneur (optionnel) : Python 3.11+ et Node 20+.
- GPU reel : hote NVIDIA (Jetson Thor) avec le NVIDIA Container Toolkit.

---

## 5. Demarrage rapide

```bash
cd GPU
cp .env.example .env          # requis : renseignez ensuite vos propres secrets
docker compose up -d --build
docker compose logs -f bootstrap
# Ouvrir : http://localhost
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

---

## 7. API REST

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

---

## 8. Cycle de vie d'une execution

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

### Gestion des dependances

On ne peut pas preinstaller tous les paquets. Strategie en trois couches :

1. **Image de base curatee** (`SANDBOX_IMAGE`, voir `sandbox/Dockerfile`) : numpy, pandas,
   scipy, scikit-learn, matplotlib, seaborn, requests, nbconvert. Couvre la majorite des
   scripts, sans reseau ni installation.
2. **requirements.txt optionnel** : si joint et si `SANDBOX_PIP_INSTALL=true` (avec
   `SANDBOX_NETWORK=bridge`), il est installe avant l'execution.
3. **Image configurable** : `SANDBOX_IMAGE` permet de fournir une image plus riche ou
   CUDA/PyTorch (Jetson) sans modifier le code.

---

## 9. Passage de 1 GPU a N GPU

1. **Demonstration sans materiel** : `GPU_SIMULATED_COUNT=4` et `MAX_GPU_PER_JOB=4`.
2. **Plusieurs GPU physiques** : `docker compose up -d --scale worker=4` (un worker par
   GPU ; Redpanda repartit les jobs).
3. **Cluster multi-noeud** : `SCHEDULER_STRATEGY=cluster`. Le coeur metier reste inchange.

---

## 10. Securite et isolation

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

---

## 11. Execution sur GPU reel (Jetson Thor)

1. Installer le NVIDIA Container Toolkit.
2. Dans `docker-compose.yml`, decommenter le bloc `deploy.resources.reservations.devices`
   du service `worker`.
3. Dans `.env` : `GPU_REGISTRY_MODE=nvml` et `SANDBOX_GPU=true`.
4. Fournir une image de bac a sable CUDA : adapter `sandbox/Dockerfile` (base CUDA/PyTorch)
   ou pointer `SANDBOX_IMAGE` vers une telle image.

Le worker attribue automatiquement le(s) bon(s) GPU au conteneur (device_requests Docker
+ `CUDA_VISIBLE_DEVICES`), selon le placement de l'ordonnanceur.

---

## 12. Observabilite (optionnelle)

```bash
docker compose --profile monitoring up -d
```

Prometheus (9090), Grafana (3000), node-exporter et dcgm-exporter (metriques GPU,
requiert un hote GPU).

---

## 13. Developpement local (hors Docker)

```bash
# Backend
cd backend && python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python -m entrypoints.bootstrap   # une fois
python -m entrypoints.api         # API
python -m entrypoints.worker      # worker (necessite l'acces au demon Docker)

# Frontend
cd frontend && npm install && npm run dev   # http://localhost:5173
```

---

## 14. Ou ajouter du code

- **Changer l'environnement d'execution** : adapter `sandbox/Dockerfile` ou pointer
  `SANDBOX_IMAGE` vers une autre image. Aucun code a modifier.
- **Changer de bac a sable** : implementer `CodeExecutorPort` dans `infrastructure/sandbox/`.
- **Nouvelle strategie d'ordonnancement** : implementer `SchedulerPort` dans `infrastructure/gpu/`.
- **Nouvelle route** : un use case dans `application/use_cases/`, un controleur dans
  `interface/controllers/`, enregistre dans `composition/app_factory.py`.

Regle d'or : les dependances pointent vers l'interieur. `domain/` n'importe jamais Flask,
psycopg2, Kafka, Docker ou CUDA.

---

## 15. Depannage

| Symptome                                  | Piste                                                             |
|-------------------------------------------|------------------------------------------------------------------|
| Les jobs restent en `queued`              | Verifier que `worker` tourne (`docker compose logs worker`).     |
| Job en echec "image sandbox absente"      | Verifier que `sandbox-image` s'est bien construit.               |
| Le worker ne lance pas de conteneur       | Verifier le montage du socket Docker dans le service `worker`.   |
| Pas de mise a jour temps reel             | Verifier la connexion Socket.IO (jeton) et le service `backend`. |
| Reinitialiser completement                | `docker compose down -v` puis relancer.                          |

---

## 16. Resume

ClouDIT est une plateforme operationnelle : interface React/TypeScript a la charte DIT,
espace de travail Code type Jupyter, upload et execution de code en conteneur isole, file
de jobs, stockage objet, suivi temps reel, securite et monitoring. Sa conception
(ressource GPU abstraite derriere un port, ordonnanceur choisi par injection, file de
travail, bac a sable Docker par job) lui permet de passer d'un unique Jetson Thor a un
parc multi-GPU sans reecriture, uniquement par configuration et mise a l'echelle des
workers.
