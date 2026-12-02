import collections

def run(data):
    data1 = parse_data(data)
    data2 = parse_data(data)
    return (part1(data1), part2(data2))

def parse_data(data):
    return list(data.strip())

def part1(data):
    setup = { 'r' : 0, 'o': 1, 'y': 2, 'g': 3, 'b': 4, 'v': 5 }
    steps = 0
    c = 'r'
    for p in data:
        next_pos = setup[p]
        pos = setup[c]
        if next_pos > pos:
            steps += next_pos - pos
        else:
            steps += 6 + next_pos - pos
        c = p
    return steps

def part2(data):
    setup = { 'r' : 0, 'o': 1, 'y': 2, 'g': 3, 'b': 4, 'v': 5 }
    counts = collections.Counter(data)
    order = ['r', 'v' ,'b', 'g', 'y', 'o']
    steps = 0
    c = 'r'
    for p in order:
        next_pos = setup[p]
        pos = setup[c]
        if counts[p] > 0:
            if next_pos > pos:
                steps += next_pos - pos + 6*(counts[p] - 1)
            else:
                steps += 6 + next_pos - pos + 6*(counts[p] - 1)
            c = p
    return steps


def test():
    test_data = """
_SOME_NONSENSE_
"""
    assert part1(parse_data("obbvb")) == 16, "Should be 16"
    assert part1(parse_data("roygbv")) == 11, "Should be 11"
    assert part1(parse_data("vbgyor")) == 30, "Should be 30"
    assert part1(parse_data("vvvvvv")) == 35, "Should be 35"
    assert part2(parse_data("rybryb")) == 32, "Should be 32"
    assert part2(parse_data("vrvbvg")) == 33, "Should be 33"
    assert part2(parse_data("groovyyoyo")) == 55, "Should be 55"
    assert part2(parse_data("roygbvroygbvroygbv")) == 103, "Should be 103"
