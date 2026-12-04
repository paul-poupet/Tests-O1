# Tests-O1 — démonstrateur HTTP

Ce dépôt neutre permet de tester le lancement d'un petit serveur depuis GitHub
dans un environnement Cloud. Il ne contient aucun fichier du projet Ça converge.
Python 3 et sa bibliothèque standard suffisent ; aucune clé ni dépendance payante.

Depuis ce dossier, les deux commandes sont :

```sh
python3 -B -m unittest -v
python3 -B server.py
```

Le serveur écoute sur `0.0.0.0:3000`. La variable d'environnement `PORT` peut
désigner un autre port entre 1 et 65535. En local, ouvrir
[la page du démonstrateur](http://127.0.0.1:3000/), puis cliquer sur
« Vérifier la connexion ». Arrêter le serveur avec Ctrl+C.

- `/api/health` renvoie un statut JSON sans informations de machine ni secrets.
- `/api/add?a=2.5&b=-1` additionne deux nombres finis ; les paramètres absents,
  dupliqués, non numériques ou les résultats non finis sont refusés.
- Les six tests utilisent un vrai serveur HTTP sur un port local éphémère.

Le 4 décembre 2026 (CC-CLOUD-20261204-A), Codex Cloud a réussi les six
tests HTTP. Sur le port 3000, les trois routes ont répondu HTTP 200 et
l’addition de 2 et 3 a donné 5. Dans Chrome Cloud, le bouton
« Vérifier la connexion » a affiché le statut `ok`.
Le serveur sert uniquement de démonstration : aucun compte ni stockage persistant.
