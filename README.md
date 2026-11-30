# Documentation

## Problem Description
The graph partitioning problem (specifically, 2-way graph bisection) challenges us to split the vertices of an undirected graph into two equally sized subsets while minimizing the number of edges crossing between them. Specifically, given an undirected simple graph $G = (V, E)$ with an even number of vertices $|V| = n$, $|E| = m$ edges, and an integer $K \ge 0$, the decision variant asks whether $V$ can be partitioned into two disjoint subsets $A$ and $B$ of equal cardinality such that at most $K$ edges have one endpoint in $A$ and the other in $B$.

An example of a valid input format is:

```

# Two triangles connected by bridge (3, 4)
# 6 vertices, 7 edges, max_cut = 1
6 7 1
1 2
1 3
2 3
4 5
4 6
5 6
3 4
```
where blank lines and lines starting with '#' are ignored. The first non comment line is a header, the integers in which correspond to $|V|$, $|E|$ and $K$ respectively, delimited by spaces. Each subsequent line contains two integers 'u v' representing an undirected edge $\{u, v\} \in E$.

For the example above, a valid solution  partitions the vertices into $A = \{1, 2, 3\}$ and $B = \{4, 5, 6\}$, severing only the single bridge edge $(3, 4)$, which satisfies $1 \le 1$.

## Encoding

The problem is encodes using tow sets of propositional variables. Variables $x_v$ for each $v \in \{1, ..., n\}$ represent that vertex $v$ is assigned to partition $A$ ($x_v = True$) rather than Partition $B$ ($x_v = False$). Variables $c_e$ for each undirected edge $e = \{u, v\} \in E$ indicate whether the edge $e$ crosses the cut between Partition $A$ and Partition $B$.

To represent the decision problem of whether there exists a balanced bisection with at most $K$ cut edges, we use the following constraints:

- Parity check for balanced bisection

    If $n$ mod  $2 \neq 0$, an empty clause $()$ is added immediately, making the formula unsatisfiable.

- Cut-edge detection (one-way XOR implication for each $e = \{u, v\} \in E$)

    $(x_u \neq x_v) \implies c_e$, which translates directly into two clauses per edge:

    $(\neg x_u \vee x_v \vee c_e) \wedge (x_u \vee \neg x_v \vee c_e)$

    Note that the reverse implication $c_e \implies (x_u \neq x_v)$ is unnecessary because $c_e$ is only bounded from above; setting $c_e = \text{True}$ for an uncut edge only consumes cut budget without helping satisfy the formula.

- Exact balance constraint ($\sum_{v=1}^{n} x_v = n / 2$)

    At least $n / 2$ vertices must be in Partition $A$ and at most $n / 2$ vertices may be in Partition $A$.

- Cut budget constraint ($\sum_{e \in E} c_e \le K$)

    At most $K$ cut-edge variables may be assigned $\text{True}$

## User documentation

Prerequisites: Python 3 and the glucose SAT solver binary available in your system PATH.

Basic usage:
python Graph_Partitioning.py <instance_file>

## Example instances

* input_small_sat.txt: A 6-vertex, 7-edge graph consisting of two triangles connected by a single bridge edge, solvable with max_cut = 1.
* input_small_unsat.txt: A 4-vertex, 6-edge complete graph ($K_4$) with max_cut = 3; unsatisfiable because every balanced bisection forces $2 \times 2 = 4$ cut edges.
* input_large_sat.txt: A 12-vertex, 24-edge circulant graph $C_{12}$ with max_cut = 6.