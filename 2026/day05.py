import itertools
import sys
sys.setrecursionlimit(40000)

def run(data):
    data1 = parse_data(data)
    data2 = parse_data(data)
    return (part1(data1), part2(data2))

def parse_data(data):
    return [make_instr(instr) for instr in data.strip().split(" ")]

def part1(data):
    values = set()
    for a,b,c in itertools.product(data, repeat=3):
        x = 0
        values.add(a(x))
        values.add(b(a(x)))
        values.add(c(b(a(x))))
    return sum(values)

def part2(data):
    return sum(push_the_buttons(data, set([0]), 0))

def push_the_buttons(funcs, seen, value):
    for f in funcs:
        v = f(value)
        if v <= 9999 and not v in seen:
            seen.add(v)
            seen = push_the_buttons(funcs, seen, v)

    return seen

def make_instr(instr):
    if instr == "[bksp]":
        return lambda x : x // 10
    if instr == "[oct]":
        return lambda x : int(oct(x).split("o")[1])
    if instr[1] == "*":
        num = int(instr[2:-1])
        return lambda x : x * num
    if instr[1] == "/":
        num = int(instr[2:-1])
        return lambda x : x // num
    if instr[2] == "-":
        a = instr[1:2]
        b = instr[4:5]
        return lambda x: int(str(x).replace(a,b))
    num = instr[1:2]
    return lambda x: int(str(x)+num)

def test():
    test_data = """
[9] [*9] [/2] [1->9] [oct] [bksp]
"""
    assert part1(parse_data(test_data)) == 4268, "Should be 4268"
    assert part2(parse_data(test_data)) == 35332647, "Should be 35332647"
