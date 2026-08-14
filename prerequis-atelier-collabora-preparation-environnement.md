# Prérequis — Atelier Collabora Online + MiniWOPI

Environnement cible : **Ubuntu 24.04.4 LTS**.

L'objectif est de disposer d'un environnement minimal pour lancer **Collabora CODE** dans Docker et un petit serveur **MiniWOPI** en Python, sans Nextcloud, reverse proxy ni base de données.

## 1. Outils de base

```bash
sudo apt update
sudo apt install -y \
    curl \
    ca-certificates \
    python3 \
    python3-venv \
    python3-pip \
    unzip
```

Vérification :

```bash
python3 --version
curl --version
unzip -v | head -1
```

## 2. Docker Engine

Installer Docker Engine et ses outils depuis le dépôt officiel Docker :

```bash
sudo install -m 0755 -d /etc/apt/keyrings
sudo curl -fsSL https://download.docker.com/linux/ubuntu/gpg \
    -o /etc/apt/keyrings/docker.asc
sudo chmod a+r /etc/apt/keyrings/docker.asc
```

```bash
sudo tee /etc/apt/sources.list.d/docker.sources <<EOF2
Types: deb
URIs: https://download.docker.com/linux/ubuntu
Suites: $(. /etc/os-release && echo "${UBUNTU_CODENAME:-$VERSION_CODENAME}")
Components: stable
Architectures: $(dpkg --print-architecture)
Signed-By: /etc/apt/keyrings/docker.asc
EOF2
```

```bash
sudo apt update
sudo apt install -y \
    docker-ce \
    docker-ce-cli \
    containerd.io \
    docker-buildx-plugin \
    docker-compose-plugin
```

Vérification :

```bash
docker --version
docker compose version
sudo docker run --rm hello-world
```

### Docker sans `sudo` — optionnel

```bash
sudo usermod -aG docker "$USER"
newgrp docker
```

Puis :

```bash
docker ps
```

> L'appartenance au groupe `docker` donne des privilèges importants sur la machine. Cette configuration convient à un poste de laboratoire, mais doit être évaluée sur une machine partagée.

## 3. Préparer MiniWOPI

```bash
mkdir -p ~/miniwopi
cd ~/miniwopi
python3 -m venv .venv
source .venv/bin/activate
pip install flask
```

Le répertoire de l'atelier contiendra :

```text
~/miniwopi/
├── .venv/
├── miniwopi.py
└── simpleSdt.docx
```

Vérifier le document de test :

```bash
file simpleSdt.docx
unzip -t simpleSdt.docx
```

## 4. Précharger Collabora CODE

Pour éviter le téléchargement de l'image pendant l'atelier :

```bash
docker pull collabora/code
```

Vérification :

```bash
docker images collabora/code
```

## 5. Ports utilisés

L'atelier utilise :

| Port | Service |
|---:|---|
| `8765` | MiniWOPI |
| `9980` | Collabora Online |

Vérifier qu'ils sont disponibles :

```bash
ss -ltn | grep -E ':8765|:9980'
```

Si `9980` est déjà utilisé par Docker :

```bash
docker ps --format 'table {{.Names}}\t{{.Ports}}'
```

## 6. Vérification finale

```bash
python3 --version
docker --version
docker compose version
curl --version
unzip -v | head -1
docker run --rm hello-world
```

La machine est alors prête pour l'atelier.

## Architecture minimale

```text
Ubuntu 24.04.4 LTS
        │
        ├── Docker Engine
        │      └── Collabora CODE :9980
        │
        ├── Python 3 + venv + Flask
        │      └── MiniWOPI :8765
        │
        └── Firefox
               └── interface Collabora
```

Aucune installation de **Nextcloud, nginx, Apache, PHP, base de données ou LibreOffice sur l'hôte** n'est nécessaire. L'objectif est précisément de conserver un environnement minimal afin d'observer directement **Collabora Online, WOPI et LibreOfficeKit**.
