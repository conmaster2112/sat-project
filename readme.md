# SAT Solver - Project

## Nonograms

> Proposed by Gary Duncan, Ian Gent

> Nonograms are a popular puzzle, which goes by different names in different countries. Solvers have to shade in squares in a grid so that blocks of consecutive shaded squares satisfy constraints given for each row and column. Constraints typically indicate the sequence of shaded blocks (e.g. 3,1,2 means that there is a block of 3, then a gap of unspecified size, a block of length 1, another gap, and then a block of length 2).

[https://www.csplib.org/Problems/prob012/](<>)

### Documentace

#### Popis problému

Nonogram je mřížka n×m, kde každý řádek a sloupec má zadání (posloupnost délek bloků, např. 3,1,2). Úkolem je (binárně) obarvit některá políčka tak, aby souvislé obarvené bloky v každém řádku a sloupci odpovídaly zadání ve správném pořadí a byla mezi nimi alespoň jedna prázdná buňka. Rozhodovací otázka zní: existuje takové obarvení?

Úloha není optamilzačního typu ale přímo SAT.

#### Jazyk

Nechť $R$ a $C$ je počet rádků a sloupců, potom řádek $a_i = (a_{i,1}, \cdots, a_{i,k})$ kde k je počet blocků pro daný řádek, b.u.n.o. pro sloupce, Nechť $I=\{1,\cdots,R\}$ je index pro řádky a $J=\{1,\cdots,C\}$ jsou indexy pro sloupce. Potom rozhodovací proměnné $\forall (i,j) \in I \times J: x_{i,j} \in \{0,1\}$.

## Links

- [What is DIMACS CNF mentioned in sample project](https://jix.github.io/varisat/manual/0.2.0/formats/dimacs.html)
