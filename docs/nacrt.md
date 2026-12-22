# Raziskovalni načrt

## Tema in raziskovalno vprašanje

**Delovni naslov:** Večstopenjski statistični sistem za napoved ameriških predsedniških volitev in vrednotenje prispevka posameznih stopenj.

Kako se natančnost napovedi deležev glasov in verjetnosti zmage spremeni, ko modelu iz rezultatov vmesnih volitev dodamo politične, gospodarske in demografske dejavnike? Hipotezo o izboljšanju preverimo na preteklih volitvah. Ciljna napoved je leto 2028.

Ta dokument določa obseg projekta in predlaga metodološke rešitve. Notebook vsebuje napovedni model ter vrednotenje na sedmih zgodovinskih parih volitev.

## Ciljna spremenljivka

Predlagani glavni cilj je demokratski delež med glasovi za demokratskega in republikanskega kandidata: `D / (D + R)`. Republikanski delež je njegov komplement. To ni delež med vsemi oddanimi glasovi; tretje kandidate moramo obravnavati kot omejitev oziroma razširitev.

Napovedujemo 50 zveznih držav in Washington, D.C. Za delitev elektorjev potrebujemo tudi ustrezne okraje Maina in Nebraske. Prostorsko enoto, tip volitev in leto bomo izrecno zapisali.

## M1: osnovni model iz vmesnih volitev

Iz rezultatov vmesnih volitev 2026 ocenimo strankarski nagib držav in osnovni delež glasov za leto 2028. Za izhodišče predlagamo glasove za predstavniški dom, seštete po državah, ne deleža osvojenih sedežev. Senatne in guvernerske rezultate lahko obravnavamo ločeno; brez utemeljitve jih ne mešamo v isti kazalnik.

Izračunamo dvostrankarski delež in relativni nagib glede na nacionalno izhodišče. Prehod iz kongresnega v predsedniški rezultat zahteva izrecno predpostavko ali preslikavo, ocenjeno na starejših podatkih. Kongresni delež sam po sebi še ni predsedniška napoved.

Določimo obravnavo tekmovanj brez kandidata ene stranke, neodvisnih kandidatov, posebnih volitev, drugih krogov in manjkajočih podatkov. Seštevek glasov ne odpravi razlik v udeležbi, ponudbi kandidatov in strukturi okrajev. Za D.C. potrebujemo posebej utemeljeno izhodišče, ker nima primerljivega glasovanja za polnopravnega člana predstavniškega doma.

## M2: dodajanje osnovnih dejavnikov

M1 dopolnimo z rastjo realnega BDP, inflacijo, brezposelnostjo, demografijo, podporo delu predsednika ter statusom stranke oziroma kandidata na oblasti. Za vsak kazalnik določimo prostorsko raven, časovno okno, izračun, datum objave in obravnavo manjkajočih vrednosti. Ankete o izbiri kandidata so predvidene za zaključne scenarije v aplikaciji.

Incumbency loči ponovno kandidaturo predsednika od tega, da njegova stranka že zaseda Belo hišo. Gospodarske kazalnike in podporo predsedniku povežemo s stranko na oblasti, da je smer vpliva med leti primerljiva.

Koeficiente ocenimo na dodatnih starejših ciklih. Štiri izbrane preizkusne volitve ne bodo edina učna množica. Nacionalna vrednost, ponovljena za vse države, ne ustvari dodatnih neodvisnih nacionalnih opazovanj.

## Negotovost in verjetnost zmage

M1 in M2 obravnavamo na primerljiv način. Iz napovedanega deleža in porazdelitve napovedne napake ocenimo `P(delež D > 0,5)` in napovedne intervale.

Napako in parametre ocenimo le na podatkih, dovoljenih za učenje. Ločeno opišemo negotovost podatkov, parametrov in prihodnjega izida. »Gotovost zmage« v rezultatih pomeni ocenjeno verjetnost, brez obljube gotovega izida.

## Monte Carlo elektorskega kolegija

Simuliramo skupne scenarije rezultatov, jih pretvorimo v elektorje in zabeležimo zmage D, zmage R ter scenarije brez večine. Predlagana napaka vsebuje skupno nacionalno, po potrebi regionalno in lokalno komponento. Neodvisno žrebanje držav je lahko primerjalna poenostavitev.

Uporabimo razdelitev elektorjev za posamezno leto in pravila Maina ter Nebraske. Trenutna razdelitev za 2028 ima 538 elektorjev in prag večine 270. Scenarije brez večine, tudi 269 : 269, poročamo ločeno; simulacija sama ne napove izida naknadnega ustavnega postopka. Vir pravil: [National Archives](https://www.archives.gov/electoral-college/allocation).

Zabeležimo seme, število ponovitev in simulacijsko napako. Monte Carlo je način izračuna verjetnostnega izhoda, ne dodatni podatkovni vir ali samodejno izboljšanje napovedi.

## Zgodovinsko vrednotenje

| Vmesne volitve | Predsedniške volitve | Namen |
| --- | --- | --- |
| 1998 | 2000 | Zgodovinski preizkus |
| 2002 | 2004 | Zgodovinski preizkus |
| 2006 | 2008 | Zgodovinski preizkus |
| 2010 | 2012 | Zgodovinski preizkus |
| 2014 | 2016 | Zgodovinski preizkus |
| 2018 | 2020 | Zgodovinski preizkus |
| 2022 | 2024 | Zgodovinski preizkus |
| 2026 | 2028 | Ciljna prihodnja napoved; izid še ni znan |

Za zgodovinski M1 uporabimo predhodne vmesne volitve, za M2 pa še takrat javno dostopne osnovne dejavnike. Za oba uporabimo dejanske predsedniške rezultate za vrednotenje in razdelitev elektorjev, ki je veljala v tistem letu.

Predlagamo enako oddaljene preseke pred predsedniškimi volitvami, denimo 180, 90, 30 in 1 dan. Končni izbor še določimo. Vsaka napoved uporabi le informacije, objavljene do preseka. M1 in M2 primerjamo na istih državah, letih in datumih.

Pri vsakem preizkusu model ocenimo na starejših ciklih, hiperparametre pa izberemo z notranjim časovnim vrednotenjem. Preizkusni izid uporabimo šele za oceno uspešnosti. Pri gospodarskih kazalnikih upoštevamo izdaje, ki so bile na voljo do preseka.

Primerjali bomo:

- MAE in RMSE deležev v odstotnih točkah.
- Delež pravilno napovedanih zmagovalcev držav in rezultate v ključnih državah.
- Brierjevo oceno, logaritemsko izgubo in kalibracijo verjetnosti.
- Pokritost in širino napovednih intervalov.
- Napako števila elektorjev in verjetnost dejanskega zmagovalca.

Poročamo spremembo metrik med M1 in M2, tudi ob poslabšanju. Nacionalni delež agregiramo z utemeljenimi utežmi udeležbe.

Sedem nacionalnih izidov daje omejene dokaze o kalibraciji predsedniške zmage. Države znotraj posameznega cikla so povezane, zato v notebooku opišemo omejitve posploševanja.

## Končni izdelki

- **Notebook:** vsa priprava podatkov, modeliranje, primerjave, koda in interpretacija v slovenščini.
- **Dashboard v Pythonu:** zemljevid, deleži in intervali, verjetnosti, porazdelitev elektorjev, primerjava stopenj ter poti do zmage obeh strank. Uporabniške scenarije ločimo od izvirne napovedi; pogojevanje na zmage držav mora upoštevati povezanost rezultatov. Ogrodje še ni izbrano.
- **Članek v LaTeXu:** poudarek na prispevku posamezne stopnje, zgodovinskem vrednotenju in omejitvah.

## Naslednje odločitve

1. Določiti izračun osnovnega nagiba in pravila za neprimerljive kongresne tekme.
2. Preveriti pokritost osnovnih dejavnikov in datume njihove objave pred zgodovinskimi preseki.
3. Izbrati učne cikle, presečne datume in začetno statistično specifikacijo.
4. Nato prenesti ter urediti zbirke in začeti implementacijo.

Začetne povezave in omejitve virov so v `podatkovni_viri.md`.

## Zaključna točka: Bayesovo posodabljanje v aplikaciji

Uporabnik bo lahko ročno vnesel novo predsedniško anketo ali novo vrednost kazalnika, ki ga podpira M2. Aplikacija bo prikazala deleže glasov, verjetnosti zmage in porazdelitev elektorskih glasov pred vnosom in po njem.

- **Nova anketa.** Napovedna porazdelitev M2 je izhodišče. Iz anketnega rezultata, velikosti vzorca, območja in datuma sestavimo model opazovanja, ki upošteva negotovost ankete. Z Bayesovim pravilom izračunamo posodobljeno porazdelitev. Nacionalna anketa vpliva na skupno nacionalno komponento.
- **Nov osnovni dejavnik.** Uporabnik vnese kazalnik, vrednost v pričakovani enoti in obdobje oziroma izdajo. M2 ob novi vrednosti ponovno izračuna napovedno porazdelitev in upošteva negotovost že ocenjenih parametrov. Nova izdaja za isto obdobje nadomesti prejšnjo vrednost v scenariju.

Če scenarij vsebuje obe vrsti vnosa, najprej osvežimo dejavnike M2 in nato uporabimo anketni podatek. Iz posodobljene porazdelitve ponovno izvedemo simulacijo Monte Carlo. Uporabnik bo lahko scenarij ponastavil na prvotno napoved.
