"""Build a standalone Slovenian LaTeX manuscript with computed result tables."""
import json
from .data import ROOT
import pandas as pd
from .thesis_layout import apply_thesis_layout

NAMES={'president':'Predsednik','house':'Predstavniški dom','senate':'Senat'}

def build():
    stats=pd.read_csv(ROOT/'outputs/backtests.csv')
    rows=[]
    for office in ['president','house','senate']:
        for model in ['persistence','hierarchical']:
            d=stats[(stats.office==office)&(stats.model==model)]
            label='Pretekli izid' if model=='persistence' else 'Hierarhični'
            rows.append(f"{NAMES[office]} & {label} & {d.year.nunique()} & {int(d.n.sum())} & {d.brier.mean():.4f} & {d.log_loss.mean():.4f} & {d.mae_margin_pp.mean():.2f} & {100*d.coverage_90.mean():.1f}\\\\")
    table='\n'.join(rows)
    byyear=[]
    for r in stats[stats.model.eq('hierarchical')].itertuples():
        byyear.append(f"{NAMES[r.office]} & {r.year} & {r.n} & {r.brier:.4f} & {r.mae_margin_pp:.2f} & {100*r.coverage_90:.1f}\\\\")
    future=[]
    for office in ['president','house','senate']:
        r=json.loads((ROOT/f'outputs/{office}.json').read_text(encoding='utf8'))
        lo,mid,hi=r['summary']['dem_total_interval_90']
        shift=r['uniform_swing']['threshold_interval_90']
        future.append(f"{NAMES[office]} {r['year']} & {100*r['summary']['dem_win_probability']:.1f} & {mid:.0f} & [{lo:.0f}, {hi:.0f}] & {shift[1]:.2f}\\\\")
    tex=r'''\documentclass[11pt,a4paper]{article}
\usepackage[utf8]{inputenc}
\usepackage[T1]{fontenc}
\usepackage[slovene]{babel}
\usepackage{lmodern}
\usepackage[margin=2.3cm]{geometry}
\usepackage{amsmath,amssymb,booktabs,array}
\usepackage{xcolor}
\usepackage{hyperref}
\hypersetup{colorlinks=true,linkcolor=blue,citecolor=blue,urlcolor=blue}
\setlength{\parskip}{5pt}
\setlength{\parindent}{0pt}
\emergencystretch=2em
\title{Verjetnostne projekcije ameriških kongresnih volitev 2026 in predsedniških volitev 2028:\\hierarhični model in pogoji za zmago}
\author{Raziskovalni osnutek}
\date{6. oktober 2026}
\begin{document}
\maketitle
\begin{abstract}
Predstavljamo reproducibilno začetno ogrodje za ločeno modeliranje ameriških kongresnih in predsedniških volitev ter za razlago različnih pogojev za zmago. Implementirani empirično Bayesov hierarhični model napoveduje dvostrankarski delež glasov na podlagi preteklih izidov, učinkov zveznih držav in volilnih let. Skupne simulacije omogočajo izračun verjetnosti večine, pogojnih izidov, enotnih premikov podpore in omejene množice minimalnih zmagovalnih kombinacij. Model primerjamo z obstojnostjo preteklega izida v časovno urejenih preizkusih do leta 2024. Hierarhični model zmanjša povprečno absolutno napako razlike pri vseh treh uradih, vendar ne izboljša vseh verjetnostnih meril: pri senatu je povprečni Brierjev rezultat nekoliko slabši. Pokritje intervalov presega nominalnih 90 odstotkov. Prihodnje izide prikazujemo kot osnovne projekcije pod izrecnimi predpostavkami, ne kot validirane aktualne napovedi. Demografske pogoje obravnavamo z računovodsko enačbo udeležbe in podpore; njihovo empirično ocenjevanje ostaja nadaljnji raziskovalni korak.
\end{abstract}
\textbf{Ključne besede:} volilno napovedovanje, empirični Bayes, hierarhični model, negotovost, elektorski kolegij, volilna udeležba.

\section{Uvod in raziskovalno vprašanje}
Volilni model mora poleg sredinskega izida opisati negotovost in povezavo med lokalnimi tekmami ter nacionalno večino. Verjetnost zmage posameznega kandidata ne pove, katere kombinacije lokalnih zmag so potrebne, niti kako se izid spremeni ob različnih predpostavkah o podpori. Raziskovalno vprašanje je: \emph{Kako povezati preverljive verjetnostne projekcije z razložljivimi pogoji za zmago pri dveh različnih ameriških volilnih sistemih?}

Projekt obravnava predstavniški dom in senat leta 2026 ter predsedniške volitve leta 2028. Za kongres je cilj lokalni izid in razdelitev mandatov; za predsedniške volitve je cilj večina elektorskih glasov. Družini modelov sta ločeni, saj imajo volitve različne časovne intervale, institucionalna pravila in strukturo negotovosti. Uporabljata skupno programsko infrastrukturo za podatke, simulacije in scenarije.

Naš izvedeni prispevek je pregledno programsko ogrodje z resničnim zgodovinskim preizkusom preprostega hierarhičnega modela. Ne trdimo, da začetni model nadomesti sodobno agregacijo anket ali da vnesena kandidatna imena identificirajo kandidatne učinke. Statistična analiza novih nominacij in skupinske udeležbe zahteva dodatne podatke. Članek zato razlikuje izvedene rezultate, ilustrativne prihodnje projekcije in načrtovane razširitve.

\section{Povezava z literaturo}
Lock in Gelman~\cite{lock} obravnavata Bayesovo združevanje preteklih volilnih informacij in državnih anket. Linzer~\cite{linzer} razvije dinamični hierarhični pristop, ki povezuje državne in nacionalne informacije ter časovni potek kampanje. Ti deli podpirata uporabo delnega združevanja, vendar je tukaj izvedeni model bistveno preprostejši: nima latentnega dnevnega procesa podpore ali ocenjenega sistema anketnih hišnih učinkov.

Han, Gelman in Vehtari~\cite{han} obravnavajo učinkovito analizo scenarijev v Bayesovem volilnem napovedovanju. Analiza scenarijev torej ni nova sama po sebi. Naša raziskovalna usmeritev je integracija lokalnih projekcij, institucionalne pretvorbe izidov in jasnega razlikovanja med pogojnimi verjetnostmi ter uporabniškimi hipotetičnimi spremembami. Prednost ogrodja mora pokazati empirično vrednotenje, ne zgolj njegova večja kompleksnost.

\section{Podatki in enote analize}
Zgodovinske rezultate pridobimo iz primarnih arhivov MIT Election Data and Science Lab~\cite{medsl}, uradnih preglednic Federal Election Commission~\cite{fec} in publikacije urada pisarja predstavniškega doma za leto 2024~\cite{clerk}. Arhiv MEDSL vsebuje starejše predsedniške in kongresne rezultate; preglednice FEC dopolnijo leti 2020 in 2022. Za predsedniške rezultate 2024 uporabimo državno datoteko MEDSL, za kongresne rezultate pa publikacijo pisarja. Podatke o predsedniških okrožjih Maine in Nebraska preverimo v potrjenih primarnih dokumentih~\cite{maine,nebraska}.

Vsako tekmo opredeljujejo urad, leto, zvezna država in identifikator območja. Primarne volitve, seštevki, izredne volitve v starem arhivu in ločeni načini glasovanja se ne smejo nenadzorovano seštevati. Fusion vrstice istega kandidata združimo pod njegovo glavno strankarsko oznako. Pri kandidatu brez objavljenega numeričnega izida ne domnevamo izmerjene ničelne udeležbe. Takšne tekme niso vključene v učenje; prihodnji osnovni prikaz uporablja posebej označeno imputacijo.

Definiramo dvostrankarski delež in razliko:
\begin{equation}
v_{it}=\frac{D_{it}}{D_{it}+R_{it}},\qquad m_{it}=100(2v_{it}-1).
\end{equation}
Razlika $m$ je merjena v odstotnih točkah \emph{D minus R}; dve točki razlike pomenita eno točko dvostrankarskega deleža. Ta cilj ne identificira zmagovalca v tekmah z močnim neodvisnim kandidatom ali dvema kandidatoma iste stranke.

Za predsedniške volitve uporabimo pretekli izid pred štirimi leti, za predstavniški dom pred dvema letoma, za redne senatne tekme pred šestimi leti. House prehode v letih, ki se končajo z 2, izključimo iz parov, ker enaka številka okrožja po preoblikovanju meja ne pomeni enakega območja. To je omejen zaščitni ukrep; spremembe meja sredi desetletja še niso sistematično revidirane. Današnji popravljeni arhivi niso dokaz, da je bila vsaka vrednost na voljo v isti obliki v preteklem trenutku.

\section{Implementirani hierarhični model}
\subsection{Regresija in predhodne porazdelitve}
Na logitni skali modeliramo
\begin{equation}
z_{it}=\operatorname{logit}(v_{it})=
\alpha+\beta z_{i,t-k}+\gamma A_t+u_{s(i)}+a_t+\epsilon_{it},
\end{equation}
kjer je $A_t$ pri vmesnih kongresnih volitvah enak $+1$ za demokratskega in $-1$ za republikanskega predsednika ter sicer 0. Državni učinek $u_s$ in učinek volilnega leta $a_t$ sta skupna ustreznim opazovanjem. Napake $\epsilon$ so pogojno neodvisne. Vsak urad ima svoje parametre.

Predhodne porazdelitve so
\begin{align}
\alpha&\sim N(0,0.5^2),&\beta&\sim N(1,0.35^2),&\gamma&\sim N(0,0.2^2),\\
u_s&\sim N(0,0.2^2),&a_t&\sim N(0,\sigma_a^2),&\epsilon_{it}&\sim N(0,\sigma_\epsilon^2).
\end{align}
Izvedba je \emph{empirično Bayesova}: hiperparametre disperzije ocenimo iz učnih razlik logitnih izidov in uporabimo spodnje meje. Lokalna robustna disperzija je $1.4826$-krat mediana absolutnih odklonov po odstranitvi povprečne spremembe volilnega leta. Nacionalna disperzija je standardni odklon teh letnih sprememb. Spodnje meje za $(\sigma_\epsilon,\sigma_a)$ so $(0.07,0.10)$ za predsednika, $(0.18,0.10)$ za House in $(0.28,0.12)$ za Senate. Te izbire niso rezultat popolne Bayesove ocene ali obsežnega optimiranja; zahtevajo občutljivostno analizo.

Pri fiksnih disperzijah ima vektor koeficientov $\theta$ analitično normalno posteriorno porazdelitev. Za matriko zasnove $X$, predhodno sredino $b_0$ in predhodno kovarianco $V_0$ velja
\begin{align}
V&=(V_0^{-1}+X^\top X/\sigma_\epsilon^2)^{-1},\\
b&=V(V_0^{-1}b_0+X^\top z/\sigma_\epsilon^2).
\end{align}
Izračun zato ne potrebuje MCMC. To ni enako integriranju negotovosti hiperparametrov. Deleže pred logitno transformacijo omejimo na $[0.005,0.995]$; te omejitve ne uporabimo kot nadomestilo za manjkajoče tekme.

\subsection{Skupne napovedne simulacije}
V vsaki simulaciji vzorčimo isti vektor koeficientov za vse tekme, en nacionalni šok ter državne in lokalne napake. Novi državna--volilna šoka imata standardni odklon 0.04 za predsedniške in 0.08 za kongresne projekcije. Za dolgoročni prikaz 2028 nacionalno disperzijo povečamo za faktor 1.5, kar je transparentna konservativna predpostavka, ne validirana časovna dinamika. Pri imputiranem izhodišču dodamo lokalno negotovost 0.5 na logitni skali.

Nazaj na skalo razlik pretvorimo
\begin{equation}
m_{it}^{(b)}=100\left[2\operatorname{logit}^{-1}(z_{it}^{(b)})-1\right].
\end{equation}
Skupne napake pomenijo, da verjetnosti lokalnih zmag ne množimo kot neodvisnih dogodkov. Programska izvedba uporablja 10\,000 napovednih simulacij in fiksna semena. Monte Carlo negotovost deleža $\hat p$ ocenimo z $\sqrt{\hat p(1-\hat p)/B}$; ta mera ne zajame negotovosti specifikacije modela.

\subsection{Opcijska anketna razširitev}
Implementiran je tudi začetni Gaussianov popravek uporabniških anket. Sredino in kovarianco osnovnih simulacij na logitni skali združimo z lokalnimi meritvami prek matrike opazovanj $H$. Kovarianca anketnih napak vsebuje vzorčno napako ter skupne nacionalne, anketno-hišne in lokalne sestavine. Upoštevamo objavo in konec terenskega obdobja pred presečnim datumom, podvojene identifikatorje pa zavrnemo. Generična nacionalna strankarska anketa ni meritev lokalnega kandidata.

Ta modul ni uporabljen v predstavljenem zgodovinskem preizkusu ali privzetih prihodnjih projekcijah. Njegovi parametri niso zgodovinsko validirani. Rezultati z vnesenimi anketami zato nosijo ločeno oznako nevalidirane anketne projekcije. Model še ne ločuje hipotetičnih kandidatnih soočenj znotraj ene podatkovne datoteke.

\section{Pretvorba v institucionalni izid}
\subsection{Kongres}
Za House seštejemo lokalne D zmage in v polni razdelitvi 435 mandatov uporabimo prag 218. Za senat dodamo sedeže, ki niso predmet volitev. Osnovna projekcija 2026 vsebuje 33 rednih tekem in dve posebni tekmi (Florida in Ohio). Predpostavka je 34 zadržanih sedežev demokratskega poslanskega kluba in 31 republikanskih; izhaja iz objavljene strankarske sestave in volilnega razreda~\cite{senate}. Za D uporabimo prag 51, za R pa 50 ob predpostavljenem republikanskem podpredsedniku. Neodvisnih senatorjev ne poistovetimo s stranko: pri zadržanih sedežih gre za organizacijsko pripadnost klubu.

Sedanja simulacija prihodnjih tekem predpostavlja binarni izid D/R. Zato še ni zadostna za končno kandidatno napoved pri ranked-choice, runoff, neodvisnih ali same-party tekmah. Za take primere je potreben ločen model lokalnega izida, preden je mogoče objaviti aktualno verjetnost nadzora celotnega kongresa.

\subsection{Predsedniške volitve}
Razdelitev za 2028 vsebuje 538 elektorskih glasov; večina zahteva 270. Maine in Nebraska dodelita dva glasova za državno zmago in po enega za vsako predsedniško kongresno okrožje~\cite{archives}. Simuliramo 51 državnih enot ter pet okrožnih enot. Okrožja uporabijo državno latentno podporo, fiksni logitni odmik iz leta 2024 in dodatno napako. Državni delež Maine oziroma Nebraska nato izračunamo kot tehtano povprečje okrožnih deležev, z utežmi preteklih dvostrankarskih glasov. S tem preprečimo popolnoma neodvisne državne in okrožne izide, vendar uteži ne predstavljajo napovedi dejanske udeležbe 2028.

V vsaki simulaciji je
\begin{equation}
E_D^{(b)}=\sum_i w_i\,\mathbb{I}(m_i^{(b)}>0),\qquad
\hat P_D=\frac{1}{B}\sum_b\mathbb{I}(E_D^{(b)}\geq270).
\end{equation}
Pri delitvi 269 proti 269 ne dodelimo avtomatične zmage nobenemu kandidatu. Model ne napoveduje naknadnega institucionalnega odločanja ali odstopanj posameznih elektorjev. Razdelitev glasov in okrožne meje pred prihodnjo uporabo ponovno preverimo.

\section{Pogoji za zmago}
\subsection{Minimalne kombinacije in pogojne verjetnosti}
Zmagovalna kombinacija je minimalna po vključitvi, če zadostuje za večino in odstranitev katerekoli vključene enote večino odpravi. Ogrodje izbere največ 12 tesnih enot, katerih marginalne verjetnosti so med 0.1 in 0.9, in zunaj njih fiksira izide na marginalne favorite. Izpiše do pet minimalnih kombinacij. To je izrecno omejen pogojni prikaz, ne izčrpna enumeracija vseh koalicij. Frekvenca pomeni celoten prikazani scenarij; različne poti niso nujno dogodki, katerih verjetnosti bi bilo smiselno seštevati.

Za dogodek $C$, na primer zmagi v dveh izbranih državah, uporabimo
\begin{equation}
\widehat P(\text{večina}\mid C)=
\frac{\sum_b\mathbb{I}(\text{večina}^{(b)})\mathbb{I}(C^{(b)})}
{\sum_b\mathbb{I}(C^{(b)})}.
\end{equation}
Simulacije filtriramo, namesto da bi izide na silo zamenjali in pri tem izgubili korelacije. Če ostane manj kot 500 simulacij, vrnemo opozorilo o nezadostnem vzorcu brez pogojne verjetnosti. Neopažen redek dogodek ni dokaz njegove nemožnosti.

\subsection{Prag enotnega premika}
Za vsak skupni izid poiščemo najmanjši premik $\delta$ razlike D minus R, ki omogoča večino:
\begin{equation}
\delta_b^*=\inf\left\{\delta:H_D+
\sum_i w_i\mathbb{I}(m_i^{(b)}+\delta>0)\geq T\right\}.
\end{equation}
$H_D$ so zadržani sedeži in $T$ je institucionalni prag. Pri zvezni porazdelitvi izidov tipping enoto najdemo z urejanjem razlik in kumulativnim seštevanjem uteži. Za striktno zmago je treba prag preseči. Negativen prag pomeni, da kandidat v tej simulaciji že dosega večino in ima določen prostor za izgubo podpore. Enoten premik je občutljivostna predpostavka, ne ocenjen učinek kampanjske aktivnosti.

\subsection{Udeležba in podpora volilnih skupin}
Za medsebojno izključujoče skupine definiramo število upravičencev $N_g$, verjetnost udeležbe $t_g$, delež dvostrankarskih glasov med oddanimi glasovi $q_g$ in pogojno podporo D $p_g$. Računovodski delež je
\begin{equation}
v_D=\frac{\sum_g N_gt_gq_gp_g}{\sum_g N_gt_gq_g}.
\end{equation}
Osnovni uporabniški izračun predpostavi $q_g=1$, če druga vrednost ni podana. Iz enačbe $\sum_gN_gt_gq_g(2p_g-1)=0$ dobimo, ob fiksnih ostalih skupinah, prag podpore ali udeležbe skupine $j$:
\begin{align}
p_j^*&=\frac12-\frac{L_{-j}}{2N_jt_jq_j},\\
t_j^*&=-\frac{L_{-j}}{N_jq_j(2p_j-1)},\qquad
L_{-j}=\sum_{g\ne j}N_gt_gq_g(2p_g-1).
\end{align}
Prag zunaj $[0,1]$ je pri danih predpostavkah nedosegljiv. Večja udeležba podpira stranko, ki jo skupina favorizira; sama po sebi ni vedno ugodna za D. Demografski scenarij še nima empirijsko ocenjene negotovosti. Nadaljnji korak je oceniti udeležbo iz CPS~\cite{cps}, preference iz CES~\cite{ces} ter po potrebi preveriti rezultate z ANES~\cite{anes}. Agregatni lokalni izidi ne identificirajo individualnega vedenja ali vzročnih učinkov mobilizacije.

\section{Eksperimentalni načrt in rezultati}
V vsaki testni izvedbi učimo izključno na starejših volilnih letih. Testno leto je v celoti izključeno iz ocene koeficientov in disperzij. Predhodni model primerjave uporablja pretekli delež; njegova napovedna disperzija je standardni odklon učnih sprememb razlik, s spodnjo mejo tri točke. Obe metodi uporabita isto množico testnih tekem. Kongresne AK, ME in LA tekme ter tekme brez obeh glavnih strank izločimo iz vrednotenja. Izločimo tudi primere, kjer glasovi drugih strank presegajo katerokoli posamezno glavno stranko. To omejuje domet ugotovitev.

Poročamo Brierjev rezultat, logaritemsko izgubo, povprečno absolutno napako razlike (MAE) in pokritje osrednjega 90-odstotnega intervala. V tabeli~\ref{tab:results} so povprečja meril po volilnih letih; $n$ je skupno število testnih tekem. Nižje vrednosti Brier, logaritemske izgube in MAE so boljše; ustrezno pokritje je blizu 90 odstotkov. Ocene verjetnosti za logaritemsko izgubo omejimo na $[1/(B+1),B/(B+1)]$ zaradi končnega števila simulacij.

\begin{table}[ht]
\centering\footnotesize\setlength{\tabcolsep}{3.5pt}
\begin{tabular}{llrrrrrr}
\toprule
Urad & Model & Leta & $n$ & Brier & Log-loss & MAE & Pokritje (\%)\\
\midrule
@@RESULTS@@
\bottomrule
\end{tabular}
\caption{Časovno urejeno vrednotenje osnovnih modelov. MAE je v točkah razlike D minus R. Leta pomenijo število testnih volilnih ciklov.}\label{tab:results}
\end{table}

Hierarhični pristop zmanjša povprečno absolutno napako razlike pri vseh uradih. Pri House se izboljšata tudi Brier in logaritemska izguba. Pri predsedniških volitvah je Brierjeva izboljšava majhna, logaritemska izguba pa nekoliko slabša. Pri senatu je Brierjev rezultat slabši kljub manjši MAE. Zato izboljšanje sredinske napake ne pomeni splošnega izboljšanja verjetnostnih napovedi.

Pokritje intervalov je nad nominalnih 90 odstotkov, zlasti pri predsedniških volitvah. To nakazuje preširoko napovedno disperzijo oziroma neujemanje s testno populacijo in motivira kalibracijo. Ne predstavlja dokaza kakovostne nacionalne verjetnosti zmage: nacionalni izidi imajo bistveno manj neodvisnih ponovitev kot državne tekme. Ne trdimo statistične značilnosti razlik. Razpršenost po volilnih letih je prikazana v dodatku; za inferenco o metodah je potrebna primerjava na ravni celotnih ciklov.

\section{Razprava, omejitve in nadaljnje delo}
Začetni rezultati podpirajo uporabo hierarhičnega modela kot preglednega referenčnega ogrodja. Ne podpirajo objave natančnih aktualnih kandidatnih verjetnosti brez dodatnih podatkov. Glavne omejitve so fiksna ocena disperzij, majhno število nacionalnih volilnih ciklov, popravljeni zgodovinski arhivi, še nerevidirane vmesne spremembe meja in redukcija kompleksnih lokalnih tekem na dvostrankarski delež.

Pri projekciji House 2026 predpostavljamo karto območij iz 2024. Pri manjkajočem dvostrankarskem izhodišču uporabimo predsedniški državni delež iz 2024 in povečano negotovost; takšna imputacija ni ocena lokalnega kandidata. Pri senatu lahko različna identiteta sedeža ali neodvisna kandidatura zahteva drugačno lokalno specifikacijo. Potrjen aktualni seznam kandidatov in posebna pravila niso vključeni. Kandidatna imena v vmesniku so izključno oznake hipotetičnega soočenja.

Pred znanstveno objavo celotnega predvidenega modela je treba vključiti gospodarske in demografske kazalce, sistematično arhivirane ankete, kandidatne učinke in popolno preverjanje geografskih meja. Preizkusi morajo uporabljati enake časovne horizonte, na primer 60, 30, 14 in 7 dni pred volitvami; dolgoročno projekcijo 2028 je treba preveriti tudi na primerljivem daljšem horizontu, kjer podatki to dopuščajo. Rezultatov poznejših razkritij ne smemo uporabiti kot zgodovinske napovedne značilke.

Za demografsko razširitev predlagamo delno združevanje preferenc in udeležbe ter poststratifikacijo s populacijskimi utežmi. Ocenjene skupne celice iz ACS in redke survey podskupine zahtevajo dodatno negotovost. Če javni podatki ne identificirajo okrožnih celic, naj takšne analize ostanejo pogojni scenariji. Ocenjen demografski model, njegova obsežna validacija in statistični kandidatni učinki v tej različici še niso izvedeni.

\section{Sklep}
Predstavili smo delujoče in reproducibilno začetno ogrodje za tri uradno ločene projekcije znotraj dveh ciljnih volilnih družin. Skupne simulacije omogočajo verjetnosti večine, pogojne dogodke in razložljive pragove za obe stranki. Zgodovinski rezultati kažejo korist za sredinske napake, vendar ne enotne prednosti pri verjetnostnih merilih. Prispevek te različice je pregledna osnova in preverljivo vrednotenje; aktualne napovedi, empirijsko ocenjene demografske koalicije ter imenovana kandidatna soočenja ostajajo jasno opredeljeni raziskovalni koraki.

\appendix
\section{Ilustrativne prihodnje projekcije}
Tabela~\ref{tab:future} prikazuje izvedbo programskega ogrodja na prihodnjih letih. Vrednosti so pogojne osnovne projekcije brez sodobnih anket, kandidatnih učinkov ali potrditve bodočih meja. Niso napovedi, pripravljene za javno volilno poročanje. Prikaz služi preverjanju celotne računske poti in razlagi razlik med številom mandatov, verjetnostjo večine in potrebnim enotnim premikom.

\begin{table}[ht]
\centering\small
\begin{tabular}{lrrrr}
\toprule
Urad in leto & $P_D$ (\%) & Mediana D & 90\% interval D & Mediana $\delta^*$\\
\midrule
@@FUTURE@@
\bottomrule
\end{tabular}
\caption{Ilustrativne osnovne projekcije pod predpostavkami besedila. $\delta^*$ je dodatni premik razlike D minus R v odstotnih točkah.}\label{tab:future}
\end{table}

\section{Rezultati po testnih letih}
\begin{center}\footnotesize
\begin{tabular}{llrrrr}
\toprule
Urad & Leto & $n$ & Brier & MAE & Pokritje (\%)\\
\midrule
@@BYEAR@@
\bottomrule
\end{tabular}
\end{center}

\section{Reproducibilnost}
Programske faze so zbiranje primarnih datotek, normalizacija, časovno vrednotenje, skupne simulacije in izvoz članka. Surovi podatki imajo manifest z izvornimi naslovi, časom prenosa in SHA-256. Datoteki \texttt{backtests.csv} in \texttt{backtest\_predictions.csv} omogočata preverjanje agregiranih številk. Skript \texttt{src.paper} vstavi rezultate neposredno v samostojni vir LaTeX, brez ročnega prepisovanja. Lokalni vmesnik uporablja iste shranjene simulacije kot izvožene osnovne projekcije. Celotni raziskovalni protokol ločeno našteje pogoje, ki še niso izpolnjeni za objavo aktualne napovedi. Koda je v Pythonu; natančne uporabljene različice so v izvoženem zapisu okolja.

\begin{thebibliography}{99}
\bibitem{lock} K. Lock in A. Gelman (2010). Bayesian Combination of State Polls and Election Forecasts. \emph{Political Analysis}, 18(3), 337--348. \url{https://sites.stat.columbia.edu/gelman/surveys.course/LockGelman2010.pdf}.
\bibitem{linzer} D. A. Linzer (2013). Dynamic Bayesian Forecasting of Presidential Elections in the States. \emph{Journal of the American Statistical Association}, 108(501), 124--134. doi:10.1080/01621459.2012.737735.
\bibitem{han} G. Han, A. Gelman in A. Vehtari (2025). Efficient scenario analysis in real-time Bayesian election forecasting via sequential meta-posterior sampling. Predobjava, arXiv:2510.19133. \url{https://arxiv.org/abs/2510.19133}.
\bibitem{medsl} MIT Election Data and Science Lab. Volilni podatki in arhiv constituency-returns. \url{https://electionlab.mit.edu/data}; \url{https://github.com/MEDSL/constituency-returns}; \url{https://github.com/MEDSL/2024-elections-official}. Dostop 6. oktobra 2026.
\bibitem{fec} Federal Election Commission. Election results and voting information; Federal Elections 2020 in 2022. \url{https://www.fec.gov/introduction-campaign-finance/election-results-and-voting-information/}. Dostop 6. oktobra 2026.
\bibitem{clerk} Office of the Clerk, U.S. House of Representatives (2025). Statistics of the Presidential and Congressional Election of November 5, 2024. \url{https://clerk.house.gov/member_info/electionInfo/2024/statistics2024.pdf}.
\bibitem{archives} National Archives. Distribution of Electoral Votes. \url{https://www.archives.gov/electoral-college/allocation}. Dostop 6. oktobra 2026.
\bibitem{maine} State of Maine (2024). Certificate of Ascertainment of Electors. \url{https://www.archives.gov/files/electoral-college/2024/ascertainment-maine.pdf}.
\bibitem{nebraska} Nebraska Secretary of State (2024). General Election Canvass Book, 5 November 2024, str. 13--14. \url{https://sos.nebraska.gov/sites/default/files/doc/elections/2024/2024%20General%20Canvass%20Book.pdf}.
\bibitem{senate} U.S. Senate Daily Press Gallery. Senate Facts, strankarska sestava in sedeži za volitve 2026. \url{https://www.dailypress.senate.gov/on-the-floor/senate-facts/}. Dostop 6. oktobra 2026.
\bibitem{cps} U.S. Census Bureau. 2024 CPS Voting and Registration. \url{https://www.census.gov/data/datasets/2024/demo/cps/cps-voting.html}. Vir za načrtovano razširitev.
\bibitem{ces} Cooperative Election Study, Tufts University. Data Downloads. \url{https://tischcollege.tufts.edu/research-faculty/research-centers/cooperative-election-study/data-downloads}. Vir za načrtovano razširitev.
\bibitem{anes} American National Election Studies. 2024 Time Series Study. \url{https://electionstudies.org/data-center/2024-time-series-study/}. Vir za načrtovano razširitev.
\end{thebibliography}
\end{document}
'''
    tex=tex.replace('@@RESULTS@@',table).replace('@@FUTURE@@','\n'.join(future)).replace('@@BYEAR@@','\n'.join(byyear))
    tex=apply_thesis_layout(tex)
    paper=ROOT/'paper';paper.mkdir(exist_ok=True)
    (paper/'manuscript.tex').write_text(tex,encoding='utf8')
    print('paper/manuscript.tex generated from historical results')

if __name__=='__main__':build()
