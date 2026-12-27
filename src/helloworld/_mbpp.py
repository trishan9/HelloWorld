"""Grading rules of MBPP+ (EvalPlus, Liu et al., 2023), followed case by case.

The data file stores inputs as JSON, so tuples and sets must be restored, and a few tasks
accept more than one answer. Task numbers and rules come from evalplus/data/mbpp.py and
evalplus/eval/ (Apache-2.0). `GRADER` runs inside the sandbox next to the answer.
"""

PAIRS = {2, 116, 132, 143, 222, 261, 273, 394, 399, 421, 424, 429, 470, 560, 579, 596, 616, 630}
PAIRS |= {726, 740, 744, 809}
ROWS = {63, 64, 70, 94, 120, 237, 272, 299, 400, 409, 417, 438, 473, 614, 780}


def restore(number: int, given: list) -> list:
    """The arguments of one test, with the types the task is about."""
    if number in PAIRS:
        return [tuple(x) for x in given]
    if number in ROWS:
        return [[tuple(row) for row in x] for x in given]
    if number in {75, 413, 444, 753}:
        return [[tuple(row) for row in given[0]], given[1]]
    if number in {106, 750}:
        return [given[0], tuple(given[1])]
    if number == 115:
        return [[set(x) if isinstance(x, list) and x else {} for x in given[0]]]
    if number == 124:
        return [float(given[0]), complex(given[1])]
    if number in {250, 405, 446, 617, 720, 763, 808}:
        return [tuple(given[0]), given[1]]
    if number in {259, 401, 445}:
        return [tuple(tuple(row) for row in x) for x in given]
    if number == 278:
        return [tuple(tuple(x) if isinstance(x, list) else x for x in given[0])]
    if number == 307:
        return [tuple(given[0]), given[1], given[2]]
    if number == 722:
        return [{k: tuple(v) for k, v in given[0].items()}, *given[1:]]
    if number == 252:
        return [complex(given[0])]
    if number in {580, 615, 791}:
        return list(_tuples(given))
    return given


def _tuples(x):
    return tuple(map(_tuples, x)) if isinstance(x, list) else x


GRADER = """
import copy
import math

SAME_MEMBERS = {
    "similar_elements", "find_char_long", "common_in_nested_lists", "extract_singly",
    "larg_nnum", "intersection_array", "find_dissimilar", "Diff",
}
NOT_NONE = {"check_str", "text_match_three", "text_starta_endb"}


def surface(base, height):
    return round(base**2 + 4 * (base * math.sqrt((base / 2) ** 2 + height**2)) / 2)


def digit_distance(a, b):
    a, b = str(a), str(b)
    size = max(len(a), len(b))
    return sum(abs(int(x) - int(y)) for x, y in zip(a.zfill(size), b.zfill(size)))


def all_floats(x):
    if isinstance(x, (list, tuple)) and x:
        return all(isinstance(i, float) for i in x)
    return isinstance(x, float)


def near(got, wanted, atol):
    if isinstance(wanted, (list, tuple)):
        return len(got) == len(wanted) and all(near(g, w, atol) for g, w in zip(got, wanted))
    if got == wanted or (got != got and wanted != wanted):
        return True
    return abs(got - wanted) <= atol + 1e-07 * abs(wanted)


def right(name, args, got, wanted, atol):
    if name == "are_equivalent" or (name == "sum_div" and got == 0):
        return True
    if name == "surface_Area" and abs(got - surface(*args)) <= atol:
        return True
    if name == "digit_distance_nums" and got == digit_distance(*args):
        return True
    if name in SAME_MEMBERS:
        return set(got) == set(wanted)
    if name in NOT_NONE:
        return got == wanted if isinstance(got, bool) else wanted == (got is not None)
    if got == wanted:
        return True
    if atol == 0 and all_floats(wanted):
        atol = 1e-6
    return atol != 0 and type(got) is type(wanted) and near(got, wanted, atol)


def grade(name, answer, official, inputs, atol):
    for args in inputs:
        wanted = official(*copy.deepcopy(args))
        if name in NOT_NONE and not isinstance(wanted, bool):
            wanted = wanted is not None
        got = answer(*copy.deepcopy(args))
        assert right(name, args, got, wanted, atol), f"{name}{tuple(args)!r}"[:300]
"""
