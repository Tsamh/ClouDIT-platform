# Deploiement de ClouDIT sur le GPU (NVIDIA Jetson Thor)

Ce guide couvre le deploiement REEL (sans simulation) sur le Jetson via SSH, puis
l'acces a l'interface web depuis votre PC : d'abord en reseau local, ensuite depuis
Internet.

---

## 1. Prerequis

- Un Jetson (Thor) sous Ubuntu / JetPack 7, accessible en SSH :
  ```bash
  ssh <utilisateur>@<ip-du-jetson>
  ```
- Votre PC et le Jetson sur le meme reseau local (pour la partie LAN).
- Environ 25 Go d'espace disque libre sur le Jetson (l'image PyTorch NVIDIA est lourde).

Toutes les commandes qui suivent s'executent SUR LE JETSON (via SSH), sauf mention
contraire.

---

## 2. Docker + runtime NVIDIA sur le Jetson

JetPack installe generalement Docker et le NVIDIA Container Toolkit. Verifiez :

```bash
docker --version
docker compose version
nvidia-smi                      # doit afficher le GPU Thor
```

Si Docker manque :

```bash
sudo apt-get update
sudo apt-get install -y docker.io docker-compose-v2
sudo usermod -aG docker $USER   # puis deconnectez/reconnectez la session SSH
```

Enregistrez le runtime nvidia aupres de Docker (necessaire pour `runtime: nvidia`) :

```bash
sudo apt-get install -y nvidia-container-toolkit
sudo nvidia-ctk runtime configure --runtime=docker
sudo systemctl restart docker
```

Test decisif (l'image est un exemple leger) :

```bash
docker run --rm --runtime=nvidia ubuntu:22.04 nvidia-smi
```

Si `nvidia-smi` s'affiche depuis le conteneur, le GPU est utilisable par Docker.

---

## 3. Recuperer le code sur le Jetson

Option recommandee : via votre depot GitHub.

```bash
# Sur votre PC : poussez la derniere version
git add -A && git commit -m "production" && git push

# Sur le Jetson :
git clone https://github.com/Tsamh/ClouDIT.git cloudit
cd cloudit
git checkout good_version
```

Alternative sans GitHub, depuis votre PC (PowerShell) :

```powershell
scp -r "C:\chemin\vers\ClouDIT" <utilisateur>@<ip-du-jetson>:~/cloudit
```

---

## 4. Configuration de production (.env)

```bash
cd ~/cloudit
cp .env.example .env
nano .env
```

A modifier IMPERATIVEMENT :

| Variable | Valeur en production |
|---|---|
| `POSTGRES_PASSWORD` | un mot de passe fort |
| `MINIO_ROOT_PASSWORD` et `MINIO_SECRET_KEY` | un mot de passe fort (les 2 identiques) |
| `JWT_SECRET` | `openssl rand -hex 32` |
| `ADMIN_PASSWORD` | mot de passe admin fort (8+, majuscule, chiffre, special) |
| `CORS_ORIGINS` | `http://<ip-du-jetson>` (ou `*` pour simplifier) |
| `NODE_ID` | `thor-01` (libre) |

Notes :
- `GPU_REGISTRY_MODE` et `SANDBOX_GPU` sont forces automatiquement par
  `docker-compose.gpu.yml` : aucun reglage a faire, aucune simulation en production.
- Quota : `MAX_EXECUTIONS_PER_DAY=40` et `EXECUTION_COOLDOWN_SECONDS=3600` (modifiables).
- Pour donner plus de ressources aux calculs : augmentez `SANDBOX_MEMORY_MB`
  (ex: `8192`) et `SANDBOX_CPUS` (ex: `4.0`).

---

## 5. Lancement

```bash
cd ~/cloudit
docker compose -f docker-compose.yml -f docker-compose.gpu.yml up -d --build
```

Le premier build telecharge l'image NVIDIA PyTorch (~10-20 Go) : comptez 15 a 45 min
selon la connexion. Les lancements suivants sont quasi instantanes.

Verifications :

```bash
docker compose ps                      # tous "running" (bootstrap/sandbox-image : "exited (0)")
docker compose logs backend | tail    # "Inventaire GPU : NVML (materiel reel detecte)"
docker compose logs worker | tail
curl http://localhost/api/health
```

Le message NVML confirme que la plateforme voit le VRAI GPU (pas de simulation).

---

## 6. Acces depuis votre PC (reseau local)

1. Recuperez l'adresse IP du Jetson :
   ```bash
   hostname -I
   ```
2. Sur votre PC, ouvrez : **http://\<ip-du-jetson\>** (port 80).
3. Creez un compte, puis dans la section **Code**, testez le GPU avec ce script :

```python
import torch
print("CUDA disponible :", torch.cuda.is_available())
print("GPU :", torch.cuda.get_device_name(0))
x = torch.rand(4000, 4000, device="cuda")
print("Somme calculee sur GPU :", (x @ x).sum().item())
```

Si l'IP du Jetson change au redemarrage, fixez-la (reservation DHCP dans la box, ou
IP statique sur le Jetson).

---

## 7. Acces depuis Internet

### Option A - Tailscale (recommandee : simple et securisee)

Tailscale cree un reseau prive (VPN) entre vos appareils. Rien a ouvrir sur la box,
personne d'autre ne peut acceder a la plateforme.

```bash
# Sur le Jetson :
curl -fsSL https://tailscale.com/install.sh | sh
sudo tailscale up          # ouvrez le lien affiche pour vous connecter
tailscale ip -4            # ex: 100.101.102.103
```

Installez ensuite Tailscale sur votre PC (et telephone si besoin) avec le MEME compte
(https://tailscale.com/download), puis ouvrez : **http://100.101.102.103**.

Si `CORS_ORIGINS` n'est pas `*`, ajoutez cette origine :
`CORS_ORIGINS=http://<ip-locale>,http://100.101.102.103` puis
`docker compose -f docker-compose.yml -f docker-compose.gpu.yml up -d backend`.

### Option B - Cloudflare Tunnel (URL publique)

Pour une vraie URL accessible a tous (ex: demonstration au DIT). Necessite un compte
Cloudflare (gratuit) et un nom de domaine.

```bash
# Sur le Jetson :
curl -L https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-arm64 -o cloudflared
chmod +x cloudflared && sudo mv cloudflared /usr/local/bin/
cloudflared tunnel login
cloudflared tunnel create cloudit
cloudflared tunnel route dns cloudit cloudit.votre-domaine.com
cloudflared tunnel run --url http://localhost:80 cloudit
```

Puis mettez `CORS_ORIGINS=https://cloudit.votre-domaine.com` dans `.env` et relancez
le backend. Pour un service permanent : `sudo cloudflared service install`.

Attention : la plateforme devient accessible publiquement ; gardez des mots de passe
forts et le quota active.

---

## 8. Exploitation au quotidien

```bash
# Etat / logs
docker compose ps
docker compose logs -f backend worker

# Mise a jour apres modification du code
git pull
docker compose -f docker-compose.yml -f docker-compose.gpu.yml up -d --build

# Arret (les donnees sont conservees dans les volumes)
docker compose down

# Monitoring optionnel (Prometheus :9090, Grafana :3000)
docker compose -f docker-compose.yml -f docker-compose.gpu.yml --profile monitoring up -d
```

---

## 9. Depannage

| Symptome | Cause probable / solution |
|---|---|
| `Inventaire GPU simule` dans les logs backend | Runtime nvidia absent : refaites l'etape 2, verifiez `docker run --rm --runtime=nvidia ubuntu:22.04 nvidia-smi`, et relancez avec LES DEUX fichiers compose. |
| `torch.cuda.is_available()` = False dans une execution | `SANDBOX_GPU` non force : verifiez que le lancement inclut `-f docker-compose.gpu.yml`. |
| Page inaccessible depuis le PC | Pare-feu : `sudo ufw allow 80/tcp` (si ufw actif) ; verifiez `docker compose ps` (frontend sur le port 80). |
| WebSocket refuse (pas de temps reel) | `CORS_ORIGINS` ne contient pas l'origine utilisee : ajoutez `http://<ip>` ou `*`, puis relancez le backend. |
| `port is already allocated` (80) | Un autre serveur web tourne sur le Jetson : arretez-le ou changez le port du frontend dans docker-compose.yml (`"8080:80"` -> http://ip:8080). |
| Build sandbox tres long / echoue | Espace disque : `df -h`. Nettoyage : `docker system prune -af`. |
| Limite de 40 executions atteinte pendant les tests | Attendez l'heure indiquee dans la sidebar, ou augmentez `MAX_EXECUTIONS_PER_DAY` dans `.env` et relancez backend. |
