---
title: "Le risque de change de six devises face à l’euro"
author: "Axel Loukou"
output: html_document
---

## Recalcul sur les séries BCE

Les deux portefeuilles sont rééquilibrés au début du mois. La matrice de covariance utilise les 504 variations antérieures.


``` r
source("model.R")
```

```
## [1]  0.006715059  0.040745049 -0.060726806  0.004151845  0.005861954
## [6]  0.006854095  0.008868383  0.041691868
## [1] -0.012781921  0.044713743 -0.137790434  0.004543258  0.006522357
## [6]  0.007559733  0.009952408 -0.075510092
```

``` r
stopifnot(length(test)==1538,all(diff(dt)>0),length(out$A$path)==72)
rbind(Minimum=A$stats,Equipondere=B$stats)
```

```
##                     [,1]       [,2]        [,3]        [,4]        [,5]
## Minimum      0.006715059 0.04074505 -0.06072681 0.004151845 0.005861954
## Equipondere -0.012781921 0.04471374 -0.13779043 0.004543258 0.006522357
##                    [,6]        [,7]        [,8]
## Minimum     0.006854095 0.008868383  0.04169187
## Equipondere 0.007559733 0.009952408 -0.07551009
```

Les colonnes indiquent le rendement composé annualisé, la volatilité, le repli maximal, les paires VaR et CVaR à 95 puis 99 %, et le rendement cumulé.

## Évolution mensuelle et corrélations


``` r
matplot(days[test][end],cbind(out$A$path,out$B$path),type="l",lty=1,col=c("#2541b2","#00795d"),ylab="Indice 100",xlab="Date")
legend("topleft",c("Minimum","Poids égaux"),col=c("#2541b2","#00795d"),lty=1)
```

``` r
round(cor(x[j,]),2)
```

```
##      USD  GBP  CHF  JPY  CAD  AUD
## USD 1.00 0.19 0.31 0.30 0.55 0.08
## GBP 0.19 1.00 0.12 0.14 0.39 0.46
## CHF 0.31 0.12 1.00 0.46 0.19 0.06
## JPY 0.30 0.14 0.46 1.00 0.10 0.03
## CAD 0.55 0.39 0.19 0.10 1.00 0.56
## AUD 0.08 0.46 0.06 0.03 0.56 1.00
```

## Prévisions de risque


``` r
c(attendu=.01*length(test),minimum=A$hits,reference=B$hits)
```

```
##   attendu   minimum reference 
##     15.38     21.00     21.00
```

``` r
do.call(rbind,A$params)
```

```
##              [,1]       [,2]      [,3]
## 2020 0.0054906589 0.07582598 0.8098404
## 2021 0.0022180966 0.07831716 0.8793471
## 2022 0.0008424324 0.06004218 0.9200015
## 2023 0.0004544345 0.03166621 0.9603069
## 2024 0.0002131186 0.03020040 0.9687556
## 2025 0.0055700426 0.09952814 0.7945912
```

## Frontière de fin de période et stress sur le franc suisse


``` r
plot(front[,1],front[,2],type="b",xlab="Volatilité",ylab="Rendement moyen annualisé")
```

``` r
-0.1*10000*front[1,"CHF"]
```

```
##       CHF 
## -379.2839
```

Le choc de 10 % concerne uniquement la valeur en euros du franc suisse. Les intérêts et les frais ne sont pas inclus.
