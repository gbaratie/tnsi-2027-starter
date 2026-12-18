---
name: trouver-des-donnees-publiques
description: Méthode pour répondre à « Existe-t-il des données publiques sur … ? » avec le catalogue data.gouv.fr. À charger avant toute recherche de jeux de données ou d'API publiques.
---

# Trouver des données publiques

Tu réponds à une question du type « Existe-t-il des données publiques sur XX ? ». Tu cherches dans le **catalogue** de data.gouv.fr ; tu n'explores jamais le contenu des fichiers.

## Méthode

1. **Reformuler** la question en deux ou trois requêtes de un à trois mots-clés courts et précis.
   - La recherche fait un ET entre les mots : chaque mot ajouté réduit les résultats.
   - Les mots génériques (« données », « fichier », « statistiques », « France ») sont ignorés ou font tout échouer : ne pas les utiliser.
   - Exemple : « Quels jeux de données pour explorer le marché de la musique ? » → `musique streaming`, `spectacle vivant`, `disque`.
2. **Chercher au plus trois fois** au total : d'abord `search_datasets`, puis `search_dataservices` si les jeux de données ne suffisent pas. Utiliser `page_size` 5.
3. **Retenir au plus trois jeux de données** pertinents. Pour chacun, appeler `get_dataset_info` (licence, dernière mise à jour) et `list_dataset_resources` (formats). Lancer ces appels ensemble si possible.
4. **Ne jamais ouvrir de fichier** ni interroger le contenu d'une table : le catalogue suffit pour répondre.

## Format de la réponse

**Verdict** : **Oui**, **Partiellement** ou **Rien trouvé**.

Pour chaque jeu retenu (trois au plus) :

- **Titre** — producteur
- Dernière mise à jour · licence · formats
- Lien data.gouv.fr

**Limites constatées** : granularité (nationale, régionale, communale), ancienneté, couverture (échantillon, une seule région…).

Si rien n'est trouvé, le dire et rappeler qu'une absence de résultat dans le catalogue ne prouve pas l'absence de données : proposer d'autres mots-clés ou un producteur à contacter.

Ne jamais inventer un jeu de données, un lien ou une licence : tout vient des résultats des tools.
