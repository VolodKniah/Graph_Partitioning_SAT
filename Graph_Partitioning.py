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
    language = {}  # domain_object -> variable_id
    v_i = {}       # variable_id -> domain_object
    clauses = set()
    variable = 1

    num_vertices = instance['num_vertices']
    max_cut = instance['max_cut']
    edges = instance['edges']

    # Balanced 2-way bisection requires an even number of vertices
    if num_vertices % 2 != 0:
        clauses.add(())
        return clauses, language, v_i

    # 1. Register vertex variables: ('v', vertex)
    vertex_vars = []
    for v in range(1, num_vertices + 1):
        key = ('v', v)
        language[key] = variable
        v_i[variable] = key
        vertex_vars.append(variable)
        variable += 1

    # 2. Register cut-edge variables: ('e', u, v)
    edge_vars = []
    for u, v in edges:
        key = ('e', u, v)
        language[key] = variable
        v_i[variable] = key
        edge_vars.append(variable)
        variable += 1

    # Constraint A: Exactly half of the vertices must be in Partition A (True)
    for c in all_clauses(vertex_vars, num_vertices // 2):
        clauses.add(c)

    # Constraint B: If endpoints differ in partition, force cut-edge variable True
    for u, v in edges:
        var_u = language[('v', u)]
        var_v = language[('v', v)]
        var_e = language[('e', u, v)]

        clauses.add((-var_u, var_v, var_e))
        clauses.add((var_u, -var_v, var_e))

    # Constraint C: At most `max_cut` edges can cross between partitions
    for c in max_clauses(edge_vars, max_cut):
        clauses.add(c)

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
    part_a = []
    part_b = []

    for lit in assignment:
        var_id = abs(lit)
        if var_id not in v_i:
            continue

        domain_obj = v_i[var_id]
        if domain_obj[0] == 'v':
            vertex = domain_obj[1]
            if lit > 0:
                part_a.append(vertex)
            else:
                part_b.append(vertex)

    part_a.sort()
    part_b.sort()
    set_a = set(part_a)
    cut_edges = [
        (u, v) for u, v in instance['edges']
        if (u in set_a) != (v in set_a)
    ]

    print(f"Partition A ({len(part_a)}): {' '.join(map(str, part_a))}")
    print(f"Partition B ({len(part_b)}): {' '.join(map(str, part_b))}")
    print(f"Cut edges ({len(cut_edges)} / {instance['max_cut']} allowed): {cut_edges}")


def main():
    if len(sys.argv) < 2:
        print(f'Usage: python {sys.argv[0]} <instance_file>')
        sys.exit(1)
    
    instance = parse_input(sys.argv[1])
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

if __name__ == '__main__':
    main()