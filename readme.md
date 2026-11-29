# SAT Solver - Project

## Nonograms

> Proposed by Gary Duncan, Ian Gent

> Nonograms are a popular puzzle, which goes by different names in different countries. Solvers have to shade in squares in a grid so that blocks of consecutive shaded squares satisfy constraints given for each row and column. Constraints typically indicate the sequence of shaded blocks (e.g. 3,1,2 means that there is a block of 3, then a gap of unspecified size, a block of length 1, another gap, and then a block of length 2).

[https://www.csplib.org/Problems/prob012/](<>)

## Dokumentace

### Popis problému

Nonogram je mřížka o rozměrech $R \times C$, kde každý řádek a každý sloupec má zadanou posloupnost délek souvislých obarvených bloků (např. `3 1 2`). Úkolem je binárně obarvit políčka mřížky tak, aby souvislé obarvené bloky v každém řádku a sloupci odpovídaly zadání ve správném pořadí a mezi po sobě jdoucími bloky byla alespoň jedna prázdná buňka. Rozhodovací otázka zní: existuje takové obarvení? Úloha není optimalizačního typu, jde přímo o problém splnitelnosti.

Úloha není optamilzačního typu ale přímo SAT.

### Kódování do CNF

V `nonograms.py` jsou implementovány dva způsoby zakódování řádku/sloupce délky $L$ s nápovědou $(k_0, \dots, k_{B-1})$:

Prví iterace přes Exponenciální kódování

1. Budeme generovat CNF klauzule pro jednotlivé řádky a sloupce, pokud CNF je splňitelná potom nezáleží jak jsou řádky a sloupce generované, potom tedy není přímá spojitost mezi sloupci a řádky. Tedy B.U.N.O mějme (N) vstup pro daný řádek/sloupec, potom generujme všechny možné permutace a jejich CNF klauzule, dané klauzule musejí zajistit alespoň (N) proměných nastavených na T, a zároveň zakázat víc něž (N), poté zakázat všechny (N)-buněk které nejsou po sobě jdoucí. Např pro 2 ze tří (000, 001, 010, 100, 110, 011, 101, 111) jsou možné permutace, tedy jedříve se zbavit 000 to je jednoduše (A1|A2|A3), potom konrétních jedniček BUNO (A1|A2|-A3), následně jednoho případu dvojky která nesplňuje zadání (101) to se převeda na (-A1 | A2 | -A3), a ještě případ kdy jsou všechny nastavené na T, tedy (-A1 | -A2 | -A3). Tedy otázka je pouze jak dané řádky správně permutovat a vygenerovat nechtěné případy.

2. U polynomiální verze jsem to neřešil přes všechny možné permutace, ale buňky číslujeme od 1 do R*C (buňka r,c má číslo `r*C + c + 1`) a pro každý blok b a jeho možnou startovní pozici p zavedeme pomocnou proměnnou `sb,p` pro začátek b-tého bloku na pozici p. Pokud v řádku nebo sloupci žádné bloky nejsou (B = 0), všem buňkám zakážeme být 'true' (`-xi`). Jinak přidáme čtyři sady klauzulí: každý blok musí začít právě na jednom místě (aspoň někde přes `sb,p1 | sb,p2 | ...`a ne na dvou místech naráz přes`-sb,p | -sb,q`), bloky musí jít za sebou s mezerou aspoň jednoho políčka (když b začíná na p, další musí začít na pozici q alespoň `p + kb + 1`, tedy `-sb,p | sb+1,q1 | sb+1,q2 | ...`), když blok na p začne, musí obarvit všechny své buňky (`-sb,p | xi`), a žádná buňka nesmí být true, pokud ji nepřekrývá nějaký blok (`-xi | sb,p1 | sb,p2 | ...`).

## Uživatelská dokumentace

Základní použití:

```
python3 nonograms.py [-h] [-i INPUT] [-o OUTPUT] [-s SOLVER] [-v {0,1}] [--print-cnf] [--stats] [input]
```

Přepínače příkazové řádky:

- `-h`, `--help` : Zobrazí nápovědu a ukončí program.
- `input` : Cesta k souboru se zadáním nonogramu (lze předat i jako poziční argument).
- `-o OUTPUT`, `--output OUTPUT` : Výstupní soubor pro formát DIMACS CNF (výchozí: `temporary.cnf`).
- `-s SOLVER`, `--solver SOLVER` : Název nebo cesta k SAT solveru (např. `glucose`).
- `-v {0,1}`, `--verb {0,1}` : Úroveň výpisů SAT solveru (`0` = stručný výstup, `1` = plný výstup včetně statistik; výchozí `1`).
- `--print-cnf` : Vypíše vygenerovanou CNF formuli v DIMACS formátu na standardní výstup.
- `--stats` : Vypíše základní statistiky kódování a běhu SAT solveru.

### Formát vstupu

Vstupem je textový soubor (řádky začínající `#` jsou komentáře a prázdné řádky se ignorují):

- První řádek obsahuje dvě celá čísla `R C` (počet řádků a počet sloupců).
- Následuje `R` řádků s nápovědami pro jednotlivé řádky (délky bloků oddělené mezerou; `0` znamená prázdný řádek).
- Poté následuje `C` řádků s nápovědami pro jednotlivé sloupce ve stejném formátu.

### Formát výstupu

Pokud je použit přepínač `-s`, skript vypíše `SATISFIABLE` a nalezené řešení vykreslí jako mřížku ze znaků `██` (vyplněná buňka) a mezer (prázdná buňka). Pokud řešení neexistuje, vypíše `UNSATISFIABLE`.

## Přiložené instance

- `examples/solvable.txt`: Malá, ručně analyzovatelná splnitelná instance (`3x3`).
- `examples/unsolvable.txt`: Malá, ručně analyzovatelná nesplnitelná instance (`3x3`).
- `examples/64x64-0.4.txt`: Náhodně generovaná splnitelná instance `64x64` s hustotou `0.4`.
- `examples/64x64-0.6.txt`: Náhodně generovaná splnitelná instance `64x64` s hustotou `0.6`.
- `examples/64x64-0.8.txt`: Náhodně generovaná splnitelná instance `64x64` s hustotou `0.8`.
- `examples/big-128x128.txt`: Velká splnitelná instance `128x128`.

### Generování splnitelných instancí

Použil jsem JS protože lze spustit přímo ve prohlížeči a je to promě přirozenější psát

```js
function generateNonogram(size = 10, density = 0.65) {
  const grid = Array.from({ length: size }, () =>
    Array.from({ length: size }, () => (Math.random() < density ? 1 : 0)),
  );

  const getClues = (line) => {
    const blocks = [];
    let count = 0;
    for (const cell of line) {
      if (cell === 1) count++;
      else if (count > 0) {
        blocks.push(count);
        count = 0;
      }
    }
    if (count > 0) blocks.push(count);
    return blocks.length ? blocks.join(" ") : "0";
  };

  const rowClues = grid.map(getClues);
  const colClues = Array.from({ length: size }, (_, c) => getClues(grid.map((row) => row[c])));

  const puzzleInput = [`${size} ${size}`, ...rowClues, ...colClues].join("\n");

  console.log(grid.map((r) => r.map((v) => (v ? "#" : ".")).join("")).join("\n"));

  console.log(puzzleInput);

  return puzzleInput;
}

generateNonogram(15, 0.7);
```

## Experimenty

Experimenty byly spuštěny. Čas byl měřen pomocí přepínače `--stats`.

Testovali jsme vliv velikosti mřížky a hustoty zaplnění na počet proměnných, klauzulí a dobu řešení v SAT solveru Glucose:

Kupodivu hustota hraje větší roli než jsem si myslel:

- `python3 ./nonograms.py --solver ../glucose/glucose-simp ./examples/solvable.txt --stats`

```
--- Statistics ---
Grid size    : 3x3
Variables    : 27
Clauses      : 60
Encoding time: 0.0000s
Solver time  : 0.0021s
Restarts     : 1
Conflicts    : 0
Decisions    : 1
Propagations : 0
Cpu time     : 0.001526 s
```

- `python3 ./nonograms.py --solver ../glucose/glucose-simp ./examples/64x64-0.8.txt --stats`

```
Grid size    : 64x64
Variables    : 9533
Clauses      : 49545
Encoding time: 0.0331s
Solver time  : 0.0756s
Restarts     : 1
Conflicts    : 0
Decisions    : 1
Propagations : 9533
Cpu time     : 0.073663 s
```

- `python3 ./nonograms.py --solver ../glucose/glucose-simp ./examples/64x64-0.6.txt --stats`

```
Grid size    : 64x64
Variables    : 28483
Clauses      : 241900
Encoding time: 0.1479s
Solver time  : 1.6985s
Restarts     : 10
Conflicts    : 6683
Decisions    : 33027
Propagations : 1012904
Cpu time     : 1.64406 s
```

- `python3 ./nonograms.py --solver ../glucose/glucose-simp ./examples/64x64-0.52.txt --stat`

```
Grid size    : 64x64
Variables    : 36521
Clauses      : 367964
Encoding time: 0.2229s
Solver time  : 9.1249s
Restarts     : 177
Conflicts    : 64004
Decisions    : 203326
Propagations : 14949181
Cpu time     : 9.08367 s
```

## Odkazy

- [What is DIMACS CNF mentioned in sample project](https://jix.github.io/varisat/manual/0.2.0/formats/dimacs.html)
