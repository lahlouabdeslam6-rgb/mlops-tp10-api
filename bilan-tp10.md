# Bilan du TP10 · Groupe 5IASD G6

| Vérification | Observation |
|---|---|
| Cas Mme Benali | **0,8899** dans Flask v1 et v2, Django et Expo Web. |
| Contrat REST | Le POST valide renvoie la décision, la probabilité, la version du modèle et la référence. HTTP 401 sans clé et HTTP 422 si le montant vaut −5. |
| Validation Flask | La v1 accepte la valeur numérique −5. La v2 la refuse. Les deux rejettent le texte non numérique. |
| Django et SQLite | Trois cas prédisent 0,8899, 0,0000 et 1,0000. Le formulaire invalide et une indisponibilité simulée de l’API laissent le nombre d’entrées inchangé. |
| CORS | Les origines de test sur 8081 et 8082 sont autorisées (200). L’origine 9999 est refusée (400). |
| Expo | Compilation Web et test navigateur réussis. Six tests du client couvrent le succès, les codes 401, 422 et 429, la perte de connexion et le délai d’attente. |
| Docker | Service exécuté en UID 10001. Les références relevées dans Django et dans le client Expo apparaissent dans le journal du conteneur. |

Le parcours mobile retenu pour les essais est React Native avec Expo Web. Les preuves concernent Windows, le navigateur et Docker local.

[Résultats Web](preuves/web.json) · [Client Expo](preuves/mobile.json) · [Correspondance avec Docker](preuves/trace.json)
