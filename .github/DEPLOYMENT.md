# Deploiement automatique (CI/CD GitHub Actions)

A chaque `git push` sur la branche **good_version**, le Jetson recupere le code puis
reconstruit et relance les images automatiquement (workflow `.github/workflows/deploy.yml`).

## Principe

Le job s'execute **sur le Jetson** grace a un *runner auto-heberge* (self-hosted). Le
runner se connecte a GitHub en **sortant** : aucun port a ouvrir, ca marche meme si le
Jetson est derriere une box/NAT. Le deploiement se fait dans le dossier existant
(`~/cloudit` par defaut), donc les volumes de donnees et le fichier `.env` de production
sont **conserves** (`.env` est ignore par git, `git reset` n'y touche pas).

## Etape 1 - Installer le runner sur le Jetson

Sur GitHub : depot **Tsamh/ClouDIT** -> **Settings** -> **Actions** -> **Runners** ->
**New self-hosted runner** -> systeme **Linux**, architecture **ARM64**. GitHub affiche
les commandes exactes (avec un jeton d'enregistrement). Sur le Jetson (via SSH) :

```bash
mkdir -p ~/actions-runner && cd ~/actions-runner
# Utilisez l'URL et le token fournis par la page GitHub :
curl -o actions-runner-linux-arm64.tar.gz -L <URL_DU_TARBALL_ARM64>
tar xzf actions-runner-linux-arm64.tar.gz
./config.sh --url https://github.com/Tsamh/ClouDIT --token <TOKEN_AFFICHE_PAR_GITHUB>
# (laissez le label par defaut "self-hosted" ; Entree pour les valeurs par defaut)
```

Installez-le comme **service** (redemarre tout seul avec le Jetson) :

```bash
sudo ./svc.sh install
sudo ./svc.sh start
sudo ./svc.sh status
```

## Etape 2 - Droits Docker pour le runner

Le runner doit pouvoir lancer Docker. L'utilisateur qui a installe le runner doit etre
dans le groupe `docker` :

```bash
sudo usermod -aG docker $USER
# Redemarrez le service runner pour prendre en compte le groupe :
cd ~/actions-runner && sudo ./svc.sh stop && sudo ./svc.sh start
```

## Etape 3 - Secrets du depot

Sur GitHub : **Settings** -> **Secrets and variables** -> **Actions** -> **New repository secret**.

| Secret        | Valeur                                                                 |
|---------------|------------------------------------------------------------------------|
| `GH_USERNAME` | votre identifiant GitHub (ex: `Tsamh`)                                  |
| `GH_TOKEN`    | un *Personal Access Token* avec acces **lecture** au depot (voir ci-dessous) |
| `DEPLOY_DIR`  | (optionnel) chemin du deploiement sur le Jetson. Defaut : `~/cloudit`   |

Creer le token : GitHub -> **Settings** (compte) -> **Developer settings** ->
**Personal access tokens** -> **Fine-grained tokens** -> **Generate new token**,
limite au depot `ClouDIT`, permission **Repository -> Contents : Read-only**. Copiez la
valeur dans le secret `GH_TOKEN` (le token n'est jamais ecrit sur le disque du Jetson :
il n'est utilise que le temps du `git fetch`).

## Etape 4 - Utilisation

- **Automatique** : `git push origin good_version` -> le workflow se lance, le Jetson
  pull + rebuild. Suivez le deroulement dans l'onglet **Actions** du depot.
- **Manuel** : onglet **Actions** -> workflow *Deploiement GPU (Jetson)* -> **Run workflow**.

Le premier build reconstruit l'image GPU (PyTorch/CUDA) et peut durer 15-45 min ; les
suivants sont rapides (cache Docker).

## Alternative : deploiement par SSH (sans runner)

Si le Jetson est joignable en SSH depuis Internet (IP publique, ou via Tailscale), on
peut utiliser un runner GitHub classique qui se connecte en SSH. Il faut alors les
secrets `SSH_HOST`, `SSH_USER`, `SSH_KEY` (cle privee) et remplacer le job par une action
SSH (ex: `appleboy/ssh-action`) executant `cd ~/cloudit && git pull && docker compose
-f docker-compose.yml -f docker-compose.gpu.yml up -d --build`. Le runner auto-heberge
reste preferable ici : pas de port a exposer, et il tourne directement sur le GPU.

## Depannage

| Symptome | Cause / solution |
|---|---|
| Le workflow reste "Queued" indefiniment | Le runner n'est pas en ligne : `sudo ./svc.sh status` sur le Jetson, ou verifiez Settings > Actions > Runners (doit etre "Idle"). |
| `permission denied` sur `docker` | L'utilisateur du runner n'est pas dans le groupe `docker` (etape 2), ou le service n'a pas ete redemarre. |
| `Authentication failed` au `git fetch` | `GH_TOKEN` invalide/expire ou sans acces au depot ; regenerez un fine-grained token (Contents: Read). |
| `.env` ecrase apres deploiement | Ne devrait pas arriver (`.env` est ignore par git). Verifiez que `.env` figure bien dans `.gitignore`. |
| Build tres long / disque plein | Espace disque : `df -h`. Nettoyage : `docker system prune -af`. |
| Conflit de dossier / mauvais volumes | Le `DEPLOY_DIR` doit etre le clone existant (`~/cloudit`) d'ou les services tournent deja, pour reutiliser les memes volumes. |

Securite : ce workflow n'est declenche que par des push sur `good_version` du depot
**prive**. Un runner auto-heberge ne doit jamais etre utilise avec un depot public
(risque d'execution de code via les pull requests de forks).
