from collections import defaultdict

def run(data):
    data1 = parse_data(data)
    data2 = parse_data(data)
    return (part1(data1), part2(data2))

def parse_data(data):
    return [int(line) for line in data.strip().split("\n")]

def part1(data):
    crate_sum_by_id = defaultdict(int)
    for item in data:
        crate_sum_by_id[item] += 1
    top = 0
    top_cnt = 0
    second = 0
    second_cnt = 0
    third = 0
    third_cnt = 0
    for idx, cnt in crate_sum_by_id.items():
        if cnt >= top_cnt:
            third = second
            third_cnt = second_cnt
            second = top
            second_cnt = top_cnt
            top = idx
            top_cnt = cnt
        elif cnt >= second_cnt:
            third = second
            third_cnt = second_cnt
            second = idx
            second_cnt = cnt
        elif cnt > third_cnt:
            third = idx
            third_cnt = cnt
    print(f"first: {top} second: {second} third: {third}")
    return top*second*third

def part2(data):
    crate_sum_by_id = defaultdict(int)
    for item in data:
        crate_sum_by_id[item] += 1
    top = 0
    top_cnt = 10000000000
    second = 0
    second_cnt = 1000000000
    third = 0
    third_cnt = 1000000000
    for idx, cnt in crate_sum_by_id.items():
        if cnt <= top_cnt:
            third = second
            third_cnt = second_cnt
            second = top
            second_cnt = top_cnt
            top = idx
            top_cnt = cnt
        elif cnt <= second_cnt:
            third = second
            third_cnt = second_cnt
            second = idx
            second_cnt = cnt
        elif cnt < third_cnt:
            third = idx
            third_cnt = cnt
    print(f"first: {top} second: {second} third: {third}")
    return top*second*third


def test():
    test_data = """
57
57
55
57
76
78
57
45
43
78
43
76
43
78
57
45
57
76
43
43
76
"""
    assert part1(parse_data(test_data)) == 186276, "Should be 11"
    assert part2(parse_data(test_data)) == 193050, "Should be 193050"
