import math

def run(data):
    data1 = parse_data(data)
    data2 = parse_data(data)
    return (part1(data1), part2(data2))

def parse_data(data):
    d = [l.split(": ")[1] for l in data.strip().split("\n")]
    return (d[0], int(d[1]), int(d[2]))


def part1(data):
    seed, start, length = data
    res = []
    i = 0
    while i < length:
        res.append(char_at(start-1+i, seed))
        i += 1
    return "".join(res)


def part2(data):
    seed, start, length = data
    start = start + 100000000000000
    return part1((seed,start, length))

def char_at(i, seed):
    if i < len(seed):
        return seed[i]
    n = i + 1 - len(seed)
    itr = get_iteration(n)
    idx_in_iter = iter_sum(itr) - n
    idx = itr - 1 + idx_in_iter
    return char_at(idx, seed)

def get_iteration(n):
    it = math.floor(math.sqrt(n*2+0.25) - 0.5)
    if it*(it+1)//2 >= n:
        return it
    else:
        return it+1

def iter_sum(n):
    return (n*(n+1))//2

def test():
    test_data = """
Seed: abcde
Password start: 60
Password length: 8
"""
    assert char_at(0, "abcde") == "a", "a"
    assert char_at(4, "abcde") == "e", "e"
    assert char_at(5, "abcde") == "a", "should be a"
    assert char_at(6, "abcde") == "c", "should be c"
    assert char_at(19, "abcde") == "e", "should be 19 e"
    assert part1(parse_data(test_data)) == "dceacbed", "Should be dceacbed"
    assert part2(parse_data(test_data)) == "edebcaac", "Should be edebcaac"
