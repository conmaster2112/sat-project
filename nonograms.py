import itertools
import os
import re
import shutil
import subprocess
import time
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


def print_cnf(num_vars, cnf):
    print(f"p cnf {num_vars} {len(cnf)}")
    for clause in cnf:
        print(" ".join(clause) + " 0")


def call_sat_solver(binary, file_input, verbosity=1):
    if os.path.sep in binary or os.path.exists(binary):
        solver_cmd = binary
    elif os.path.exists(f"./{binary}"):
        solver_cmd = f"./{binary}"
    else:
        solver_cmd = shutil.which(binary) or f"./{binary}"

    return subprocess.run(
        [solver_cmd, "-model", f"-verb={verbosity}", file_input],
        check=False,
        stdout=subprocess.PIPE,
        text=True,
    )


def parse_solver_stats(solver_stdout):
    stats = {}
    patterns = {
        "restarts": r"c\s+restarts\s*:\s*(\S+)",
        "conflicts": r"c\s+conflicts\s*:\s*(\S+)",
        "decisions": r"c\s+decisions\s*:\s*(\S+)",
        "propagations": r"c\s+propagations\s*:\s*(\S+)",
        "cpu_time": r"c\s+CPU time\s*:\s*(\S+\s*s)",
    }
    for key, pattern in patterns.items():
        match = re.search(pattern, solver_stdout)
        if match:
            stats[key] = match.group(1)
    return stats


def print_stats(
    rows_cnt,
    cols_cnt,
    num_vars,
    num_clauses,
    encode_time,
    solve_time=None,
    solver_stdout=None,
):
    print("--- Statistics ---")
    print(f"Grid size    : {rows_cnt}x{cols_cnt}")
    print(f"Variables    : {num_vars}")
    print(f"Clauses      : {num_clauses}")
    print(f"Encoding time: {encode_time:.4f}s")
    if solve_time is not None:
        print(f"Solver time  : {solve_time:.4f}s")
    if solver_stdout:
        for key, value in parse_solver_stats(solver_stdout).items():
            label = key.replace("_", " ").capitalize()
            print(f"{label:<13}: {value}")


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

    print("SATISFIABLE")
    # Print grid: '█' for positive variable, ' ' for negative
    for r in range(rows_cnt):
        row_str = "".join(
            "██" if (r * cols_cnt + c + 1) in model else "  " for c in range(cols_cnt)
        )
        print(row_str)


if __name__ == "__main__":
    parser = ArgumentParser(description="Nonogram to DIMACS CNF generator and solver")
    parser.add_argument("input", nargs="?", help="Path to nonogram instance file")
    parser.add_argument(
        "-o", "--output", default="temporary.cnf", help="Output DIMACS file"
    )
    parser.add_argument(
        "-s", "--solver", help="Optional SAT solver binary name (e.g. glucose)"
    )
    parser.add_argument(
        "-v",
        "--verb",
        type=int,
        choices=[0, 1],
        default=1,
        help="Verbosity of the SAT solver (0 or 1)",
    )
    parser.add_argument(
        "--print-cnf",
        action="store_true",
        help="Print the constructed DIMACS CNF formula to stdout",
    )
    parser.add_argument(
        "--stats",
        action="store_true",
        help="Print basic encoding and solver statistics",
    )
    args = parser.parse_args()

    input_path = args.input
    if not input_path:
        parser.error("the following arguments are required: input (or -i/--input)")

    r_cnt, c_cnt, r_clues, c_clues = parse_input(input_path)

    t0 = time.perf_counter()
    num_vars, cnf = build_cnf_poly(r_cnt, c_cnt, r_clues, c_clues)
    encode_time = time.perf_counter() - t0

    write_to_file(args.output, num_vars, cnf)

    if args.print_cnf:
        print_cnf(num_vars, cnf)

    solve_time = None
    solver_stdout = None
    if args.solver:
        t1 = time.perf_counter()
        res = call_sat_solver(args.solver, args.output, args.verb)
        solve_time = time.perf_counter() - t1
        solver_stdout = res.stdout
        if args.verb == 1 and solver_stdout:
            print(solver_stdout)
        print_solution(solver_stdout, r_cnt, c_cnt)

    if args.stats:
        print_stats(
            r_cnt,
            c_cnt,
            num_vars,
            len(cnf),
            encode_time,
            solve_time=solve_time,
            solver_stdout=solver_stdout,
        )
