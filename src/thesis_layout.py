"""Apply the supplied UL FRI thesis layout to the generated research paper.

The manuscript remains standalone: references are embedded and no licence
images or external bibliography files are required.
"""
import re


PREAMBLE = r'''% Postavitev po uporabnikovem vzorcu diploma-FRI-vzorec.tex (maj 2021).
% Pred oddajo dopolnite avtorja, mentorja, program in uradno besedilo teme.
\documentclass[a4paper,12pt,openright]{book}
\usepackage[utf8]{inputenc}
\usepackage[T1]{fontenc}
\usepackage[english,slovene]{babel}
\usepackage{lmodern}
\usepackage{graphicx}
\usepackage{fancyhdr}
\usepackage{amsmath,amssymb,booktabs,array,longtable}
\usepackage[hyphens]{url}
\usepackage[colorlinks=true,citecolor=black,filecolor=black,
  linkcolor=black,urlcolor=black,pdfproducer={LaTeX},pdfcreator={LaTeX}]{hyperref}

\newcommand{\ttitle}{Verjetnostne projekcije ameriških kongresnih volitev 2026 in predsedniških volitev 2028: hierarhični model in pogoji za zmago}
\newcommand{\ttitleEn}{Probabilistic projections of the 2026 U.S. congressional and 2028 presidential elections: a hierarchical model and conditions for victory}
\newcommand{\tauthor}{[Ime in priimek avtorja]}
\newcommand{\tmentor}{[Naziv, ime in priimek mentorja]}
\newcommand{\tprogram}{[Ustrezni študijski program]}
\newcommand{\tkeywords}{volilno napovedovanje, empirični Bayes, hierarhični model, negotovost, elektorski kolegij, volilna udeležba}
\newcommand{\tkeywordsEn}{election forecasting, empirical Bayes, hierarchical model, uncertainty, Electoral College, voter turnout}
\hypersetup{pdftitle={\ttitle},pdfsubject={\ttitleEn},
  pdfauthor={\tauthor},pdfkeywords={\tkeywordsEn}}

\addtolength{\marginparwidth}{-20pt}
\addtolength{\oddsidemargin}{40pt}
\addtolength{\evensidemargin}{-40pt}
\renewcommand{\baselinestretch}{1.3}
\setlength{\headheight}{15pt}
\emergencystretch=2em
\renewcommand{\chaptermark}[1]{\markboth{\MakeUppercase{\thechapter.\ #1}}{}}
\renewcommand{\sectionmark}[1]{\markright{\MakeUppercase{\thesection.\ #1}}}
\renewcommand{\headrulewidth}{0.5pt}
\renewcommand{\footrulewidth}{0pt}
\fancyhf{}
\fancyhead[LE,RO]{\textsl{\thepage}}
\fancyhead[RE]{\textsc{\tauthor}}
\fancyhead[LO]{\textsc{Diplomska naloga}}
\newcommand{\clearemptydoublepage}{\newpage{\pagestyle{empty}\cleardoublepage}}
\setcounter{tocdepth}{1}

\begin{document}
\selectlanguage{slovene}
\frontmatter
\pagestyle{empty}
\thispagestyle{empty}
\begin{center}
{\large\scshape Univerza v Ljubljani\\
Fakulteta za računalništvo in informatiko\par}
\vskip 5em
{\Large \tauthor\par}
\vskip 1em
{\LARGE\bfseries \ttitle\par}
\vskip 3em
{\scshape DIPLOMSKO DELO\\[5mm]\tprogram\par}
\vfill
{\large Mentor: \tmentor\par}
\vskip 2em
{\large Ljubljana, 2026\par}
\end{center}

\newpage
\thispagestyle{empty}
\vspace*{5cm}
% Vzorec navaja CC BY-SA in GPL. Izbiro licenc mora potrditi avtor.
{\small\noindent [Pred oddajo vstavite potrjeno besedilo o licenci dela,
rezultatov in izvorne kode ter morebitne zahtevane oznake licence.]\par}
\vfill
\begin{center}\emph{Besedilo je oblikovano z urejevalnikom besedil \LaTeX.}\end{center}
\clearemptydoublepage

\thispagestyle{empty}
\noindent\textbf{Kandidat:} \tauthor\\
\textbf{Naslov:} \ttitle\\
\textbf{Vrsta naloge:} Diplomsko delo; \tprogram\\
\textbf{Mentor:} \tmentor
\bigskip

\noindent\textbf{Opis:}\\
Razvoj reproducibilnega ogrodja za verjetnostne projekcije ameriških
kongresnih volitev 2026 in predsedniških volitev 2028. Delo povezuje
empirično Bayesov hierarhični model, časovno urejeno zgodovinsko
vrednotenje, skupne simulacije institucionalnih izidov in razlago
pogojev za zmago. Demografski scenariji so obravnavani kot pogojni
računovodski izračuni.
\bigskip

\noindent\textbf{Title:} \ttitleEn
\bigskip

\noindent\textbf{Description:}\\
Development of a reproducible framework for probabilistic projections
of the 2026 U.S. congressional and 2028 presidential elections. The work
connects an empirical Bayes hierarchical model, chronological historical
evaluation, joint simulations of institutional outcomes, and an explanation
of conditions for victory. Demographic scenarios are treated as conditional
accounting calculations.
\bigskip

\noindent\textit{Raziskovalni opis; pred oddajo ga nadomestite z uradno potrjenim besedilom teme.}
\clearemptydoublepage

% Zahvalo in posvetilo lahko avtor doda tukaj.
\tableofcontents
\clearemptydoublepage
\chapter*{Seznam kratic}
\begin{tabular}{p{0.12\textwidth}|p{0.38\textwidth}|p{0.38\textwidth}}
\textbf{Kratica} & \textbf{Angleško} & \textbf{Slovensko}\\\hline
MAE & mean absolute error & povprečna absolutna napaka\\
MCMC & Markov chain Monte Carlo & Monte Carlo z Markovskimi verigami\\
CPS & Current Population Survey & raziskava prebivalstva\\
CES & Cooperative Election Study & skupna raziskava volitev\\
ANES & American National Election Studies & ameriške nacionalne volilne študije\\
FEC & Federal Election Commission & zvezna volilna komisija\\
ACS & American Community Survey & raziskava ameriških skupnosti\\
\end{tabular}
\clearemptydoublepage

\phantomsection
\addcontentsline{toc}{chapter}{Povzetek}
\chapter*{Povzetek}
\noindent\textbf{Naslov:} \ttitle
\bigskip

\noindent\textbf{Avtor:} \tauthor
\bigskip

\noindent
@@ABSTRACT@@
\bigskip

\noindent\textbf{Ključne besede:} \tkeywords.
\clearemptydoublepage

\selectlanguage{english}
\phantomsection
\addcontentsline{toc}{chapter}{Abstract}
\chapter*{Abstract}
\noindent\textbf{Title:} \ttitleEn
\bigskip

\noindent\textbf{Author:} \tauthor
\bigskip

\noindent
We present a reproducible initial framework for separately modelling U.S.
congressional and presidential elections and explaining their different
conditions for victory. An empirical Bayes hierarchical model predicts
two-party vote shares from past outcomes, state effects, and election-year
effects. Joint simulations estimate majority probabilities, conditional
outcomes, uniform support shifts, and a limited set of minimal winning
combinations. We compare the model with persistence of the previous result
in chronological historical tests through 2024. The hierarchical model
reduces mean absolute margin error for all three offices, but does not
improve every probabilistic metric: the mean Senate Brier score is slightly
worse. Interval coverage exceeds the nominal 90 percent. Future outcomes
are presented as baseline projections under explicit assumptions rather
than validated current forecasts. Demographic conditions are described
using an accounting equation for turnout and support; their empirical
estimation remains a further research step.
\bigskip

\noindent\textbf{Keywords:} \tkeywordsEn.
\selectlanguage{slovene}
\clearemptydoublepage
\mainmatter
\setcounter{page}{1}
\pagestyle{fancy}

'''


def apply_thesis_layout(article):
    """Keep the paper's content and promote its article heading hierarchy."""
    abstract = re.search(r'\\begin\{abstract\}\s*(.*?)\s*\\end\{abstract\}',
                         article, re.S).group(1)
    body = article[article.index(r'\section{Uvod in raziskovalno vprašanje}'):]
    body = body.replace(r'\section{', r'\chapter{')
    body = body.replace(r'\subsection{', r'\section{')
    # FRI's narrower book text block requires the wide result tables to fit.
    body = body.replace(r'\begin{tabular}{llrrrrrr}',
                        r'\resizebox{\textwidth}{!}{\begin{tabular}{llrrrrrr}')
    body = body.replace(r'\begin{tabular}{lrrrr}',
                        r'\resizebox{\textwidth}{!}{\begin{tabular}{lrrrr}')
    body = body.replace('\\end{tabular}\n\\caption',
                        '\\end{tabular}}\n\\caption')
    # Allow the per-year appendix to span pages at the thesis line spacing.
    body = body.replace('\\begin{center}\\footnotesize\n\\begin{tabular}{llrrrr}',
                        '{\\footnotesize\n\\begin{longtable}{llrrrr}')
    body = body.replace('Pokritje (\\%)\\\\\n\\midrule\nPredsednik & 2000',
                        'Pokritje (\\%)\\\\\n\\midrule\n\\endhead\nPredsednik & 2000')
    body = body.replace('\\end{tabular}\n\\end{center}',
                        '\\end{longtable}\n}')
    body = body.replace(r'\begin{thebibliography}{99}',
                        '\\backmatter\n\\begin{thebibliography}{99}\n'
                        '\\addcontentsline{toc}{chapter}{\\bibname}')
    return PREAMBLE.replace('@@ABSTRACT@@', abstract) + body
