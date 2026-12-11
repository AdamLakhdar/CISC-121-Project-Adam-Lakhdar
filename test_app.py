# Tests for the merge sort and the input validation.
# Run with:  python test_app.py
# sorted() is only used here to CHECK the answer, never in the app itself.

import random
from app import parse_stops, merge_sort


def expected_order(stops):
    # Python's sorted() is stable too, so this is the "correct answer"
    return sorted(stops, key=lambda s: s["crowd"], reverse=True)


def check(name, stops):
    result, steps = merge_sort(stops)
    assert result == expected_order(stops), f"{name} FAILED: {result}"
    print(f"PASS  {name}  ({len(steps)} steps)")


def check_error(name, text):
    try:
        parse_stops(text)
        print(f"FAIL  {name}: no error was raised")
        assert False
    except ValueError as e:
        print(f"PASS  {name}  -> {e}")


def s(name, crowd):
    return {"name": name, "crowd": crowd}


# ---- sorting tests ----
check("typical list", [s("A", 12), s("B", 40), s("C", 3), s("D", 25)])
check("single stop", [s("A", 5)])
check("two stops", [s("A", 1), s("B", 9)])
check("already sorted", [s("A", 50), s("B", 30), s("C", 10)])
check("reverse sorted", [s("A", 10), s("B", 30), s("C", 50)])
check("all the same", [s("A", 7), s("B", 7), s("C", 7), s("D", 7)])
check("ties keep input order", [s("A", 20), s("B", 42), s("C", 20), s("D", 42)])
check("zeros", [s("A", 0), s("B", 0), s("C", 3)])
check("max size (20 stops)", [s(f"Stop{i}", random.randint(0, 100)) for i in range(20)])

# merge sort must not change the original list
original = [s("A", 3), s("B", 9)]
merge_sort(original)
assert original == [s("A", 3), s("B", 9)]
print("PASS  original list is unchanged")

# 200 random lists
for trial in range(200):
    size = random.randint(1, 20)
    data = [s(f"S{i}", random.randint(0, 60)) for i in range(size)]
    result, _ = merge_sort(data)
    assert result == expected_order(data)
print("PASS  200 random lists")

# ---- parsing tests ----
assert parse_stops("ARC, 18\n\nGoodes Hall , 35 ") == [s("ARC", 18), s("Goodes Hall", 35)]
print("PASS  blank lines and extra spaces are handled")

check_error("empty input", "   ")
check_error("missing comma", "ARC 18")
check_error("too many commas", "ARC, 18, 4")
check_error("not a number", "ARC, lots")
check_error("decimal number", "ARC, 4.5")
check_error("negative number", "ARC, -3")
check_error("missing name", ", 12")
check_error("number too big", "ARC, 5000")
check_error("too many stops", "\n".join(f"Stop{i}, 1" for i in range(21)))

print("\nAll tests passed!")
