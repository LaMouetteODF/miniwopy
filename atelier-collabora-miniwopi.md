# Atelier Collabora Online + MiniWOPI — 

Introduction

Collabora Online est aujourd’hui souvent déployé sous la forme d’un conteneur Docker, directement ou derrière Nextcloud Office. Cette facilité d’installation masque cependant une architecture assez riche : WOPI, coolwsd, processus kit, LibreOfficeKit, gestion des sessions et échanges avec le stockage.

Cet atelier propose de démonter cette boîte noire, sans la complexité d’une installation Nextcloud complète. À partir d’un Collabora CODE et d’un serveur WOPI minimal, nous suivrons pas à pas le parcours d’un document : découverte du service, ouverture, transfert via WOPI, traitement par LibreOfficeKit et sauvegarde.

L’objectif n’est donc pas seulement de faire fonctionner Collabora Online, mais de comprendre ce qui se passe derrière le conteneur afin de mieux l’administrer, le tester et le diagnostiquer.
,
Cet atelier vous propose d'interragir avec le conteneur Collabora online et un serveur miniwopi et d'examiner les flux existants.
Cette procedure a été testée sous Ubuntu 24.04 LTS

Préparation de l'environnement :

Voir document préparation de l'environnement (important ! :) 


1. **Vérifier les conteneurs existants**

   ```bash
   docker ps -a
   ```

   Permet d'éviter de lancer deux Collabora ou d'avoir le port `9980` déjà occupé.

2. **Vérifier que le port 9980 est libre**

   ```bash
   ss -ltnp | grep 9980
   ```

   Si quelque chose apparaît, identifier/arrêter le Collabora existant.

3. **Démarrer MiniWOPI**

   ```bash
   cd ~/miniwopi
   source .venv/bin/activate
   python miniwopi.py
   ```

   Le serveur WOPI écoute sur le port `8765`.

4. **Tester `CheckFileInfo`**

   ```bash
   curl "http://localhost:8765/wopi/files/1?access_token=test"
   ```

   Vérifie que MiniWOPI fournit les métadonnées du DOCX.

5. **Tester `GetFile`**

   ```bash
   curl \
     "http://localhost:8765/wopi/files/1/contents?access_token=test" \
     -o /tmp/test.docx
   ```

   Vérifie qu'on peut récupérer le document via WOPI.

6. **Vérifier le DOCX récupéré**

   ```bash
   unzip -t /tmp/test.docx
   ```

   Doit terminer sans erreur.

7. **Démarrer Collabora CODE**

   ```bash
   docker run -d \
     --name collabora \
     --privileged \
     -p 9980:9980 \
     --add-host=host.docker.internal:host-gateway \
     -e "extra_params=--o:ssl.enable=false" \
     collabora/code
   ```

   Lance notre instance locale. `--privileged` simplifie le labo ; ce n'est pas un choix de production.

8. **Vérifier que Collabora tourne**

   ```bash
   docker ps --filter name=collabora
   ```

   On doit voir le conteneur `Up` avec `9980->9980`.

9. **Interroger le Discovery WOPI**

   ```bash
   curl -s http://localhost:9980/hosting/discovery \
     | grep 'ext="docx"'
   ```

   Montre que Collabora annonce bien l'édition et la visualisation DOCX.

10. **Tester MiniWOPI depuis le conteneur Collabora**

    ```bash
    docker exec collabora \
      curl -s \
      "http://host.docker.internal:8765/wopi/files/1?access_token=test"
    ```

    Valide le chemin réseau **Collabora → MiniWOPI**.

11. **Récupérer l'URL d'édition annoncée par Collabora**

    ```bash
    URLSRC=$(curl -s http://localhost:9980/hosting/discovery \
      | grep 'ext="docx" name="edit"' \
      | sed -n 's/.*urlsrc="\([^"]*\)".*/\1/p')

    echo "$URLSRC"
    ```

    Évite de coder en dur le chemin `/browser/.../cool.html`.

12. **Définir le document WOPI**

    ```bash
    export URLSRC
    export WOPISRC='http://host.docker.internal:8765/wopi/files/1'
    ```

13. **Construire l'URL d'ouverture**

    ```bash
    URL=$(python3 -c \
    'import urllib.parse,os; print(os.environ["URLSRC"]+"WOPISrc="+urllib.parse.quote(os.environ["WOPISRC"],safe="")+"&access_token=test")')
    ```

14. **Ouvrir le document dans Collabora**

    ```bash
    firefox "$URL"
    ```

    MiniWOPI doit alors montrer :

    ```text
    WOPI CheckFileInfo
    WOPI GetFile
    ```

15. **Tester le round-trip**

    Modifier quelques caractères dans Writer Online puis faire `Ctrl+S`.

    MiniWOPI doit recevoir un `PutFile` / `POST /contents`.

    ```text
    DOCX → WOPI → Collabora → LibreOfficeKit
                              ↓
    DOCX ← WOPI ← PutFile ← sauvegarde
    ```

16. **Observer les processus Collabora**

    ```bash
    docker exec collabora ps -ef --forest
    ```

    Permet d'identifier :

    ```text
    coolwsd
       └── coolforkit
              └── kit
    ```

    **LibreOfficeKit est chargé dans `kit`** : ce n'est pas un processus indépendant.

17. **Filtrer uniquement les processus intéressants**

    ```bash
    docker exec collabora sh -c \
      "ps -ef --forest | grep -E 'coolwsd|coolforkit|kit'"
    ```

18. **Regarder la configuration de Collabora**

    ```bash
    docker exec collabora \
      less /etc/coolwsd/coolwsd.xml
    ```

    Introduit le fichier central de configuration : logging, WOPI, sécurité, admin, limites, etc.

19. **Suivre les logs**

    ```bash
    docker logs -f collabora
    ```

    Utile pour relier ce qu'on fait dans le navigateur à l'activité de `coolwsd` et des kits.

20. **Diagnostic express si quelque chose casse**

    ```bash
    docker inspect collabora \
      --format='Status={{.State.Status}} Exit={{.State.ExitCode}} OOM={{.State.OOMKilled}}'
    ```

    Permet immédiatement de savoir si le conteneur tourne, s'est arrêté ou a été tué faute de mémoire.

21. **Fin de l'atelier**

    ```bash
    docker stop collabora
    ```

    Et, si on veut supprimer le labo :

    ```bash
    docker rm collabora
    ```

## Fil conducteur à retenir

Les six commandes/concepts essentiels :

```text
docker run
    ↓
/hosting/discovery
    ↓
CheckFileInfo
    ↓
GetFile
    ↓
PutFile
    ↓
ps --forest
```

En moins d'une heure, cela permet de démonter une bonne partie de la « boîte noire » Collabora Online et de comprendre le rôle de WOPI, `coolwsd`, `coolforkit`, des processus `kit` et de LibreOfficeKit.
