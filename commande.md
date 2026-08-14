


Pendant tout l'atelier dans terminal 3

docker logs -f collabora
docker ps -a --filter name=collabora  (si quelque chose attire l'oeil)
docker inspect collabora \
  --format='Status={{.State.Status}} Exit={{.State.ExitCode}} OOM={{.State.OOMKilled}}'

8. Vérifier que Collabora voit MiniWOPI

URLSRC=$(curl -s http://localhost:9980/hosting/discovery \
  | grep 'ext="docx" name="edit"' \
  | sed -n 's/.*urlsrc="\([^"]*\)".*/\1/p')
  
  
  
9. Récupérer automatiquement l'URL Collabora
  
  
  URLSRC=$(curl -s http://localhost:9980/hosting/discovery \
  | grep 'ext="docx" name="edit"' \
  | sed -n 's/.*urlsrc="\([^"]*\)".*/\1/p')
  
  
  echo "$URLSRC"
  
  
  WOPISRC='http://host.docker.internal:8765/wopi/files/1'
  
  
  python3 -c \
'import urllib.parse,os; print(os.environ["URLSRC"]+"WOPISrc="+urllib.parse.quote(os.environ["WOPISRC"],safe="")+"&access_token=test")'


export URLSRC WOPISRC


URL=$(python3 -c \
'import urllib.parse,os; print(os.environ["URLSRC"]+"WOPISrc="+urllib.parse.quote(os.environ["WOPISRC"],safe="")+"&access_token=test")')


firefox "$URL"




12. Tester la sauvegarde

Dans Collabora :

modifier quelques caractères ;
Ctrl+S ;
attendre quelques secondes.

Dans MiniWOPI, on cherche :

WOPI PutFile: ... bytes

et :

POST /wopi/files/1/contents?... 200

Puis côté shell (quel terminal ?):

unzip -t simpleSdt.docx

Le fichier doit toujours être un DOCX valide.






Atelier



MiniWOPI démarre
      ↓
CheckFileInfo
      ↓
GetFile
      ↓
CODE démarre
      ↓
Discovery
      ↓
Docker → WOPI
      ↓
Collabora → CheckFileInfo
      ↓
Collabora → GetFile
      ↓
document affiché
      ↓
modification
      ↓
PutFile
      ↓
round-trip réussi
