# SAT Solver - Project

## Nonograms

> Proposed by Gary Duncan, Ian Gent

> Nonograms are a popular puzzle, which goes by different names in different countries. Solvers have to shade in squares in a grid so that blocks of consecutive shaded squares satisfy constraints given for each row and column. Constraints typically indicate the sequence of shaded blocks (e.g. 3,1,2 means that there is a block of 3, then a gap of unspecified size, a block of length 1, another gap, and then a block of length 2).

[https://www.csplib.org/Problems/prob012/]()

## Dokumentace

### Popis problému

Nonogram je mřížka o rozměrech $R \times C$, kde každý řádek a každý sloupec má zadanou posloupnost délek souvislých obarvených bloků (např. `3 1 2`). Úkolem je binárně obarvit políčka mřížky tak, aby souvislé obarvené bloky v každém řádku a sloupci odpovídaly zadání ve správném pořadí a mezi po sobě jdoucími bloky byla alespoň jedna prázdná buňka. Rozhodovací otázka zní: existuje takové obarvení? Úloha není optimalizačního typu, jde přímo o problém splnitelnosti.

Úloha není optamilzačního typu ale přímo SAT.

### Kódování do CNF

V `nonograms.py` jsou implementovány dva způsoby zakódování řádku/sloupce délky $L$ s nápovědou $(k_0, \dots, k_{B-1})$:

Prví iterace přes Exponenciální kódování

1. Budeme generovat CNF klauzule pro jednotlivé řádky a sloupce, pokud CNF je splňitelná potom nezáleží jak jsou řádky a sloupce generované, potom tedy není přímá spojitost mezi sloupci a řádky. Tedy B.U.N.O mějme (N) vstup pro daný řádek/sloupec, potom generujme všechny možné permutace a jejich CNF klauzule, dané klauzule musejí zajistit alespoň (N) proměných nastavených na T, a zároveň zakázat víc něž (N), poté zakázat všechny (N)-buněk které nejsou po sobě jdoucí. Např pro 2 ze tří (000, 001, 010, 100, 110, 011, 101, 111) jsou možné permutace, tedy jedříve se zbavit 000 to je jednoduše (A1|A2|A3), potom konrétních jedniček BUNO (A1|A2|-A3), následně jednoho případu dvojky která nesplňuje zadání (101) to se převeda na (-A1 | A2 | -A3), a ještě případ kdy jsou všechny nastavené na T, tedy (-A1 | -A2 | -A3). Tedy otázka je pouze jak dané řádky správně permutovat a vygenerovat nechtěné případy.

1. **Polynomiální kódování (`build_cnf_poly` / `encode_line_poly` – výchozí):**
   - Buňky mřížky jsou zakódovány proměnnými $1 \dots R \cdot C$ (proměnná pro buňku $(r, c)$ má číslo $r \cdot C + c + 1$).
   - Pro každý blok $b \in \{0, \dots, B-1\}$ a každou přípustnou počáteční pozici $p \in [\text{min\_p}, \text{max\_p}]$ zavedeme pomocnou proměnnou $s_{b,p}$ s významem „$b$-tý blok začíná na pozici $p$“.
   - Pokud je zadání prázdné ($B = 0$), přidáme jednotkové klauzule $\neg x_i$ pro všechny buňky dané linie.
   - Jinak přidáme čtyři skupiny klauzulí:
     1. **Právě jeden začátek pro každý blok**: alespoň jedna pozice ($\bigvee_p s_{b,p}$) a nejvýše jedna pozice ($\neg s_{b,p} \lor \neg s_{b,q}$ pro $p < q$).
     2. **Pořadí a mezery mezi bloky**: pokud $b$-tý blok začíná na $p$, musí $(b+1)$-ní blok začít na některé pozici $q \ge p + k_b + 1$, tedy $\neg s_{b,p} \lor \bigvee_{q \ge p + k_b + 1} s_{b+1, q}$.
     3. **Pokrytí buněk blokem**: pokud $s_{b,p}$ platí, musí být obarveny všechny buňky $i \in [p, p + k_b)$, tedy $\neg s_{b,p} \lor x_i$.
     4. **Žádné nepokryté obarvené buňky**: buňka $x_i$ může být obarvena jen tehdy, pokud ji pokrývá alespoň jeden blok, tedy $\neg x_i \lor \bigvee_{p \le i < p + k_b} s_{b,p}$.

> Proposed by Gary Duncan, Ian Gent

## Uživatelská dokumentace

Základní použití:

```
python3 nonograms.py [-h] [-i INPUT] [-o OUTPUT] [-s SOLVER] [-v {0,1}] [--print-cnf] [--stats] [input]
```

Přepínače příkazové řádky:

- `-h`, `--help` : Zobrazí nápovědu a ukončí program.
- `-i INPUT`, `--input INPUT` : Cesta k souboru se zadáním nonogramu (lze předat i jako poziční argument).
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

| Instance          | Velikost | Proměnné | Klauzule | Čas (s) | Výsledek |
| ----------------- | :------: | -------: | -------: | ------: | :------: |
| `solvable.txt`    |   3x3    |       27 |       60 |     ... |   SAT    |
| `unsolvable.txt`  |   3x3    |      ... |      ... |     ... |  UNSAT   |
| `64x64-0.4.txt`   |  64x64   |      ... |      ... |     ... |   SAT    |
| `64x64-0.6.txt`   |  64x64   |      ... |      ... |     ... |   SAT    |
| `64x64-0.8.txt`   |  64x64   |      ... |      ... |     ... |   SAT    |
| `big-128x128.txt` | 128x128  |      ... |      ... |     ... |   SAT    |

## Odkazy

- [What is DIMACS CNF mentioned in sample project](https://jix.github.io/varisat/manual/0.2.0/formats/dimacs.html)
