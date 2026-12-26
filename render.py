import json
from pathlib import Path
r=json.load(open('results.json'))
a,b=r['A'],r['B']
def p(v):return f'{100*v:.2f} %'.replace('.',',')
def tab(h,rows):
 return '<div class="scroll"><table><tr>'+''.join('<th>'+v+'</th>' for v in h.split('|'))+'</tr>'+''.join('<tr>'+''.join(f'<td>{x}</td>' for x in row)+'</tr>' for row in rows)+'</table></div>'
def chart(k):
 v=a[k]+b[k];lo=min(v);hi=max(v)
 def Y(v):return 210-190*(v-lo)/(hi-lo)
 s='<svg viewBox="0 0 760 250" role="img" aria-label="'+('Indices mensuels' if k=='path' else 'Volatilité GARCH')+'">'
 for j in range(5):
  y=lo+(hi-lo)*j/4
  s+=f'<path d="M66 {Y(y)} H740" stroke="#dee6f1"/><text x="5" y="{Y(y)+5}">{y:.1f}</text>'
 for i in range(6):s+=f'<text x="{64+114*i}" y="242">{2020+i}</text>'
 for series,col in [(b,'#00795d'),(a,'#2541b2')]:
  pts=' '.join(f'{66+674*i/71},{Y(x)}' for i,x in enumerate(series[k]))
  s+=f'<polyline points="{pts}" stroke="{col}" fill="none" stroke-width="3"/>'
 return s+'</svg>'
measures=['Taux composé annualisé','Volatilité annuelle','Repli maximal','VaR 95 %','CVaR 95 %','VaR 99 %','CVaR 99 %','Variation cumulée']
stats=tab('Indicateur|Variance minimale|Poids égaux',[[k,p(u),p(v)] for k,u,v in zip(measures,a['stats'],b['stats'])])
assets=r['assets']
ind=tab('Devise|Rendement annualisé|Volatilité|Repli maximal|Poids moyen optimisé',[[k,p(t[0]),p(t[1]),p(t[2]),p(w)] for k,t,w in zip(assets,r['individual'],a['weights'])])
corr=tab('Corrélations|'+'|'.join(assets),[[k]+[f'<span style="display:block;padding:7px;background:rgba(61,220,151,{abs(x)*.64})">{x:.2f}</span>' for x in row] for k,row in zip(assets,r['corr'])])
annual=tab('Année|Variance minimale|Poids égaux',[[i+2020,p(x),p(y)] for i,(x,y) in enumerate(zip(a['year'],b['year']))])
css="""*{box-sizing:border-box}body{max-width:980px;margin:auto;padding:3%;font:17px/1.6 system-ui;color:#0b1640}header{background:#0b1640;padding:5%;border-top:6px solid #3ddc97;color:white}h1{font-size:clamp(34px,5vw,56px);line-height:1.04;max-width:780px}small{color:#66efbe;letter-spacing:1px}nav,section{display:flex;flex-wrap:wrap;gap:14px;margin:20px 0}article{flex:1;background:#edf3ff;min-width:170px;padding:18px}strong,output{font-size:clamp(22px,3vw,30px);display:block;font-weight:bold}h2{font-size:28px;line-height:1.2;color:#2541b2;margin-top:2em}a{color:#2541b2}aside{background:#e2fff4;border-left:5px solid #139270;padding:18px}.scroll{overflow:auto}table{border-collapse:collapse;width:100%;font-size:15px;font-variant-numeric:tabular-nums}th,td{text-align:right;padding:9px;white-space:nowrap;border-bottom:1px solid #dee5ee}th:first-child,td:first-child{text-align:left}th{background:#edf3ff}tr:hover{background:#edf9ff}footer{margin-top:42px;font-size:15px;border-top:2px solid #0b1640}label{flex:1;font-size:15px;min-width:175px}select,input{display:block;width:100%;margin-top:6px;padding:9px;font:inherit;color:#0b1640}svg{width:100%;fill:#0b1640}summary{cursor:pointer;padding:12px;background:#edf3ff}.legend{color:#2541b2;font-weight:bold}.legend span{color:#00795d}#weights{display:flex;flex-wrap:wrap;gap:9px}#weights div{flex:1;padding:10px;background:#edf3ff;min-width:95px}"""
js="""const f=DATA,names=['USD','GBP','CHF','JPY','CAD','AUD'],el=k=>document.getElementById(k),pc=x=>(100*x).toFixed(2).replace('.',',')+' %',eur=x=>x.toLocaleString('fr-FR',{style:'currency',currency:'EUR'});
function draw(){
 let row=f[+el('idx').value],i=names.indexOf(el('fx').value),v=+el('shock').value,c=Math.max(0,+el('capital').value)*v/100;
 el('point').textContent='Volatilité '+pc(row[0])+' • rendement moyen annualisé '+pc(row[1]);
 el('weights').innerHTML=names.map((k,j)=>'<div>'+k+'<br><b>'+pc(row[j+2])+'</b></div>').join('');
 el('loss').textContent=eur(c*(i<0?1:row[i+2]));el('ref').textContent=eur(c*(i<0?1:1/6));el('level').textContent=v+' %';
 let x=m=>80+620*(m[0]-f[0][0])/(f[40][0]-f[0][0]),y=m=>190-155*(m[1]-f[0][1])/(f[40][1]-f[0][1]);
 el('curve').innerHTML='<path d="M80 20 V190 H720" stroke="#b1bfd0" fill="none"/><polyline fill="none" stroke="#2541b2" stroke-width="4" points="'+f.map(m=>x(m)+','+y(m)).join(' ')+'"/><circle fill="#008862" r="8" cx="'+x(row)+'" cy="'+y(row)+'"/><text x="5" y="40">'+pc(f[40][1])+'</text><text x="2" y="182">'+pc(f[0][1])+'</text><text x="78" y="218">'+pc(f[0][0])+'</text><text x="645" y="218">'+pc(f[40][0])+'</text><text x="300" y="218">Volatilité annuelle</text>';
}
document.querySelectorAll('input,select').forEach(e=>e.oninput=draw);draw()""".replace('DATA',json.dumps(r['front']))
legend='<p class="legend">━ Variance minimale　<span>━ Poids égaux</span></p>'
s=f"""<!doctype html><html lang="fr"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Risque de change • Axel Loukou</title><style>{css}</style>
<header><small>AXEL LOUKOU　 /　 MARCHÉS FINANCIERS　 /　 05</small><h1>Six devises face à l’euro : peut-on réduire les pertes ?</h1>Analyse de portefeuille en R • Cours de la BCE de 2015 à 2025 • Test de 2020 à 2025</header>
<nav><a href="#perf">Performance</a><a href="#corr">Diversification</a><a href="#risk">Risque extrême</a><a href="#stress">Simulateur</a><a href="#method">Méthode</a></nav>
<section><article><strong>{p(a['stats'][1])}</strong>volatilité optimisée</article><article><strong>{p(b['stats'][1])}</strong>volatilité à poids égaux</article><article><strong>{p(a['stats'][2])}</strong>repli maximal optimisé</article></section>
<aside>La variance minimale réduit la volatilité de {p(1-a['stats'][1]/b['stats'][1])} en valeur relative. Le franc suisse représente toutefois {p(a['weights'][2])} du portefeuille en moyenne. Une diversification apparente sur six monnaies peut donc masquer une forte exposition à une seule devise.</aside>
<h2 id="perf">01　Que deviennent 100 € exposés au change ?</h2>
<p>Chaque mois, la stratégie de Markowitz minimise la variance d’après les 504 dernières variations disponibles. L’autre répartit l’exposition en six parts égales. Les poids évoluent librement entre deux rééquilibrages. Aucune vente à découvert ni aucun levier.</p>
{legend}{chart('path')}
<p>Indice 100 juste avant 2020, observations de fin de mois. Les deux valeurs finales atteignent respectivement {a['path'][-1]:.2f} et {b['path'][-1]:.2f}. Les mesures de perte sont calculées sur les données quotidiennes.</p>{stats}
<details><summary>Variations par année civile</summary>{annual}</details>
<h2 id="corr">02　Où se concentre le risque ?</h2>
<p>Dollar américain, livre sterling, franc suisse, yen, dollar canadien et dollar australien. Chaque devise est valorisée en euros. Les poids moyens sont ceux du test historique.</p>
{ind}<h3>Corrélations des variations quotidiennes</h3>{corr}
<p>Une corrélation proche de 1 indique des variations souvent synchronisées. La couleur mesure l’intensité absolue du lien. L’allocation mobilise un volume annuel moyen de rééquilibrage de {p(a['turn'])}, contre {p(b['turn'])} à poids égaux, mesuré par la demi-somme des écarts absolus de poids. Les frais pourraient réduire l’avantage observé.</p>
<h2 id="risk">03　Combien perd-on pendant les pires séances ?</h2>
<p>Pour 10 000 € exposés, la VaR historique à 99 % de la stratégie optimisée vaut {a['stats'][5]*10000:.2f} € sur une séance. Au-delà de ce seuil, la perte moyenne atteint {a['stats'][6]*10000:.2f} € (CVaR). La VaR ne fixe donc pas de perte maximale.</p>
<h3>Volatilité conditionnelle annualisée en % • GARCH(1,1)</h3>{legend}{chart('vol')}
<p>Le modèle estime chaque jour une variance à partir d’une constante, du carré de la variation précédente et de la variance précédente. Les paramètres sont réestimés au début de chaque année sur les 504 observations antérieures. Le graphique restitue la dernière prévision de chaque mois.</p>
<aside>Avec une VaR dynamique gaussienne à 99 %, on attend environ {r['test']*.01:.1f} dépassements sur {r['test']} séances. On en observe {a['hits']} pour la variance minimale et {b['hits']} pour les poids égaux. Les pertes franchissent le seuil plus souvent que prévu. Ce comptage seul ne suffit pas pour rejeter le modèle. Une loi de Student et un test d’indépendance des dépassements seraient utiles.</aside>
<h2 id="stress">04　Tester la frontière efficiente</h2>
<p>Cette expérience utilise seulement les 504 dernières variations disponibles fin 2025. Elle est distincte du test historique. Chaque point minimise la variance pour une cible de rendement moyen. Le curseur commence au minimum de variance. L’axe vertical indique le rendement arithmétique annualisé sur cette fenêtre.</p>
<svg id="curve" role="img" aria-label="Frontière efficiente de Markowitz" viewBox="0 0 760 235"></svg>
<label>Point de la frontière<input type="range" min="0" max="40" value="0" id="idx"></label><p id="point"></p><div id="weights"></div>
<h3>Simuler une variation instantanée</h3><section><label>Exposition en euros<input id="capital" type="number" min="0" value="10000"></label><label>Devise touchée<select id="fx"><option>Toutes</option>{''.join('<option '+('selected' if k=='CHF' else '')+'>'+k+'</option>' for k in assets)}</select></label><label>Choc en euros <b id="level"></b><input type="range" id="shock" min="-30" max="30" value="-10"></label></section>
<section><article>Allocation sélectionnée<output id="loss"></output></article><article>Poids égaux<output id="ref"></output></article></section>
<p>Le choc porte sur la valeur en euros de la devise. Les autres cours restent constants. Un choc identique sur les six monnaies touche les deux portefeuilles dans la même proportion. Ces scénarios hypothétiques ne sont pas des prévisions.</p>
<h2 id="method">05　Méthode et limites</h2>
<p>Du {r['start']} au {r['finish']}, {r['n']} dates communes, sans doublons ni cours manquants parmi les lignes retenues. Les cours BCE en unités de devise pour un euro sont inversés avant le calcul des rendements simples. Les jours sans publication ne sont pas interpolés. Écart maximal de {r['maxgap']} jours entre observations. Les années 2015 à 2019 alimentent les fenêtres initiales.</p>
<p>Annualisation sur 252 observations, taux composé pour les performances, volatilité par écart-type. VaR historique par quantile empirique des pertes et CVaR par moyenne au-delà du seuil. GARCH à moyenne nulle pour les prévisions à une séance. Les poids mensuels utilisent uniquement des données antérieures. L’étude isole le change au comptant, sans rémunération des soldes, coûts de conversion, impôts ni couverture. Aucun taux sans risque ou dividende n’est ajouté. Les cours de référence ne sont pas des prix d’exécution.</p>
<footer><p>Axel Loukou • <a href="https://github.com/aayloukou/financial-market-portfolio-risk">Code R, séries et application Shiny</a> • <a href="https://www.ecb.europa.eu/stats/policy_and_exchange_rates/euro_reference_exchange_rates/html/index.en.html">Source : Banque centrale européenne</a>. Extraits transformés et calculs de l’auteur. Étude pédagogique, sans recommandation d’investissement.</p></footer><script>{js}</script></html>"""
Path('docs/index.html').write_text(s)

from comparison import publish
publish()
