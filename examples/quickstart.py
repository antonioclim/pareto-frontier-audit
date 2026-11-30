"""A small constructed example of individual and joint skyline certificates."""
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from pareto import Model, INF, membership


def main():
    if not __debug__:
        raise SystemExit('Run without -O: validation uses assertions.')
    # Maximise both criteria; retain at least two of the three declared levels.
    rows = np.array([[2, 3], [3, 2], [1, 3], [2, 2]])
    model = Model([3, 3])
    unique, inverse, multiplicity, maximal, challengers, exit_cost, entry_cost, _, _ = model.solve(rows)
    print('profile       maximal  entry  exit')
    for row, flag, enter, leave in zip(rows, maximal[inverse], entry_cost[inverse], exit_cost[inverse]):
        print(f'{tuple(map(int, row))!s:13} {str(bool(flag)):7} {int(enter):5} '
              f'{"inf" if leave == INF else str(int(leave)):>5}')
    assert entry_cost[inverse][2:].tolist() == [1, 2]
    targets = rows[2:]
    deleted, trace = model.closure(model.rules(targets, challengers))
    print('Joint certificate (one-based axes, cut after category):',
          sorted((model.cuts[i][0] + 1, model.cuts[i][1]) for i in deleted))
    print('Jointly admissible:', model.allowed(deleted))
    assert not model.allowed(deleted)
    # Check each individual minimum by reconstructing the actual quotient.
    for target in targets:
        cuts, _ = model.closure(model.rules([target], challengers))
        assert model.allowed(cuts)
        q = model.project(rows, cuts)
        assert membership(q, q)[np.flatnonzero(np.all(rows == target, axis=1))[0]]


if __name__ == '__main__':
    main()
