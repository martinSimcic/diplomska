# Načrt raziskave: napovedovanje zmagovalca ameriških predsedniških volitev po zveznih državah ali okrožjih

## 1. Delovni naslov

**Napovedovanje zmagovalca ameriških predsedniških volitev na ravni zveznih držav in okrožij z uporabo zgodovinskih rezultatov, demografije, ekonomskih kazalcev, anket in financiranja kampanj**

## 2. Raziskovalno vprašanje

**V kolikšni meri lahko napovemo zmagovalca ameriških predsedniških volitev po zveznih državah ali okrožjih na podlagi zgodovinskih rezultatov, demografije, ekonomskih kazalcev, anket in financiranja kampanj?**

Raziskava bi primerjala napovedno moč različnih skupin spremenljivk in ugotovila, katere vrste podatkov največ prispevajo k pravilni napovedi zmagovalca.

## 3. Cilji raziskave

Glavni cilj je zgraditi statistični oziroma strojno-učeči model, ki za posamezno zvezno državo ali okrožje napove, ali bo na predsedniških volitvah zmagal demokratski ali republikanski kandidat.

Podcilji:

1. Zbrati in povezati podatke o predsedniških volitvah, demografiji, ekonomiji, anketah in financiranju kampanj.
2. Zgraditi več modelov z različno kompleksnostjo.
3. Primerjati modele glede na točnost, AUC, log-loss in kalibracijo verjetnosti.
4. Ugotoviti, katere skupine spremenljivk najbolj izboljšajo napoved.
5. Napisati znanstveni članek, ki predstavi podatke, metodo, rezultate, omejitve in interpretacijo.

## 4. Raziskovalne hipoteze

**H1:** Zgodovinski volilni rezultati so najmočnejši posamezni napovednik prihodnjega zmagovalca.

**H2:** Dodajanje demografskih in ekonomskih kazalcev izboljša napovedno točnost modela v primerjavi z modelom, ki uporablja samo pretekle rezultate.

**H3:** Ankete izboljšajo napoved zlasti na ravni zveznih držav, manj pa na ravni okrožij, kjer je anket manj ali jih sploh ni.

**H4:** Podatki o financiranju kampanj imajo dodatno napovedno vrednost, vendar manjšo kot zgodovinski rezultati, demografija in ankete.

**H5:** Modeli bodo natančnejši na ravni zveznih držav kot na ravni okrožij, ker je na ravni držav več neposrednih anketnih in političnih podatkov.

## 5. Enota analize

Raziskavo je mogoče izvesti na dveh ravneh.

### Možnost A: zvezne države

Vsaka vrstica podatkov predstavlja eno zvezno državo v določenem volilnem letu.

Primer:

| leto | država | zmagovalec | prejšnji rezultat | ankete | demografija | ekonomija | financiranje |
| ---- | ------ | ---------- | ----------------- | ------ | ----------- | --------- | ------------ |

Prednost te ravni je, da so podatki bolj čisti, anket je več, interpretacija pa je lažja.

### Možnost B: okrožja

Vsaka vrstica podatkov predstavlja eno okrožje v določenem volilnem letu.

Prednost te ravni je več opazovanj in bolj podrobna prostorska analiza. Slabost pa je, da so ankete in financiranje kampanj težje neposredno povezljivi z okrožji.

### Priporočilo

Za prvi resen raziskovalni projekt bi začel z **modelom po zveznih državah**, nato pa kot razširitev dodal **okrožni model**. Tako bo projekt izvedljivejši, članek pa bo lahko imel jasno glavno analizo in dodatno robustnostno preverjanje.

## 6. Odvisna spremenljivka

Glavna odvisna spremenljivka:

**winner_democrat**

Vrednost:

* `1`, če je v državi ali okrožju zmagal demokratski kandidat,
* `0`, če je zmagal republikanski kandidat.

Dodatna možna odvisna spremenljivka:

**democratic_vote_share**

To je delež glasov za demokratskega kandidata. Ta pristop omogoča regresijski model, iz katerega nato izpeljemo napoved zmagovalca.

Priporočam, da narediš oboje:

1. klasifikacijski model za zmagovalca,
2. regresijski model za delež glasov.

## 7. Neodvisne spremenljivke

### 7.1 Zgodovinski rezultati

Možne spremenljivke:

* rezultat demokratskega kandidata na prejšnjih volitvah,
* rezultat republikanskega kandidata na prejšnjih volitvah,
* razlika med demokratom in republikancem na prejšnjih volitvah,
* povprečni demokratski delež v zadnjih treh volitvah,
* sprememba rezultata med zadnjima dvema volitvama,
* ali je država oziroma okrožje v preteklosti pogosto menjalo stran.

Primeri:

```text
dem_share_previous
rep_share_previous
margin_previous
avg_dem_share_last_3
swing_previous_to_current
```

### 7.2 Demografija

Možne spremenljivke:

* delež prebivalstva po starostnih skupinah,
* delež prebivalstva z višjo izobrazbo,
* rasna in etnična sestava,
* urbanost oziroma gostota prebivalstva,
* mediani dohodek gospodinjstva,
* delež tujega prebivalstva,
* delež lastnikov stanovanj,
* delež prebivalstva pod pragom revščine.

Primeri:

```text
median_income
college_degree_share
white_share
black_share
hispanic_share
population_density
poverty_rate
median_age
```

### 7.3 Ekonomski kazalci

Možne spremenljivke:

* brezposelnost,
* sprememba brezposelnosti v zadnjem letu,
* rast dohodka,
* inflacija na nacionalni ravni,
* gospodarska rast na nacionalni ravni,
* lokalna stopnja zaposlenosti.

Primeri:

```text
unemployment_rate
unemployment_change
income_growth
national_inflation
national_gdp_growth
```

### 7.4 Ankete

Na ravni zveznih držav:

* povprečje anket za demokrata,
* povprečje anket za republikanca,
* razlika v anketah,
* število anket,
* dnevi od zadnje ankete do volitev,
* uteženo povprečje anket glede na datum in kakovost ankete.

Primeri:

```text
poll_dem_avg
poll_rep_avg
poll_margin
num_polls
days_since_last_poll
```

Na ravni okrožij ankete večinoma ne bodo neposredno dostopne. Lahko uporabiš državno anketno povprečje kot kontekstualno spremenljivko za vsa okrožja v isti državi.

### 7.5 Financiranje kampanj

Možne spremenljivke:

* zbrana sredstva demokratskega kandidata,
* zbrana sredstva republikanskega kandidata,
* poraba kampanje,
* razlika v financiranju,
* število donatorjev,
* delež majhnih donacij,
* poraba po zvezni državi, če je dostopna.

Primeri:

```text
dem_fundraising
rep_fundraising
fundraising_margin
dem_spending
rep_spending
small_donor_share
```

## 8. Zbiranje podatkov

### Glavni viri podatkov

1. **Volilni rezultati**

   * MIT Election Data and Science Lab
   * uradni državni volilni arhivi
   * podatki po državah in okrožjih

2. **Demografija**

   * U.S. Census Bureau
   * American Community Survey

3. **Ekonomija**

   * Bureau of Labor Statistics
   * Bureau of Economic Analysis
   * Federal Reserve Economic Data

4. **Ankete**

   * FiveThirtyEight
   * RealClearPolitics
   * posamezne anketne hiše, če so podatki javno dostopni

5. **Financiranje kampanj**

   * Federal Election Commission
   * OpenFEC API

## 9. Obdelava podatkov

Postopek:

1. Prenesi podatke iz več virov.
2. Poenoti imena zveznih držav in okrožij.
3. Uporabi FIPS kode za povezovanje okrožij.
4. Pretvori vse spremenljivke v primerljivo obliko.
5. Ustvari časovno strukturo: država/okrožje + leto.
6. Odstrani ali imputiraj manjkajoče vrednosti.
7. Standardiziraj numerične spremenljivke.
8. Ustvari dodatne spremenljivke, na primer pretekli volilni trend.
9. Razdeli podatke na učno, validacijsko in testno množico.

Posebno pomembno je, da pri napovedovanju določenega leta ne uporabiš podatkov, ki takrat še niso bili znani. To bi povzročilo uhajanje podatkov oziroma *data leakage*.

## 10. Modeli

### 10.1 Osnovni model

Najprej zgradi preprost model, ki služi kot primerjava.

Primer:

* napoved zmagovalca iz prejšnjih volitev,
* logistična regresija samo s prejšnjim rezultatom.

Ta model odgovori na vprašanje: “Kako dobro lahko napovemo volitve, če predpostavimo, da se politični vzorci ne spremenijo veliko?”

### 10.2 Logistična regresija

Logistična regresija je dobra za znanstveni članek, ker je razložljiva.

Model:

```text
winner_democrat ~ previous_margin + demographics + economy + polls + campaign_finance
```

Prednosti:

* interpretabilnost,
* jasni koeficienti,
* primerna za znanstveno razlago,
* dobra osnovna metoda.

### 10.3 Random Forest

Random Forest lahko ujame nelinearne odnose med spremenljivkami.

Prednosti:

* dobro deluje z veliko spremenljivkami,
* manj občutljiv na posamezne izstopajoče vrednosti,
* omogoča oceno pomembnosti spremenljivk.

Slabost:

* manj razložljiv kot logistična regresija.

### 10.4 Gradient Boosting

Uporabiš lahko modele, kot so:

* XGBoost,
* LightGBM,
* CatBoost,
* sklearn HistGradientBoostingClassifier.

Prednosti:

* pogosto zelo dobra napovedna točnost,
* dobro obravnava kompleksne vzorce,
* primeren za primerjavo z enostavnejšimi modeli.

Slabost:

* večja nevarnost pretiranega prilagajanja,
* težja interpretacija.

### 10.5 Bayesovski ali hierarhični model

Za bolj napredno različico članka lahko uporabiš hierarhični model, kjer so okrožja ugnezdena v zvezne države.

Primer ideje:

```text
county_result ~ national_swing + state_effect + county_demographics + previous_county_result
```

Prednost:

* bolje upošteva strukturo podatkov,
* primeren za politično in prostorsko analizo,
* znanstveno zanimiv.

Slabost:

* zahtevnejša implementacija in razlaga.

## 11. Eksperimentalni načrt

Modele primerjaj postopoma.

### Model 1: samo zgodovinski rezultati

Spremenljivke:

```text
previous_margin
avg_margin_last_3
```

### Model 2: zgodovinski rezultati + demografija

Dodaš:

```text
education
race_ethnicity
income
population_density
age
```

### Model 3: zgodovinski rezultati + demografija + ekonomija

Dodaš:

```text
unemployment
income_growth
inflation
gdp_growth
```

### Model 4: zgodovinski rezultati + demografija + ekonomija + ankete

Dodaš:

```text
poll_margin
num_polls
days_since_last_poll
```

### Model 5: vsi podatki + financiranje kampanj

Dodaš:

```text
fundraising_margin
spending_margin
small_donor_share
```

Tako lahko v članku pokažeš, koliko vsaka skupina podatkov izboljša napoved.

## 12. Vrednotenje modelov

Uporabi več metrik.

### Za klasifikacijo zmagovalca

* accuracy,
* precision,
* recall,
* F1-score,
* ROC-AUC,
* confusion matrix.

### Za verjetnostne napovedi

* log-loss,
* Brier score,
* kalibracijska krivulja.

### Za regresijo deleža glasov

* MAE,
* RMSE,
* R².

Pri volilnem modelu je pomembno, da ne meriš samo pravilnega zmagovalca, ampak tudi kakovost verjetnosti. Model, ki napove 51 % možnosti za demokrata in ima prav, ni enak modelu, ki napove 99 % možnosti in se zmoti.

## 13. Validacija

Priporočena metoda je časovna validacija.

Primer:

1. Učiš model na letih 2000–2012.
2. Testiraš na letu 2016.
3. Učiš na letih 2000–2016.
4. Testiraš na letu 2020.
5. Učiš na letih 2000–2020.
6. Testiraš na letu 2024.

To je bolj realistično kot naključna delitev podatkov, ker v resničnosti vedno napovedujemo prihodnje volitve na podlagi preteklih.

## 14. Interpretacija rezultatov

V članku odgovori na naslednja vprašanja:

1. Kako dobro model napove zmagovalca?
2. Ali so napovedi boljše na ravni držav ali okrožij?
3. Kateri podatki najbolj prispevajo k napovedi?
4. Ali ankete bistveno izboljšajo model?
5. Ali financiranje kampanj doda veliko napovedne vrednosti?
6. Kje se model najpogosteje zmoti?
7. Ali so napake večje v nihajočih državah?
8. Ali model dobro ocenjuje negotovost?

## 15. Vizualizacije

V članku uporabi naslednje grafe:

1. zemljevid dejanskih rezultatov,
2. zemljevid napovedanih rezultatov,
3. zemljevid napak modela,
4. graf pomembnosti spremenljivk,
5. ROC krivuljo,
6. kalibracijsko krivuljo,
7. primerjavo točnosti modelov,
8. scatter plot dejanskega in napovedanega deleža glasov,
9. graf sprememb med volitvami skozi čas.

## 16. Struktura znanstvenega članka

### Povzetek

Na kratko predstavi raziskovalno vprašanje, podatke, metode, glavne rezultate in sklep.

### 1. Uvod

V uvodu pojasni, zakaj je napovedovanje ameriških predsedniških volitev pomembno. Predstavi problem: volitve so odvisne od zgodovinskih političnih vzorcev, demografije, ekonomije, anket in kampanj. Nato predstavi raziskovalno vprašanje in glavne hipoteze.

### 2. Pregled literature

V tem poglavju povzameš obstoječe pristope k volilnemu napovedovanju:

* modeli na podlagi anket,
* ekonomski modeli,
* demografski modeli,
* zgodovinski modeli,
* modeli strojnega učenja,
* prostorska analiza volitev.

### 3. Podatki

Opiši vire podatkov, časovno obdobje, enoto analize, odvisno spremenljivko in neodvisne spremenljivke. Razloži, kako si združil podatke in kako si obravnaval manjkajoče vrednosti.

### 4. Metodologija

Opiši uporabljene modele:

* osnovni model,
* logistična regresija,
* Random Forest,
* Gradient Boosting,
* morebitni hierarhični model.

Razloži tudi validacijo in metrike.

### 5. Rezultati

Predstavi rezultate modelov. Primerjaj, kateri model je najboljši in katere skupine spremenljivk največ prispevajo k izboljšanju napovedi.

### 6. Razprava

Interpretiraj rezultate. Pojasni, zakaj so določene spremenljivke pomembne, kje se model moti in kakšne so politične ali metodološke implikacije.

### 7. Omejitve

Možne omejitve:

* kakovost in primerljivost podatkov skozi čas,
* manjkajoče ankete na ravni okrožij,
* težave pri povezovanju financiranja kampanj z lokalnimi rezultati,
* spremembe meja okrožij,
* majhno število predsedniških volitev,
* nevarnost pretiranega prilagajanja modela.

### 8. Sklep

Povzemi, v kolikšni meri je mogoče napovedati zmagovalca in kateri podatki so pri tem najkoristnejši. Predlagaj nadaljnje raziskave, na primer vključitev socialnih medijev, medijske porabe, migracijskih tokov ali individualnih anketnih podatkov.

## 17. Predlagana tehnična struktura projekta v Pythonu

```text
election_model/
│
├── data/
│   ├── raw/
│   ├── processed/
│   └── external/
│
├── notebooks/
│   ├── 01_data_collection.ipynb
│   ├── 02_data_cleaning.ipynb
│   ├── 03_exploratory_analysis.ipynb
│   ├── 04_modeling.ipynb
│   └── 05_results_visualization.ipynb
│
├── src/
│   ├── collect_data.py
│   ├── clean_data.py
│   ├── features.py
│   ├── train_models.py
│   ├── evaluate.py
│   └── visualize.py
│
├── outputs/
│   ├── figures/
│   ├── tables/
│   └── models/
│
├── paper/
│   ├── manuscript.md
│   ├── references.bib
│   └── figures/
│
├── requirements.txt
└── README.md
```

## 18. Predlagane Python knjižnice

Za podatke:

```text
pandas
numpy
requests
openpyxl
pyarrow
```

Za modeliranje:

```text
scikit-learn
xgboost
lightgbm
statsmodels
pymc
```

Za vizualizacijo:

```text
matplotlib
seaborn
plotly
geopandas
folium
```

Za znanstveni članek:

```text
jupyter
quarto
bibtexparser
```

## 19. Minimalna izvedljiva različica projekta

Če želiš projekt narediti postopoma, začni z manjšo različico:

1. Uporabi samo zvezne države.
2. Uporabi volitve od 2000 do 2024.
3. Uporabi samo zgodovinske rezultate, demografijo in ankete.
4. Zgradi logistično regresijo, Random Forest in Gradient Boosting.
5. Primerjaj rezultate.
6. Nato dodaj financiranje kampanj.
7. Na koncu razširi analizo na okrožja.

## 20. Pričakovani glavni rezultat

Verjetno bo najboljši model kombinacija:

* zgodovinskih rezultatov,
* anket,
* demografskih značilnosti,
* ekonomskih kazalcev.

Pričakujem, da bo financiranje kampanj imelo manjšo dodatno napovedno vrednost, ker je veliko predsedniškega financiranja nacionalnega in ne lokalnega. Vendar je to empirično vprašanje, zato ga je smiselno testirati.

## 21. Možen prispevek članka

Članek lahko prispeva k razumevanju, kateri podatki so najpomembnejši za napovedovanje ameriških predsedniških volitev na različnih geografskih ravneh. Posebej zanimiva bo primerjava med državno in okrožno ravnjo ter analiza, ali sodobni modeli strojnega učenja res bistveno izboljšajo napovedi v primerjavi s preprostimi zgodovinskimi modeli.
