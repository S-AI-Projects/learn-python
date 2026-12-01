"""Generators.

@see: https://www.learnpython.org/en/Generators

Generators are used to create iterators, but with a different approach. Generators are simple
functions which return an iterable set of items, one at a time, in a special way.

When an iteration over a set of item starts using the for statement, the generator is run. Once the
generator's function code reaches a "yield" statement, the generator yields its execution back to
the for loop, returning a new value from the set. The generator function can generate as many
values (possibly infinite) as it wants, yielding each one in its turn.
"""

import random


def lottery():
    """Generator function example.

    Here is a simple example of a generator function which returns random integers.
    This function decides how to generate the random numbers on its own, and executes the yield
    statements one at a time, pausing in between to yield execution back to the main for loop.

    Example: if randint supplies 1, 2, 3, and 10 in sequence, this generator
    yields [1, 2, 3, 10]. The first three calls use the inclusive range 1-10;
    the fourth uses the inclusive range 10-20.
    """
    # returns first 3 random numbers between 1 and 10
    # pylint: disable=unused-variable
    for _ in range(3):
        yield random.randint(1, 10)

    # returns a 4th number between 10 and 20
    yield random.randint(10, 20)


def test_generators():
    """Yield statement"""
    for number_index, random_number in enumerate(lottery()):
        if number_index < 3:
            assert 0 <= random_number <= 10
        else:
            assert 10 <= random_number <= 20


def test_lottery_matches_independent_reference():
    """Compare lottery output with 20 independently specified result sequences.

    The random source is controlled, so each expected result is deterministic.
    For example, [1, 2, 3, 10] must be yielded unchanged: the first three
    values use randint(1, 10), and the fourth uses randint(10, 20).
    """
    from unittest.mock import call, patch

    cases = [
        ([1, 1, 1, 10], [1, 1, 1, 10]),
        ([2, 2, 2, 11], [2, 2, 2, 11]),
        ([3, 3, 3, 12], [3, 3, 3, 12]),
        ([4, 4, 4, 13], [4, 4, 4, 13]),
        ([5, 5, 5, 14], [5, 5, 5, 14]),
        ([6, 6, 6, 15], [6, 6, 6, 15]),
        ([7, 7, 7, 16], [7, 7, 7, 16]),
        ([8, 8, 8, 17], [8, 8, 8, 17]),
        ([9, 9, 9, 18], [9, 9, 9, 18]),
        ([10, 10, 10, 20], [10, 10, 10, 20]),
        ([1, 5, 10, 20], [1, 5, 10, 20]),
        ([10, 5, 1, 10], [10, 5, 1, 10]),
        ([2, 4, 6, 12], [2, 4, 6, 12]),
        ([3, 6, 9, 15], [3, 6, 9, 15]),
        ([4, 8, 10, 18], [4, 8, 10, 18]),
        ([5, 1, 7, 19], [5, 1, 7, 19]),
        ([6, 2, 8, 11], [6, 2, 8, 11]),
        ([7, 3, 9, 13], [7, 3, 9, 13]),
        ([8, 4, 10, 16], [8, 4, 10, 16]),
        ([9, 2, 5, 17], [9, 2, 5, 17]),
    ]

    for supplied_values, expected_values in cases:
        with patch('src.additions.test_generators.random.randint',
                   side_effect=supplied_values) as mocked_randint:
            actual_values = list(lottery())

        assert actual_values == expected_values
        assert mocked_randint.call_args_list == [
            call(1, 10),
            call(1, 10),
            call(1, 10),
            call(10, 20),
        ]


def test_lottery_repeated_runs_are_deterministic():
    """Fresh generators with equivalent random inputs yield identical results."""
    from unittest.mock import patch

    first_values = [1, 5, 10, 20]
    second_values = [1, 5, 10, 20]

    with patch('src.additions.test_generators.random.randint',
               side_effect=first_values):
        first_result = list(lottery())

    with patch('src.additions.test_generators.random.randint',
               side_effect=second_values):
        second_result = list(lottery())

    assert first_result == [1, 5, 10, 20]
    assert second_result == [1, 5, 10, 20]
    assert first_result == second_result
