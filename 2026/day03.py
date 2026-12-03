
def run(data):
    data1 = parse_data(data)
    data2 = parse_data(data)
    return (part1(data1), part2(data2))

def parse_data(data):
    return [list(line) for line in data.strip().split("\n")]

def part1(data):
    squares = 0
    for y, line in enumerate(data):
        for x, c in enumerate(line):
            if c == "#":
                offset = 1
                while y+offset < len(data) and x+offset < len(line):
                    if data[y][x+offset] == "#" and data[y+offset][x] == "#" and data[y+offset][x+offset] == "#":
                        squares += 1
                    offset += 1

    return squares

def part2(data):
    squares = 0
    for y, line in enumerate(data):
        for x, c in enumerate(line):
            if c == "#":
                offset_rot = 0
                while x - offset_rot >= 0 and y+offset_rot < len(data):
                    offset = 1
                    while y+offset < len(data) and x+offset < len(line) and y+offset+offset_rot < len(data):
                        if data[y+offset_rot][x+offset] == "#" and data[y+offset][x-offset_rot] == "#" and data[y+offset+offset_rot][x+offset-offset_rot] == "#":
                            squares += 1
                        offset += 1
                    offset_rot += 1

    return squares


def test():
    test_data = """
#...#
.....
.....
.....
#...#
"""
    test_data_2 = """
#.###
.##.#
##.##
.#.#.
.##.#
"""
    test_data_3 = """
.##..
.##.#
.....
#.##.
..##.
"""
    test_data_4 = """
#.#.#
.....
#.#.#
.....
#.#.#
"""
    test_data_5 = """
#####
#####
#####
#####
#####
"""
    test_data_7 = """
#######
#######
#######
#######
#######
#######
#######
"""
    test_data_8 = """
.#...
....#
.....
#....
...#.
"""
    assert part1(parse_data(test_data)) == 1, "Should be 1"
    assert part1(parse_data(test_data_2)) == 1, "Should be 1"
    assert part1(parse_data(test_data_3)) == 2, "Should be 2"
    assert part1(parse_data(test_data_4)) == 5, "Should be 5"
    assert part1(parse_data(test_data_5)) == 30, "Should be 30"

    assert part2(parse_data(test_data)) == 1, "Should be 1"
    assert part2(parse_data(test_data_2)) == 5, "Should be 5"
    assert part2(parse_data(test_data_4)) == 6, "Should be 6"
    assert part2(parse_data(test_data_7)) == 196, "Should be 196"
    assert part2(parse_data(test_data_8)) == 1, "Should be 1"
