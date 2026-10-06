# Literaturni pregled za tezo o napovedovanju predsedniških volitev v ZDA

## Izvršni povzetek

Najmočnejši del obstoječe literature je na ravni **državnih napovedi** in **kombiniranih napovedi**. Pregledna študija o razvoju volilnega anketiranja pokaže, da ankete v ZDA ostajajo ključne za napovedovanje, razlago volilnega vedenja in kampanjsko strategijo, vendar je njihova točnost občutljiva na izbiro verjetnih volivcev, terensko okno, obravnavo neopredeljenih in druge oblikovne odločitve. Še posebej pomembno je, da različne mere točnosti vodijo do različnih sodb o “dobrem” modelu.

Za samo tezo je najobetavnejša arhitektura **dvostopenjski hibridni pristop**: najprej dobro kalibriran model za dvostrankarski delež glasov na ravni zveznih držav, nato pa okrajni model kot hierarhični podmodel oziroma model ostankov, ki uporablja delno združevanje informacij med okraji in zveznimi državami. Ta sklep je inferenca iz dejstva, da je v literaturi najmočnejša referenčna točka za dinamično Bayesovo napovedovanje na ravni držav, medtem ko uradni odprti podatki sicer obstajajo tudi na ravni okrajev, a je sistematične akademske literature za county-level napovedovanje manj. 

Kot najbolj uporabna podatkovna infrastruktura se kaže kombinacija uradnih in raziskovalnih virov: MIT Election Lab za zgodovinske državne in okrajne izide, ACS za demografijo, BLS LAUS za brezposelnost, BEA za gospodarsko aktivnost po zveznih državah, FEC/OpenFEC za kampanjsko financiranje ter ANES za individualno-ravenjske politične in anketne spremenljivke. Zgodovinski repozitorij FiveThirtyEight je uporaben predvsem kot dokumentirana arhivska plast za pretekle “forecast” izhode in anketne serije, ne pa kot glavni primarni vir. citeturn29view0turn35view3turn36view0turn30view0turn44view0turn60view0turn34view0

Neposredno primerljivih slovenskojezičnih akademskih študij o napovedovanju ameriških predsedniških volitev je malo. Najbližji metodološki slovenski približek, ki ga je bilo mogoče zanesljivo potrditi, je raziskava o napovedovanju političnih nagnjenj v slovenskem parlamentu z razložljivimi modeli strojnega učenja; ta je uporabna predvsem kot metodološki navdih za interpretabilnost, ne kot vsebinsko neposreden predhodnik vaše teme. citeturn55academia6

## Akcijski načrt in raziskovalne teme

Iz priloženega akcijskega načrta je mogoče izluščiti štiri med seboj povezane raziskovalne sklope: **ciljna spremenljivka in prostorska raven** (država/okraj; klasifikacija zmagovalca in regresija deleža glasov), **sklop pojasnjevalnih spremenljivk** (pretekli volilni rezultati, demografija, ekonomija, ankete, kampanjska poraba), **sklop modelov** (logistična regresija, drevesni ansambli, Bayesovski oziroma hierarhični pristopi) ter **sklop evalvacije** (kalibracija, log-loss, AUC, časovno pravilno preverjanje modelov). To je zelo smiseln raziskovalni okvir, ker dobro sledi glavnini mednarodne literature o volilnem napovedovanju in hkrati odpira prostor za sodobnejšo, prostorsko bolj fino granularnost na county ravni. fileciteturn0file0

Tematsko razmerje med nalogami iz akcijskega načrta in literaturo je najbolje razumeti kot verigo od “strukturnih temeljev” proti “signalom kampanje” in nato proti “verjetnostni napovedi in validaciji”:

```mermaid
flowchart TD
    A[Akcijski načrt teze] --> B[Zgodovinski volilni rezultati]
    A --> C[Demografija in socialna struktura]
    A --> D[Ekonomija]
    A --> E[Ankete]
    A --> F[Kampanjska poraba]
    B --> G[Osnovni state-level model]
    C --> G
    D --> G
    E --> H[Hibridni model polls plus fundamentals]
    F --> H
    G --> I[Hierarhični county-level model]
    H --> I
    I --> J[Verjetnostna napoved]
    J --> K[Kalibracija, log-loss, AUC, MAE/RMSE]
    J --> L[Rolling-origin validacija]
```

Takšno mapiranje je skladno z literaturo, ki po eni strani poudarja osrednjo vlogo anket in po drugi strani potrjuje vrednost kombiniranja različnih signalov ter delnega združevanja podatkov, ko je lokalni signal redek ali pristranski. citeturn59view0turn15view3turn26academia1

Spodnja časovnica pokaže, kako se je razvijal “kanon” neposredno uporabnih del za vašo temo, od hierarhične poststratifikacije do sodobnih omrežnih in dinamičnih pristopov:

```mermaid
timeline
    title Ključne objave za zasnovo teze
    1997 : Gelman in Little
         : hierarhična poststratifikacija kot temelj small-area ocenjevanja
    2011 : Hillygus
         : razvoj volilnega anketiranja in viri napak
    2013 : Linzer
         : dinamično Bayesovo napovedovanje po zveznih državah
    2014 : Graefe in sod.
         : kombiniranje napovedi in PollyVote
    2014 : Rothschild, Goel, Gelman, Rivers
         : MRP na nereprezentativnem vzorcu
    2018 : Volkening in sod.
         : dinamični/kompartmentni modeli za volitve
    2022 : Papakyriakopoulos in sod.
         : politično oglaševanje na platformah
    2023 : Evkoski in Pollak
         : razložljivo ML napovedovanje političnih nagnjenj v Sloveniji
    2024 : Nason, Salnikov, Cortina-Borja
         : omrežne časovne vrste za ameriške predsedniške volitve
```

Ta časovnica ni “zgodovina celotnega področja”, ampak izbor najbolj neposredno uporabnih del za konstrukcijo vaše teze. citeturn22view0turn59view0turn15view3turn26academia1turn16academia4turn43academia1turn55academia6turn16academia1

## Metoda iskanja literature

Iskanje je bilo vodeno po načelu **najprej originalni članek ali uradna dokumentacija**, šele nato sekundarni ali povzemalni vir. Prednost so imeli recenzirani članki, knjige in raziskovalne zbirke na straneh uradnih založnikov ter univerzitetnih/raziskovalnih repozitorijev; ko je bil odprti dostop omejen, so bile uporabljene zanesljivo dostopne metapodatkovne strani, uradni DOI-ji ali avtorski odprti preprinti. Za podatkovne vire so bili uporabljeni izključno uradni viri ali repozitoriji raziskovalnih laboratorijev. citeturn15view3turn59view0turn29view0turn35view3turn36view0turn30view0turn44view0turn60view0

Vključitveni kriteriji so bili trije. Prvič, vir je moral neposredno obravnavati napovedovanje predsedniških volitev v ZDA, volilne ankete, small-area/model-based ocenjevanje, politično geografijo ali uradne podatkovne vire za demografijo, gospodarstvo in kampanjsko financiranje. Drugič, vir je moral prispevati bodisi **teoretični okvir** bodisi **operacionalizacijo spremenljivk** bodisi **metodološko rešitev** za eno od nalog iz akcijskega načrta. Tretjič, pri dopolnilnih virih sem prednost dal tistim, ki jih je mogoče reproducibilno uporabiti v empiričnem delu teze. fileciteturn0file0

Izločeni so bili predvsem novinarski “horse-race” komentarji brez metodološke transparentnosti, kratki blogerski zapisi brez dokumentiranih podatkov ter politično motivirani komentarji. Izjema je zgodovinski repozitorij FiveThirtyEight, ki je uporaben zaradi objavljenih podatkovnih datotek in opisov stolpcev, ne pa kot normativni metodološki standard sam po sebi. citeturn34view0turn33view0

Pri slovenskih zadetkih je bilo merilo strožje: v pregled sem vključil le takšne vire, ki so dejansko dodajali metodološko vrednost za vašo temo. Rezultat je, da je slovenski del korpusa ožji in bolj posreden; njegova vloga je predvsem v podpori interpretabilnosti modelov strojnega učenja, ne pa v neposrednem state/county napovedovanju ameriških volitev. citeturn55academia6

## Tematski pregled literature

Prvi tematski blok je **anketiranje in signal kampanje**. Hillygus pokaže, da imajo ankete v ameriških predsedniških volitvah tri funkcije: napovedovanje izida, razlago volilnega vedenja in usmerjanje kampanj. Za vašo tezo je najpomembnejši njen poudarek, da napaka ni le stvar velikosti vzorca, temveč tudi definicije verjetnega volivca, obravnave neopredeljenih, časa terenskega zbiranja in metodološke transparentnosti. To neposredno podpira odločitev iz akcijskega načrta, da mora biti validacija časovno pravilna in da ne smete uporabljati informacij, ki v trenutku napovedi še niso obstajale. citeturn59view0

Drugi blok je **kombiniranje napovedi**. PollyVote je v literaturi pomemben zato, ker ne stavi vsega na en sam model, ampak združuje ankete, napovedne trge, ekspertne ocene, politično-ekonomske modele in indeksne modele. Povzetek rezultatov za leto 2012 izrecno poroča, da je kombinirani pristop dosegal večjo točnost od posameznih komponent in da so bili dobitki v točnosti največji zgodaj v kampanji, ko je negotovost najvišja. Če vaša teza primerja klasične statistične pristope z ML, je to močan argument, da naj bo “kombinirani baseline” obvezna primerjalna točka. citeturn15view3

Tretji blok je **državna raven in hierarhično glajenje**. V dostopni metapodatkovni verifikaciji se Linzerjev članek v JASA pojavlja kot kanonična referenca za dinamično Bayesovo napovedovanje predsedniških volitev po zveznih državah. Če je cilj akcijskega načrta tudi county-level napoved, je ta literatura pomembna ne zato, ker že rešuje okrajno granularnost, temveč zato, ker ponuja naravno ogrodje: lokalni signal naj bo pogojen z močnejšim, bolje identificiranim state-level procesom. citeturn22view0

Četrti blok je **small-area ocenjevanje in nereprezentativni podatki**. MRP literatura in sorodni prispevki so za vašo temo bistveni, ker lokalne ankete pogosto niso dovolj goste ali reprezentativne. V preprintu *The Mythical Swing Voter* avtorji pokažejo, da je mogoče z ustrezno statistično prilagoditvijo na zelo nereprezentativnem vzorcu Xbox uporabnikov dobiti ocene, ki dobro sledijo standardnim indikatorjem, ter da so mnogi navidezni “premiki” podpore pravzaprav odzivni artefakti. To je najmočnejši argument za to, da navadna county-level regresija brez poststratifikacije in parcialnega združevanja skoraj gotovo ne bo dovolj robustna. citeturn26academia1turn26search0

Peti blok je **dinamično modeliranje in meddržavna odvisnost**. Kompartmentni model volitev pokaže, da je mogoče iz anketnih podatkov zgraditi dinamičen model, ki v nekaterih tekmah deluje primerljivo z uveljavljenimi napovedovalci, hkrati pa drugače kodira negotovost. Novejša literatura o omrežnih časovnih vrstah dodatno opozarja, da stanja “rdečih”, “modrih” in “swing” držav niso povsem neodvisna, temveč lahko kažejo skupinske oziroma skupnostne dinamike. Za tezo to pomeni, da je poleg preprostih neodvisnih state/county modelov smiselno testirati vsaj eno strukturo, ki dovoljuje prostorsko ali omrežno korelacijo. citeturn16academia4turn16academia1

Šesti blok je **spremenljivke demografije, ekonomije in kampanjske porabe**. Operacionalizacijsko je položaj dober: ACS od leta 2005 letno nudi podrobne socialne, demografske, stanovanjske in ekonomske podatke; LAUS daje mesečne in letne podatke o zaposlenosti, brezposelnosti in delovni sili za države, okraje in metropolitanska območja; GDP by State pri BEA ponuja državno raven gospodarske aktivnosti; FEC pa objavlja podatke o zbiranju in porabi sredstev, kandidatih, odborih, bulk-datotekah in povezavi do OpenFEC API. Slabost je, da je kampanjsko porabo težje geografsko pripisati okrajem kot pa demografijo ali zgodovinske rezultate, zato jo je v prvi verziji modela smiselno obravnavati kot dodaten ali robustnostni sklop spremenljivk, ne kot jedro specifikacije. citeturn35view3turn36view0turn30view0turn44view0turn44view1turn43academia1

Sedmi blok je **slovenski metodološki transfer**. Neposrednega slovenskega korpusa o ameriškem predsedniškem napovedovanju ni veliko, vendar je študija Evkoski–Pollak uporabna zato, ker pokaže, da so razložljivi klasični in transformacijski modeli sposobni napovedovati politična nagnjenja iz parlamentarnih transkriptov ter da interpretabilnost ni le “dodatek”, ampak del raziskovalne vrednosti. Če boste v tezo vključili besedilne kovariate, na primer transkripte govorov, oglase ali debate, je to koristen most med vsebinsko politično znanostjo in ML. citeturn55academia6

## Primerjalne tabele

| Študija | Leto | Država | Metoda | Vzorec / podatki | Ključne ugotovitve |
|---|---:|---|---|---|---|
| Hillygus, *The Evolution of Election Polling in the United States* | 2011 | ZDA | pregledna metodološka študija | zgodovina volilnih anket; npr. 975 trial-heat vprašanj v 2008 | Ankete ostajajo ključne, toda napake močno določajo likely-voter modeli, obravnava neopredeljenih, terenski čas in transparentnost. citeturn59view0 |
| Linzer, *Dynamic Bayesian Forecasting of Presidential Elections in the States* | 2013 | ZDA | dinamični Bayesov model | zvezne države; referenčna state-level študija | Kanonična referenca za dinamično napovedovanje po zveznih državah; posebej relevantna kot ogrodje za state-level osnovni model. citeturn22view0 |
| Graefe et al., *Combining Forecasts: An Application to Elections* | 2014 | ZDA | kombiniranje napovedi | ankete, trgi, eksperti, politično-ekonomski in indeksni modeli | Kombiniranje različnih metod je praviloma robustnejše od stave na eno samo metodo. V literaturi deluje kot zelo močan baseline. citeturn15view3 |
| Graefe et al., *Accuracy of Combined Forecasts for the 2012 Presidential Election* | 2014 | ZDA | evaluacija kombiniranega modela | PollyVote 2012 | Kombinirana napoved je v letu 2012 presegla vse posamezne komponente; največji dobitki so bili zgodaj v kampanji. citeturn15view3 |
| Rothschild, Goel, Gelman, Rivers, *The Mythical Swing Voter* | 2014 | ZDA | MRP na nereprezentativnem panelu | Xbox panel 2012 | Po poststratifikaciji so se ocene dobro približale standardnim indikatorjem; velik del navideznih “swingov” je bil posledica odzivnosti, ne dejanske spremembe preferenc. citeturn26academia1 |
| Volkening et al., *Forecasting elections using compartmental models of infection* | 2018 | ZDA | dinamični/kompartmentni model | ankete za predsedniške, senatne in guvernerske tekme 2012 in 2016 | Model dinamičnih prehodov lahko doseže primerljivo uspešnost kot uveljavljeni forecasterji ter ponuja drugačen pogled na negotovost. citeturn16academia4 |
| Papakyriakopoulos et al., *How Algorithms Shape the Distribution of Political Advertising* | 2022 | ZDA | analiza političnega digitalnega oglaševanja | >800.000 oglasov in 2,5 milijona videov o volitvah 2020 | Platforme same oblikujejo distribucijo političnih oglasov; to pomeni, da “campaign spending” ni čista vhodna spremenljivka, ampak je posredovana z algoritmi in nepopolnimi razkritji. citeturn43academia1 |
| Evkoski in Pollak, *Understanding Political Leanings in the Slovenian Parliament* | 2023 | Slovenija | klasični ML + transformerji + XAI | transkripti slovenskega parlamenta 2014–2020 | Razložljivo strojno učenje uspešno napoveduje politična nagnjenja iz besedila; dober metodološki transfer za interpretabilnost in tekstovne kovariate. citeturn55academia6 |
| Nason et al., *Modelling clusters in network time series with an application to presidential elections in the USA* | 2024 | ZDA | omrežne časovne vrste | skupnosti rdečih, modrih in swing držav | Meddržavne odvisnosti niso zanemarljive; skupnostna struktura lahko izboljša razumevanje dinamike med državami. citeturn16academia1 |

| Podatkovni vir | Raven | Obdobje | Kaj prinese | Zakaj je uporaben za tezo |
|---|---|---|---|---|
| MIT Election Lab | država, okraj, precinct | predsedniški izidi 1976–2020 po državah; county returns 2000–2024 | uradno standardizirani volilni izidi | Najboljši primarni temelj za odvisno spremenljivko in za lagirane politične kovariate. citeturn29view0 |
| ACS | država, okraj in nižje geografske ravni | od 2005 dalje | demografija, izobrazba, dohodek, stanovanjski in socialni profil | Glavni vir za strukturne in poststratifikacijske spremenljivke. citeturn35view3 |
| BLS LAUS | država, okraj, metro, mesta | mesečno in letno | zaposlenost, brezposelnost, delovna sila | Ključni operativni vir za lokalne gospodarske indikatorje. citeturn36view0 |
| BEA GDP by State | država | četrtletno/letno | realni GDP po državah in metodologija | Uporaben za state-level gospodarske indikatorje in za hibridne modele “fundamentals + polls”. citeturn30view0 |
| FEC / OpenFEC | kandidat, odbor, volitve | tekoče in zgodovinsko | raising, spending, bulk data, OpenFEC API | Najboljši uradni vir za kampanjsko financiranje; geografska pripisljivost ostaja metodološki izziv. citeturn44view0turn44view1 |
| ANES | individualna raven | 1948–danes | politične preference, vprašanja javnega mnenja, bibliografija, orodja | Uporabno za teorijsko utemeljitev, testiranje mikro-mehanizmov in robustnostne analize. citeturn60view0 |
| FiveThirtyEight historical repo | država, nacionalna raven | zlasti 2020 | poll averages, state toplines, forecast steps, economic index | Dober arhivski vir za replikacijo preteklih modelskih signalov, ne pa nadomestek za uradne izide. citeturn34view0turn33view0 |

## Priporočene reference z anotacijami

Spodnji seznam združuje **jedrne akademske reference** in **dopolnilne uradne vire**, ki jih je smiselno neposredno vključiti v pregled literature in/ali v empirični del teze.

| Oznaka | Referenca | Kratka anotacija |
|---|---|---|
| R1 | Hillygus, D. Sunshine. *The Evolution of Election Polling in the United States* (2011). citeturn59view0 | To je najbolj uporabna pregledna študija za uvodni del teoretičnega okvira o anketah. Jasno pokaže, zakaj samo “več anket” ni dovolj: ključni so likely-voter modeli, obravnava neopredeljenih, čas merjenja in metodološka transparentnost. |
| R2 | Linzer, Drew A. *Dynamic Bayesian Forecasting of Presidential Elections in the States* (2013). citeturn22view0 | To je referenčna state-level študija, ki jo morate v tezi obravnavati kot kanonični primer Bayesovega verjetnostnega napovedovanja. Tudi če bo vaš končni model bolj ML-usmerjen, je Linzer nujen za literarni most med politično znanostjo in probabilističnim modeliranjem. |
| R3 | Graefe, Armstrong, Jones, Cuzán. *Combining Forecasts: An Application to Elections* (2014). citeturn15view3 | Ključno delo za argument, da je kombiniranje napovedi pogosto boljšI baseline od posamezne “najpametnejše” metode. Zelo koristno bo za razpravo, zakaj je smiselno primerjati ne le posamezne modele, temveč tudi hibridne ansamble. |
| R4 | Graefe, Armstrong, Jones, Cuzán. *Accuracy of Combined Forecasts for the 2012 Presidential Election: The PollyVote* (2014). citeturn15view3 | Ta članek je posebej uporaben za empirični del, ker poroča o dejanski primerjavi komponent in skupnega modela. Pomaga tudi pri argumentu, da je zgodnja kampanja drugačna od pozne kampanje in da se relativna vrednost signalov skozi čas spreminja. |
| R5 | Rothschild, Goel, Gelman, Rivers. *The Mythical Swing Voter* (2014). citeturn26academia1 | Najboljši odprto dostopen vir za obrambo uporabe MRP oziroma poststratifikacije na nereprezentativnih podatkih. Zelo relevanten je za situacije, ko lokalnih anket ni dovolj ali so močno pristranske. |
| R6 | Volkening, Linder, Porter, Rempala. *Forecasting elections using compartmental models of infection* (2018). citeturn16academia4 | Metodološko nekonvencionalno, a uporabno delo. Priporočam ga kot dopolnilni vir za razdelek o alternativnih dinamičnih modelih in o tem, kako različne formalizacije negotovosti vodijo do različnih napovednih režimov. |
| R7 | Nason, Salnikov, Cortina-Borja. *Modelling clusters in network time series with an application to presidential elections in the USA* (2024). citeturn16academia1 | Dober sodoben dodatek za razpravo o prostorsko-časovni odvisnosti med državami. Ne priporočam, da iz tega naredite osrednji model teze, priporočam pa, da ga vključite kot dokaz, da predpostavka neodvisnosti držav ni samoumevna. |
| R8 | Papakyriakopoulos, Tessono, Narayanan, Kshirsagar. *How Algorithms Shape the Distribution of Political Advertising* (2022). citeturn43academia1 | Ta članek je pomemben predvsem zato, ker pokaže, da “poraba za oglase” ni ista stvar kot “dejanska distribucija političnega signala”. Uporaben je kot opozorilo pri operacionalizaciji kampanjske porabe in pri pisanju omejitev raziskave. |
| R9 | Evkoski, Pollak. *Understanding Political Leanings in the Slovenian Parliament* (2023). citeturn55academia6 | Najbolj uporaben slovenski kontekstualni vir, ki sem ga našel. Ni neposreden predhodnik vašega problema, je pa zelo dober most za razpravo o razložljivem strojnem učenju, tekstovnih značilnicah in politični interpretabilnosti modelov. |
| R10 | MIT Election Lab, *Data* in zlasti *U.S. President 1976–2020* ter *County Presidential Election Returns 2000–2024*. citeturn29view0 | To ni članek, temveč temeljna podatkovna referenca. Brez nje je empirični del teze na state/county ravni težko narediti reproducibilno in pregledno. |
| R11 | U.S. Census Bureau, *American Community Survey*. citeturn35view3 | Glavni uradni vir za demografske in socialno-ekonomske kovariate. Posebej pomemben je tudi za morebitno poststratifikacijo oziroma konstruiranje lokalnih strukturnih profilov. |
| R12 | U.S. Bureau of Labor Statistics, *Local Area Unemployment Statistics*. citeturn36view0 | To je najbolj neposreden uradni vhod za lokalne gospodarske razmere. Priporočam, da ga uporabite za eno glavno in eno alternativno operacionalizacijo ekonomskega ozadja. |
| R13 | U.S. Bureau of Economic Analysis, *GDP by State*. citeturn30view0 | Dober državni ekonomski dodatek za state-level sloj modela. Posebej uporaben je, če želite testirati, ali gospodarski signali izboljšajo napoved bolj zgodaj v kampanji kot pozno. |
| R14 | Federal Election Commission, *Campaign finance data* / OpenFEC. citeturn44view0turn44view1 | Primarni uradni vir za zbrane in porabljene zneske, profile kandidatov in bulk-datoteke. Priporočam ga kot dopolnilni sklop spremenljivk, ne kot jedro baseline modela, ker je geografska preslikava porabe v volilni signal metodološko zahtevna. |
| R15 | ANES, *American National Election Studies*. citeturn60view0 | Najuporabnejša uradna individualna podatkovna infrastruktura za teorijsko sidranje in mikro-ravenjsko preverjanje predpostavk. Uporabite jo predvsem za del o volilnem vedenju in za utemeljitev izbire anketnih spremenljivk. |
| R16 | FiveThirtyEight historical repo, *election-forecasts-2020*. citeturn34view0 | Uporabno kot dokumentiran zgodovinski repozitorij modelnih izhodov, stolpcev in pomožnih serij. Dober je za replikacijske primerjave, ni pa nadomestek za uradne rezultate ali za recenzirano metodologijo. |
| R17 | Chen, Deb, Ferrara. *#Election2020: The First Public Twitter Dataset on the 2020 US Presidential Election* (2020). citeturn43academia2 | Ta referenca je smiselna samo, če boste dejansko dodali digitalne ali tekstovne kovariate. Kot dopolnilni vir pokaže, da je mogoče izdelati bogat spremljevalni podatkovni sloj za časovno dinamiko kampanje. |

Seznam stabilnih URL-jev za zgornje reference:

```text
R1  https://academic.oup.com/poq/article/75/5/962/1830219
R2  https://doi.org/10.1080/01621459.2012.737735
R3  https://doi.org/10.1016/j.ijforecast.2013.02.005
R4  https://doi.org/10.1017/S1049096514000341
R5  https://arxiv.org/abs/1406.7581
R6  https://arxiv.org/abs/1811.01831
R7  https://arxiv.org/abs/2401.09381
R8  https://arxiv.org/abs/2206.04720
R9  https://arxiv.org/abs/2305.04631
R10 https://electionlab.mit.edu/data
R11 https://www.census.gov/programs-surveys/acs
R12 https://www.bls.gov/lau/
R13 https://www.bea.gov/data/gdp/gdp-state
R14 https://www.fec.gov/data/
R15 https://electionstudies.org/
R16 https://github.com/fivethirtyeight/data/tree/master/election-forecasts-2020
R17 https://arxiv.org/abs/2010.00600
```

## Priporočeni naslednji koraki za tezo

Najbolj smiselna raziskovalna vprašanja so tri. Prvo: **katera kombinacija strukturnih, anketnih in finančnih spremenljivk najbolje napoveduje dvostrankarski delež glasov na ravni držav in okrajev?** Drugo: **ali hierarhični model, ki county-level napovedi veže na state-level signal, izboljša točnost in kalibracijo glede na “flat” modele?** Tretje: **kako zgodaj pred volitvami hibridni model začne sistematično presegati baseline samo iz zgodovinskih in strukturnih spremenljivk?** Ta vprašanja neposredno sledijo vaši akcijski logiki in so dobro podprta z literaturo o anketah, kombiniranju napovedi in small-area modeliranju. fileciteturn0file0turn59view0turn15view3turn26academia1

Po metodološki plati priporočam naslednji dizajn. Osnovni model naj bo **state-level regresija dvostrankarskega deleža glasov** z zgodovinskimi izidi, ACS, LAUS/BEA in po potrebi FEC na državni ravni. Drugi sloj naj bo **county-level hierarhični model**, ki modelira odstopanje okraja od napovedi njegove zvezne države; ta korak je najbolj skladen z razpoložljivo literaturo in z dejstvom, da so uradni rezultati po okrajih bogati, medtem ko je anketni signal lokalno redkejši. citeturn29view0turn35view3turn36view0turn30view0turn44view0turn22view0turn26academia1

Za primerjavo modelov priporočam štiri družine: **regularizirana linearna/logistična regresija**, **gradient boosting**, **random forest** in **Bayesovski hierarhični model**. AUC je primeren za nalogo “zmagovalec/poraz”, a ne zadostuje, če je vaš substantive cilj delež glasov; zaradi opozorila literature, da so sodbe o točnosti odvisne od izbranega kriterija, k AUC in log-loss obvezno dodajte vsaj MAE/RMSE za delež glasov ter eksplicitno preverjanje kalibracije verjetnosti. To ni le tehnična dopolnitev, temveč vsebinsko jedro dobrega volilnega napovedovanja. citeturn59view0turn15view3

Za validacijo je najbolj primeren **rolling-origin** oziroma “leave-one-election-cycle-out” pristop. V praksi to pomeni, da model za volitve v letu *t* uporablja samo podatke, ki bi jih resnično lahko imeli pred letom *t*; pri anketah to pomeni tudi ločene časovne prereze, denimo T-180, T-90 in T-30 dni. S tem se neposredno izognete informacijskemu uhajanju, ki ga vaš akcijski načrt pravilno prepoznava kot eno ključnih groženj veljavnosti. fileciteturn0file0turn59view0

Kar zadeva podatke, bi minimalni reprodukcijski paket sestavljali: MIT Election Lab za izide, ACS za demografijo, LAUS za lokalni trg dela, BEA za gospodarsko aktivnost, FEC/OpenFEC za finance in ANES za teorijsko sidranje anketnih spremenljivk. Če želite ambicioznejši dizajn, lahko dodate arhivske 538 serije ali tekstovne/digitalne kovariate iz javnih podatkovnih nizov, vendar šele po tem, ko pripravite močan, popolnoma transparenten baseline. citeturn29view0turn35view3turn36view0turn30view0turn44view0turn60view0turn34view0turn43academia2

## Odprta vprašanja in omejitve

Neposredno primerljivih **slovenskojezičnih** akademskih del o napovedovanju ameriških predsedniških volitev nisem našel v takšnem obsegu, da bi jih bilo mogoče postaviti ob bok mednarodnemu jedru literature. Zato je slovenski del pregleda nujno ožji in bolj metodološko posreden; najbolj uporaben potrjeni zadetek je študija o političnih nagnjenjih v slovenskem parlamentu. citeturn55academia6

Nekateri klasični članki, zlasti pri starejših založniških straneh, so bili v dostopnem spletnem zajemu potrjeni predvsem prek metapodatkov in DOI-jev, ne pa prek polnih odprtih povzetkov. To ne zmanjšuje njihovega pomena za tezo, pomeni pa, da je pri pisanju končnega dela smiselno še enkrat preveriti originalne PDF-je prek knjižničnega dostopa ali Google Scholarja. citeturn22view0turn15view3

Del sodobnejših metodoloških prispevkov, ki so zelo uporabni za vašo temo, je trenutno odprto dostopen predvsem kot **arXiv** preprint. Zato jih priporočam kot dopolnilne ali inovacijske reference, ne pa kot edino oporo za osrednje teoretske trditve. citeturn16academia1turn16academia4turn43academia1turn55academia6