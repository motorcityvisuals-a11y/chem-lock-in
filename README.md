# CHEM LOCK IN

One all-in-one chemistry program for the **TI-84 Plus CE**. One file: `build/CHEM.8xp`. Nothing else needs to be on the calculator.

## Install
1. Download [`build/CHEM.8xp`](build/CHEM.8xp).
2. Open TI Connect CE, plug in the calculator, and drag the file onto it.
3. On the calculator: `prgm` → `CHEM` → `enter`.

## What's inside
| Page 1 | Page 2 |
|---|---|
| Sig figs: count, round, x /, + − | Electron config (atoms and ions), orbitals in level n |
| Sci notation: to and from | Moles: molar mass + %, 8 mole conversions, empirical + molecular formula |
| Units: metric prefixes, temperature, English↔metric, factor-label chain | Balance an equation + count atoms on each side |
| Density: find D, M or V; water displacement; box volume | Light: E = hν, c = λν, E = hc/λ (all six directions) |
| Atoms: p/n/e, element from p/n/e, average atomic mass, % of 2 isotopes | Nuclear: decay products, amount left, time, half-life |
| Periodic table: look up any of 118 elements, find by group + period, trends | Class notes: Ch 1, 2, 4, 5, 6, 7, 8-9 (from [NOTES.md](NOTES.md)) |
| Ion charges: by group or symbol, ionic formula (criss-cross) | |

Every answer shows the formula, your numbers, what the calculator gets, the sig-fig rule used, and the final answer with units.

## Typing tips
- Element symbols in capitals: `CL`, `NA`, `FE`.
- Big and small numbers: `6.02E23` or `6.02*10^23` (the minus key or `(-)` both work).
- Commas are fine: `52,300,000`.
- Wrong input gets a plain message, like `ERROR: MUST BE MORE THAN 0`.

## Building it yourself
`pip install tivars`, then `python build.py`. The program lives in `src/` (`main*.txt`, plus shared parts in `src/macros/`); the build fills in the element tables and writes `build/CHEM.8xp` and a readable `build/CHEM.txt`.
