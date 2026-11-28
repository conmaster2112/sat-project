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


def encode_line_poly(cell_vars, clue, next_var):
    L = len(cell_vars)
    clauses = []

    if not clue:
        for v in cell_vars:
            clauses.append([str(-v)])
        return clauses, next_var

    B = len(clue)
    starts = []
    for b in range(B):
        min_p = sum(clue[:b]) + b
        max_p = L - (sum(clue[b:]) + (B - 1 - b))
        s_vars = {p: next_var + i for i, p in enumerate(range(min_p, max_p + 1))}
        next_var += len(s_vars)
        starts.append(s_vars)

        clauses.append([str(v) for v in s_vars.values()])
        p_list = list(s_vars.values())
        for i in range(len(p_list)):
            for j in range(i + 1, len(p_list)):
                clauses.append([str(-p_list[i]), str(-p_list[j])])

    for b in range(B - 1):
        for p, v_p in starts[b].items():
            valid_next = [
                str(v_q) for q, v_q in starts[b + 1].items() if q >= p + clue[b] + 1
            ]
            clauses.append([str(-v_p)] + valid_next)

    for i in range(L):
        cover_vars = []
        for b in range(B):
            for p, v_p in starts[b].items():
                if p <= i < p + clue[b]:
                    cover_vars.append(v_p)
                    clauses.append([str(-v_p), str(cell_vars[i])])
        clauses.append([str(-cell_vars[i])] + [str(v) for v in cover_vars])

    return clauses, next_var


def build_cnf_poly(rows_cnt, cols_cnt, row_clues, col_clues):
    grid = [[r * cols_cnt + c + 1 for c in range(cols_cnt)] for r in range(rows_cnt)]
    next_var = rows_cnt * cols_cnt + 1
    cnf = []

    for r in range(rows_cnt):
        line_clauses, next_var = encode_line_poly(grid[r], row_clues[r], next_var)
        cnf.extend(line_clauses)

    for c in range(cols_cnt):
        col_vars = [grid[r][c] for r in range(rows_cnt)]
        line_clauses, next_var = encode_line_poly(col_vars, col_clues[c], next_var)
        cnf.extend(line_clauses)

    return next_var - 1, cnf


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


def print_solution(solver_stdout, rows_cnt, cols_cnt):
    if "UNSATISFIABLE" in solver_stdout:
        print("UNSATISFIABLE")
        return

    # Collect all literals from 'v ...' lines in DIMACS solver output
    model = set()
    for line in solver_stdout.splitlines():
        if line.startswith("v "):
            model.update(int(x) for x in line.split()[1:] if x != "0")

    if not model:
        print("No model found in solver output.")
        return

    # Print grid: '█' for positive variable, ' ' for negative
    for r in range(rows_cnt):
        row_str = "".join(
            "██" if (r * cols_cnt + c + 1) in model else "  " for c in range(cols_cnt)
        )
        print(row_str)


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
    print("Building CNF file")
    num_vars, cnf = build_cnf_poly(r_cnt, c_cnt, r_clues, c_clues)
    print("Writing CNF file")
    write_to_file(args.output, num_vars, cnf)

    if args.solver:
        print("Calling sat solver")
        res = call_sat_solver(args.solver, args.output)
        print(res.stdout)
        print_solution(res.stdout, r_cnt, c_cnt)
