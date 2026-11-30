import sys
import subprocess
from itertools import combinations


def min_clauses(vars, k):
    clauses = []
    n = len(vars)
    m = n - k + 1
    if m < 0:
        return [()]
    for subset in combinations(vars, m):
        clauses.append(tuple(subset))
    return clauses


def max_clauses(vars, k):
    clauses = []
    for subset in combinations(vars, k + 1):
        clauses.append(tuple(-v for v in subset))
    return clauses


def all_clauses(vars, k):
    return min_clauses(vars, k) + max_clauses(vars, k)


def parse_input(filepath):
    edges = []
    num_vertices = 0
    num_edges = 0
    max_cut = 0

    with open(filepath, 'r') as f:
        header_parsed = False
        for line in f:
            line = line.strip()
            if not line or line.startswith('#'):
                continue

            parts = line.split()
            if not header_parsed:
                num_vertices = int(parts[0])
                num_edges = int(parts[1])
                max_cut = int(parts[2])
                header_parsed = True
            else:
                u, v = int(parts[0]), int(parts[1])
                edges.append((u, v))

    return {
        'num_vertices': num_vertices,
        'num_edges': num_edges,
        'max_cut': max_cut,
        'edges': edges
    }


def encode_to_cnf(instance):
    language = {}
    v_i = {}
    clauses = set()
    variable = 1

    # Register domain variables in language / v_i and add clauses to `clauses`

    return clauses, language, v_i


def write_dimacs(clauses, num_vars, filename='input.cnf'):
    with open(filename, 'w') as f:
        f.write(f'p cnf {num_vars} {len(clauses)}\n')
        for c in clauses:
            for lit in c:
                f.write(str(lit) + ' ')
            f.write('0\n')


def run_glucose(cnf_file='input.cnf', out_file='output.txt'):
    result = subprocess.run(
        ['glucose', '-model', cnf_file],
        capture_output=True,
        text=True
    )
    with open(out_file, 'w') as f:
        f.write(result.stdout)


def parse_output(out_file='output.txt'):
    with open(out_file) as o:
        stats = ''
        l = o.readline()
        while l and l[0] != 's':
            stats += l
            l = o.readline()

        if l and l[2] == 'S':
            assignment = []
            l = o.readline()
            for x in l.strip().split():
                if x == 'v':
                    continue
                if x == '0':
                    break
                assignment.append(int(x))
            return True, assignment, stats

        return False, [], stats


def decode_and_print(assignment, v_i, instance):
    # Map signed variable IDs in `assignment` back via `v_i` and print solution
    pass


def main():
    if len(sys.argv) < 2:
        print(f'Usage: python {sys.argv[0]} <instance_file>')
        sys.exit(1)
    
    instance = parse_input()
    clauses, language, v_i = encode_to_cnf(instance)
    write_dimacs(clauses, len(language), 'input.cnf')
    run_glucose('input.cnf', 'output.txt')

    satisfiable, assignment, stats = parse_output('output.txt')
    if satisfiable:
        print('Satisfiable!')
        decode_and_print(assignment, v_i, instance)
    else:
        print('Unsatisfiable!')

    print('For stats print "s", for CNF formula print "c", for both print "s+c"')
    with open('input.cnf') as f:
        appendix = input()
        if appendix == 's':
            print(stats)
        elif appendix == 'c':
            print(f.read())
        elif appendix == 's+c':
            print(stats + f.read())