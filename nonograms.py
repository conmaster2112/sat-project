import subprocess
from argparse import ArgumentParser


def write_to_file(output_name, vars, cnf):
    with open(output_name, "w") as file:
        file.write("p cnf " + str(vars) + " " + str(len(cnf)))
        file.writelines(" ".join(clausule) + " 0" for clausule in cnf)


def call_sar_solver(binary, file_input, verbosity=True):
    return subprocess.run(
        ["./" + binary, "-model", "-verb=" + str(verbosity), file_input],
        stdout=subprocess.PIPE,
    )
