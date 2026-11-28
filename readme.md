# SAT Solver - Project

## Nonograms

> Proposed by Gary Duncan, Ian Gent

> Nonograms are a popular puzzle, which goes by different names in different countries. Solvers have to shade in squares in a grid so that blocks of consecutive shaded squares satisfy constraints given for each row and column. Constraints typically indicate the sequence of shaded blocks (e.g. 3,1,2 means that there is a block of 3, then a gap of unspecified size, a block of length 1, another gap, and then a block of length 2).

[https://www.csplib.org/Problems/prob012/](<>)

### Documentace

#### Popis problému

Nonogram je mřížka n×m, kde každý řádek a sloupec má zadání (posloupnost délek bloků, např. 3,1,2). Úkolem je (binárně) obarvit některá políčka tak, aby souvislé obarvené bloky v každém řádku a sloupci odpovídaly zadání ve správném pořadí a byla mezi nimi alespoň jedna prázdná buňka. Rozhodovací otázka zní: existuje takové obarvení?

Úloha není optamilzačního typu ale přímo SAT.

#### Encoding

# SAT Solver - Project

## Nonograms

> Proposed by Gary Duncan, Ian Gent

> Nonograms are a popular puzzle, which goes by different names in different countries. Solvers have to shade in squares in a grid so that blocks of consecutive shaded squares satisfy constraints given for each row and column. Constraints typically indicate the sequence of shaded blocks (e.g. 3,1,2 means that there is a block of 3, then a gap of unspecified size, a block of length 1, another gap, and then a block of length 2).

[https://www.csplib.org/Problems/prob012/](<>)

### Documentace

#### Popis problému

Nonogram je mřížka n×m, kde každý řádek a sloupec má zadání (posloupnost délek bloků, např. 3,1,2). Úkolem je (binárně) obarvit některá políčka tak, aby souvislé obarvené bloky v každém řádku a sloupci odpovídaly zadání ve správném pořadí a byla mezi nimi alespoň jedna prázdná buňka. Rozhodovací otázka zní: existuje takové obarvení?

Úloha není optamilzačního typu ale přímo SAT.

#### Enkódování

Budeme generovat CNF klauzule pro jednotlivé řádky a sloupce, pokud CNF je splňitelná potom nezáleží jak jsou řádky a sloupce generované, potom tedy není přímá spojitost mezi sloupci a řádky. Tedy B.U.N.O mějme (N) vstup pro daný řádek/sloupec, potom generujme všechny možné permutace a jejich CNF klauzule, dané klauzule musejí zajistit alespoň (N) proměných nastavených na T, a zároveň zakázat víc něž (N), poté zakázat všechny (N)-buněk které nejsou po sobě jdoucí. Např pro 2 ze tří (000, 001, 010, 100, 110, 011, 101, 111) jsou možné permutace, tedy jedříve se zbavit 000 to je jednoduše (A1|A2|A3), potom konrétních jedniček BUNO (A1|A2|-A3), následně jednoho případu dvojky která nesplňuje zadání (101) to se převeda na (-A1 | A2 | -A3), a ještě případ kdy jsou všechny nastavené na T, tedy (-A1 | -A2 | -A3). Tedy otázka je pouze jak dané řádky správně permutovat a vygenerovat nechtěné případy.

#### Generování satisfiable případů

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

## Links

- [What is DIMACS CNF mentioned in sample project](https://jix.github.io/varisat/manual/0.2.0/formats/dimacs.html)
