"""order({"build": ["test"], "test": []}) returns prerequisites first. Missing nodes and cycles raise ValueError.

Use: import topological_order; run python3 topological_order.py --test for self-tests.
Network: none; Python standard library only.
"""

from graphlib import TopologicalSorter


def order(dependencies):
    graph = {key: tuple(values) for key, values in dependencies.items()}
    if any(dep not in graph for values in graph.values() for dep in values):
        raise ValueError('missing prerequisite')
    return list(TopologicalSorter(graph).static_order())


def selftest():
    assert order({'build': ['test'], 'test': []}) == ['test', 'build']
    assert order({}) == []
    try:
        order({'build': ['test']})
    except ValueError:
        pass
    else:
        raise AssertionError('expected ValueError')


if __name__ == '__main__':
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--test', action='store_true', required=True)
    parser.parse_args()
    selftest()
    print('PASS')
