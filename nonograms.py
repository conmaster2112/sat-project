import itertools
import subprocess
from argparse import ArgumentParser


def parse_input(filepath):
    with open(filepath) as f:
        lines = [
            line.strip() for line in f if line.strip() and not line.startswith("#")
        ]
    rows_cnt, cols_cnt = map(int, lines[0].split())
    clues = [[int(x) for x in line.split() if int(x) > 0] for line in lines[1:]]
    return rows_cnt, cols_cnt, clues[:rows_cnt], clues[rows_cnt : rows_cnt + cols_cnt]


def encode_line(var_ids, clue):
    clauses = []
    for bits in itertools.product((0, 1), repeat=len(var_ids)):
        blocks = [
            sum(1 for _ in grp) for val, grp in itertools.groupby(bits) if val == 1
        ]
        if blocks != clue:
            clauses.append([str(-v if b else v) for v, b in zip(var_ids, bits)])
    return clauses


def build_cnf(rows_cnt, cols_cnt, row_clues, col_clues):
    grid = [[r * cols_cnt + c + 1 for c in range(cols_cnt)] for r in range(rows_cnt)]
    cnf = []

    for r in range(rows_cnt):
        cnf.extend(encode_line(grid[r], row_clues[r]))

    for c in range(cols_cnt):
        col_vars = [grid[r][c] for r in range(rows_cnt)]
        cnf.extend(encode_line(col_vars, col_clues[c]))

    return rows_cnt * cols_cnt, cnf


def write_to_file(output_name, num_vars, cnf):
    with open(output_name, "w") as file:
        file.write(f"p cnf {num_vars} {len(cnf)}\n")
        file.writelines(" ".join(clause) + " 0\n" for clause in cnf)


def call_sat_solver(binary, file_input, verbosity=1):
    return subprocess.run(
        [f"./{binary}", "-model", f"-verb={verbosity}", file_input],
        check=False,
        stdout=subprocess.PIPE,
        text=True,
    )


if __name__ == "__main__":
    parser = ArgumentParser(description="Nonogram to DIMACS CNF generator")
    parser.add_argument("input", help="Path to nonogram instance file")
    parser.add_argument(
        "-o", "--output", default="temporary.cnf", help="Output DIMACS file"
    )
    parser.add_argument(
        "-s", "--solver", help="Optional SAT solver binary name (e.g. glucose)"
    )
    args = parser.parse_args()

    r_cnt, c_cnt, r_clues, c_clues = parse_input(args.input)
    num_vars, cnf = build_cnf(r_cnt, c_cnt, r_clues, c_clues)
    write_to_file(args.output, num_vars, cnf)

    if args.solver:
        res = call_sat_solver(args.solver, args.output)
        print(res.stdout)
