# Raziskovalni protokol in stanje izvedbe

## Cilj

Dve ločeni družini Bayesovih modelov: kongresne volitve 2026 (ločeno predstavniški dom in senat) ter predsedniške volitve 2028. Osrednji prispevek je preverljiva povezava med verjetnostnimi napovedmi, minimalnimi zmagovalnimi kombinacijami in pragovi podpore. Prispevek ni trditev, da je analiza scenarijev nova metoda.

## Kaj je implementirano

- Zbiranje iz javnih primarnih virov, normalizacija kandidatnih vrstic in časovno urejeno vrednotenje.
- Analitični Bayesov hierarhični model z empirično ocenjenimi disperzijami. To ni polni Bayesov model z MCMC: negotovost hiperparametrov ni integrirana.
- Ločene regresije za predsedniške, House in Senate izide; skupni nacionalni in državni šoki v simulacijah.
- Osnovne projekcije prihodnjih volitev iz preteklih rezultatov. Aktivne ankete, gospodarski kazalci, demografija, potrjeni aktualni kandidati in spremembe meja niso vključeni v privzeti izračun.
- Izvoz posteriornih simulacij, pogojnih verjetnosti, enotnih premikov in omejene množice minimalnih koalicij.
- Lokalni prikaz ter izračun udeležbe in podpore na podlagi uporabnikovih vhodov. Demografski scenariji niso statistično ocenjeni iz CES/ANES.
- Opcijski Gaussianov popravek z uporabnikovimi anketami; parametri anketnih napak še niso zgodovinsko validirani.

## Pogoji za objavo aktualne napovedi

1. Za vsako tekmo potrditi seznam kandidatov, volilni sistem, datum in identiteto sedeža. Imen kandidatov ne sklepati iz kandidatov leta 2024 ali registracije pri FEC.
2. Potrditi veljavne meje vseh House okrožij; pretekle rezultate na spremenjenih območjih ponovno agregirati iz ustreznih geografsko povezanih podatkov. Prepovedati objavo številčno popolne napovedi z manjkajočimi ali zgolj enako oštevilčenimi območji.
3. Implementirati ločene izidne modele za neodvisne kandidate, dva kandidata iste stranke, ranked-choice in runoff tekme. Aktualni dvostrankarski približek tega ne rešuje.
4. Uvesti nacionalne in lokalne ankete s hišnimi učinki, populacijo ankete, objavo, terenskim obdobjem in dokazljivo odstranitvijo podvojenih objav. Merilo politične podpore ali odobravanja predsednika ni lokalna kandidatna anketa.
5. Dodati gospodarstvo (BLS/BEA in arhivske izdaje), demografijo ACS ter incumbency oziroma odprte sedeže. Vsi podatki morajo biti znani na presečni datum. Financiranje FEC je opcijska ablacijska razširitev.
6. Oceniti skupinsko udeležbo iz CPS in preference iz CES; ANES uporabiti za primerjavo. Uporabiti uteži ankete, delno združevanje, starost × izobrazbo × etnično skupino in državo. Sintetične skupne populacijske celice iz ACS posebej označiti in vključiti njihovo negotovost. Če javni podatki ne identificirajo district celic, district scenarij ostane ilustrativen.
7. Zasnovati kandidatne učinke kot del modela s podatki o soočenjih. Poljubna vnesena imena ali uporabniški premiki niso ocenjena kandidatna napoved. Za 2028 ohraniti ločene hipotetične scenarije; ne dodeliti verjetnosti nominacijam brez ločenega nominacijskega modela.
8. Zgodovinsko preveriti celotno razširitev na enakih časovnih horizontih, tudi dolgoročno 2028 podobno napoved ob T−730, kjer arhivi to dopuščajo. Pomanjkanja anket ne nadomestiti z naknadno objavljenimi podatki.

## Vrednotenje

V vsakem zaporednem testnem letu so vse udeležene tekme iz tega leta izključene iz učenja in ocene disperzij. Merila: Brier, logaritemska izguba, absolutna napaka razlike, 90-odstotno pokritje in kalibracija. Primerjava s preteklim rezultatom ima enako množico testnih tekem. Povprečja v članku so povprečja po volilnih letih. Ne uporabljati naključnega razreza vrstic ali šteti vseh zveznih držav kot neodvisne izvedbe nacionalnih volitev.

Privzeti preizkus je retrospektiven test modela preteklih rezultatov, ne realnočasovni preizkus anket. Uporablja današnje popravljene arhive. Decennial House prehodi so izločeni, vendar spremembe meja sredi desetletja še niso popolnoma revidirane. Uncontested in same-party tekme ter AK/ME/LA kongresne tekme so izločene iz vrednotenja; osnovna prihodnja projekcija je širša in vsebuje označene imputacije. To razliko obvezno ohraniti v članku.

## Predvidena raziskovalna nadgradnja

Primerjati persistence, uniform swing, hierarhični model osnovnih kazalcev in hierarhični model z anketami. Izvesti ablacijske preizkuse, občutljivost na skupne napake, varianco hiperparametrov in demografske uteži. Negotovost rezultatov primerjati med volilnimi leti. Analize udeležbe in scenarijev opisati kot pogojne oziroma računovodske: korelacija in sprememba uporabniških parametrov ne dokazujeta učinka politične intervencije.

Članek v `paper/manuscript.tex` je začetni raziskovalni članek s pravimi rezultati osnovnega modela in jasno navedenimi omejitvami. Za znanstveno objavo celotnega načrtovanega modela je treba dokončati zgornje korake. Rezultatov prihodnjih volitev ni mogoče vključiti kot znanih.
