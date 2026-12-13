# TP10 · Applications Web Flask, Django et mobile

Travail commun du groupe **5IASD G6**. Flask applique le modèle du TP09 en local. Django et l’application React Native avec Expo utilisent le même contrat HTTP. Le dossier de référence de Mme Benali donne **0,8899**.

## Préparation Windows

Depuis la racine du dépôt avec Python 3.12 et Node 24.

~~~powershell
$python = Join-Path $env:USERPROFILE 'Documents\mlops-workspace\.venv\Scripts\python.exe'
& $python -m pip install -r requirements.txt
New-Item -ItemType Directory -Force models | Out-Null
Copy-Item -LiteralPath (Join-Path $env:USERPROFILE 'Documents\mlops-workspace\tp9-api\models\model.pkl') -Destination .\models\model.pkl
& $python preparer.py
~~~

Le fichier local est la forêt du TP02 réutilisée au TP09. Son SHA-256 est `082f3fa97d15bd2696fa5088ad71e2072a1d45cb1e48ee1cf30f82b953bc69d8`. Le fichier `.env` contient la clé de démonstration. Saisir cette clé dans le formulaire Expo.

## Démarrer les services

Dans des terminaux séparés depuis la racine, en redéfinissant `$python` dans chaque terminal Python.

~~~powershell
& $python -m uvicorn api_main:app --host 127.0.0.1 --port 8000 --env-file .env --no-proxy-headers
~~~

~~~powershell
& $python -m flask --app web_flask run --host 127.0.0.1 --port 5001
~~~

~~~powershell
& $python manage.py migrate
& $python manage.py runserver 127.0.0.1:8080 --insecure --noreload
~~~

~~~powershell
Set-Location app_mobile
npm.cmd ci
npm.cmd run web
~~~

Ouvrir [Flask](http://127.0.0.1:5001/), [Django](http://127.0.0.1:8080/), [Expo Web](http://127.0.0.1:8081/) et [Swagger](http://127.0.0.1:8000/docs). Flask démarre en v2. Pour comparer avec la v1 du TP, utiliser `$env:TP10_FLASK_VARIANT = 'v1'` avant de lancer Flask. Créer un administrateur Django local avec `manage.py createsuperuser` pour consulter l’historique. L’API et les serveurs HTTP sont configurés pour une démonstration locale. Expo accepte `EXPO_PUBLIC_API_URL` pour choisir le serveur de démonstration selon la plateforme.

## Vérifications

~~~powershell
$env:TP10_DB = Join-Path ([IO.Path]::GetTempPath()) ('tp10-' + [guid]::NewGuid() + '.sqlite3')
& $python acceptation.py
Remove-Item Env:TP10_DB
node --env-file=.env app_mobile/essai.mjs
npm.cmd --prefix app_mobile test
npm.cmd --prefix app_mobile run build:web
~~~

Pour Docker, arrêter l’API locale sur le port 8000, puis rejouer la validation avec le conteneur.

~~~powershell
docker build -t fraude-api:tp10 .
docker run --rm --name fraude-tp10 -p 127.0.0.1:8000:8000 --read-only --cap-drop ALL --security-opt no-new-privileges --env-file .env fraude-api:tp10
~~~

Le [bilan](bilan-tp10.md) consigne les résultats observés. Les scénarios du sujet sont décrits dans le [dépôt de Zakaria](https://github.com/ZED-abd/TP10_Applications_Web_Flask_Django_Mobile_Windows).
