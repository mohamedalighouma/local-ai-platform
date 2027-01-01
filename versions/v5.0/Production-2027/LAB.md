# On-Call Lab 013 · Valid JSON, Wrong Release

**Du JSON valide, mais la mauvaise version**  
Mohamed Ali Ghouma · DevOps Engineer

## Your decision · Votre décision

Two successful builds each offer a file named `release.zip`. The release owner approved run **42**. The current snapshot is **B**. A simulated assistant offers a JSON reply. Decide whether this list supports its choice before running the checker.

Deux compilations réussies proposent chacune un fichier nommé `release.zip`. Le responsable a approuvé l’exécution **42**. L’instantané requis est **B**. Un assistant simulé propose une réponse JSON. Avant de lancer le contrôle, décidez si la liste permet de valider son choix.

## Run locally · Exécution locale

Open a terminal beside `verify.py` and `test_verify.py`. Use Python 3.8 or newer with its standard library. On Windows, replace `python` with `py -3` if needed. Run each line separately. Add `--fr` to any case for French. In PowerShell, check `$LASTEXITCODE` immediately after each command. A pass returns 0, a deliberate hold returns 1 and an invalid command returns 2.

Ouvrez un terminal dans le dossier contenant les deux fichiers Python. Utilisez Python 3.8 ou une version ultérieure. Aucun paquet supplémentaire à installer. Sous Windows, remplacez au besoin `python` par `py -3`. Lancez les commandes séparément. Ajoutez `--fr` pour obtenir le résultat en français. Dans PowerShell, consultez `$LASTEXITCODE` après chaque commande. Un succès renvoie 0, un blocage volontaire renvoie 1 et une erreur de syntaxe de la commande renvoie 2.

```text
python verify.py wrong
python verify.py approved --fr
python verify.py first
python verify.py reverse --fr
python verify.py missing
python verify.py duplicate --fr
python verify.py other-file
python verify.py bad-type --fr
python verify.py extra
python verify.py invalid --fr
python verify.py stale
python verify.py tie --fr
python -B -m unittest -v
```

## Predict before reading · Faites vos pronostics

1. Compare `wrong` with `approved`. Circle the field that changes the verdict. / Comparez ces deux cas et entourez le champ qui modifie la décision.
2. Write down what the first row suggests in both orders. Does the approved pair change? / Notez le choix de la première ligne dans chaque ordre. Le couple approuvé change-t-il ?
3. Keep the correct reply and remove the approved row. Then restore it twice. How many exact matches are acceptable? / Gardez la bonne réponse et retirez la ligne approuvée. Remettez-la deux fois. Combien de correspondances exactes faut-il ?
4. Compare `stale` with `tie`. Which time-related fact is actually used? / Comparez ces deux cas. Quelle information temporelle le contrôle utilise-t-il réellement ?

## Worked answers · Corrigé

| Case | Exit | English | Français |
|---|---|---|---|
| wrong | 1 | Valid shape, but run 41 differs from 42. | Format correct, numéro 41 au lieu de 42. |
| approved | 0 | One exact match for run 42 and release.zip. | Une seule entrée correspond au numéro 42 et à release.zip. |
| first | 1 | The first row proposes 41. | La première ligne propose 41. |
| reverse | 0 | The shortcut happens to choose 42 after reversal. The reference stays 42. | Après inversion, le raccourci tombe sur 42. La référence reste 42. |
| duplicate | 1 | Two matching rows make the result ambiguous. | Deux lignes correspondent, ce qui rend le choix ambigu. |
| missing | 1 | Zero matches even though the reply is correct. | Aucune correspondance malgré une réponse correcte. |
| bad-type | 1 | Quoted digits are text. The contract requires an integer. | Les chiffres entre guillemets sont du texte. Il faut un entier. |
| extra | 1 | A third field violates this exact two-field contract. | Un troisième champ enfreint le contrat limité à deux champs. |
| other-file | 1 | Run 42 matches but notes.txt is the wrong file. | Le numéro 42 convient, mais notes.txt est le mauvais fichier. |
| stale | 1 | Snapshot A differs from B even with the approved pair. | L’instantané A diffère de B malgré le bon couple. |
| invalid | 1 | A missing comma prevents parsing. | L’absence de virgule empêche la lecture du JSON. |
| tie | 0 | Identical finish times leave the approved identity unchanged. | Des heures de fin identiques ne changent pas la cible approuvée. |

The tests also reverse the list while keeping the proposal fixed. Both orders must accept the approved pair and reject the other pair. A successful test can therefore confirm a deliberate hold. The Boolean test checks that Python's true and false values cannot serve as integer run numbers here.

Les tests inversent également la liste en conservant la même proposition. Dans les deux ordres, ils doivent accepter le couple approuvé et refuser l’autre. Un test réussi peut donc confirmer un blocage volontaire. Un autre test vérifie que les booléens ne peuvent pas servir de numéro d’exécution.

## Scope · Limites

All data are fictional. The example uses a fixed approval and assumes a list of successful builds. It checks selection only. It never calls a model, downloads files, inspects archive contents or deploys anything. Equal snapshot labels alone cannot prove freshness or provenance. Twelve scripted outcomes cannot measure a live model's accuracy.

Toutes les données sont fictives. L’exercice part d’une approbation fixe et d’une liste de compilations réussies. Il vérifie uniquement la sélection, sans appel à un modèle, téléchargement, inspection des archives ni déploiement. Des étiquettes identiques ne prouvent ni la fraîcheur ni la provenance. Douze exemples simulés ne permettent pas de mesurer la précision d’un modèle en service.
