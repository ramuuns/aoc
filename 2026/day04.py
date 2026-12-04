
def run(data):
    data1 = parse_data(data)
    data2 = parse_data(data)
    return (part1(data1), part2(data2))

def parse_data(data):
    return data.strip().split("\n")

def part1(data):
    return sum([min_len(line) for line in data])

def part2(data):
    line = "".join(data)
    return min_len(line)

def min_len(line):
    l = 1
    while l < len(line):
        if matches(l, line):
            break
        l += 1
    return l


def matches(plen, line):
    offset = 0
    chunks = []
    while offset < len(line):
        chunk = line[offset:offset+plen]
        for c in chunks:
            if not chunk_match(chunk, c):
                return False
        chunks.append(chunk)
        offset += plen
    return True

def chunk_match(chunk1, chunk2):
    for i, c in enumerate(chunk1):
        if c == "?" or  chunk2[i] == "?":
            continue
        if c != chunk2[i]:
            return False
    return True

def test():
    test_data = """rgbrgbrgbr
?rv
o??v???y
??bg?v??
??b?????
???
"""
    assert part1(parse_data(test_data)) == 16, "Should be 16"
    test_data_2 = """rro??
?g
?g???
??r?????
??g?
??
yy?v?o
???v
b?g??
?y??v?or
????r?o
??
?????
?r??v?r
"""
    assert part2(parse_data(test_data_2)) == 16, "Should be 16"
