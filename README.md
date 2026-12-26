# Financial Market & Portfolio Risk Analytics

[Comparateur interactif](https://aayloukou.github.io/financial-market-portfolio-risk/#comparison) · [English summary](https://aayloukou.github.io/financial-market-portfolio-risk/en.html) · [Calculs exécutés](verification.md)

### Deux stratégies au fil des mois

Base 100 avant 2020. L’écart mesure la différence de valeur cumulée en points d’indice à la date choisie. Surveiller conjointement la volatilité et la concentration. Le franc suisse représente en moyenne 46,11 % de la stratégie optimisée.

Lancer `python3 render.py` depuis la racine pour régénérer les deux pages à partir des résultats enregistrés. Le module `comparison.py` contrôle les agrégats et calcule les écarts avant publication. Le bouton Imprimer / PDF utilise le navigateur.

[Rapport et simulateur en ligne](https://aayloukou.github.io/financial-market-portfolio-risk/) · [Étude R Markdown](etude.Rmd) · [Application Shiny](app.R)

Six devises en euros, de 2015 à 2025. Le test de 2020 à 2025 compare un portefeuille de variance minimale sans vente à découvert et une répartition égale. La volatilité passe de 4,47 % à 4,07 % avec 46,11 % du poids moyen en CHF. La VaR GARCH à 99 % est dépassée 21 fois sur 1 538 séances dans les deux cas.

## Reproduire

Dans R, installer les dépendances puis lancer le tableau de bord depuis la racine.

    install.packages(c("shiny","quadprog","jsonlite","knitr"))
    shiny::runApp(".")

Les données extraites sont incluses. Pour régénérer les analyses et le rapport depuis la racine du dépôt avec R et Python 3.10+ :

    Rscript model.R
    Rscript test.R
    python3 render.py

Le script source.R télécharge à nouveau les cours depuis la BCE si nécessaire. Une actualisation des données nécessite une nouvelle exécution des calculs et une relecture des interprétations avant publication.

## Périmètre

Les rendements sont les variations des valeurs en euros des monnaies étrangères. Ils excluent le portage, les frais et la fiscalité. Les résultats décrivent des scénarios historiques sans ordre de transaction. La frontière finale utilise les 504 dernières variations, tandis que le test historique réestime les poids chaque mois. La VaR dynamique est calculée avant chaque rendement, avec une variance initialisée à sa valeur stationnaire. Les paramètres GARCH annuels dans results.json suivent l’ordre constante, alpha, beta sur rendements en points de pourcentage.

Source • [BCE, cours de référence de l’euro](https://www.ecb.europa.eu/stats/policy_and_exchange_rates/euro_reference_exchange_rates/html/index.en.html), extraits 2015–2025. Sélection, transformation et analyse par Axel Loukou.
