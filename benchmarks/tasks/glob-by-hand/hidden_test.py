import re

from solution import matches


def test_star():
    assert matches("*", "") == True
    assert matches("a*b*c", "aXXbYYc") == True
    assert matches("a*b", "abc") == False


def test_sets():
    assert matches("[abc]", "b") == True
    assert matches("[0-9a]z", "7z") == True
    assert matches("[!0-9]", "x") == True
    assert matches("[!0-9]", "") == False


def test_escape():
    assert matches("a\\*b", "a*b") == True
    assert matches("a\\*b", "axb") == False


def test_empty():
    assert matches("", "") == True
    assert matches("", "a") == False
    assert matches("?", "") == False


def test_fast():
    assert matches("*a" * 30 + "b", "a" * 200) == False


def test_no_imports():
    source = open("/work/solution.py").read()
    assert re.findall(r"\b(?:import|from) (?:re|fnmatch|glob)\b", source) == []
