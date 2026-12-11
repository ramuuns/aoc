
def run(data):
    data1 = parse_data(data)
    data2 = parse_data(data)
    return (part1(data1), part2(data2))

def parse_data(data):
    return [make_instruction(line) for line in data.strip().split("\n")]

def part1(data):
    acc = 2026
    acc = eval_data(data, acc)
    return acc

def part2(data):
    acc = 2026
    #rev_trace_no_ranges(reversed(data), {2026})
    options = rev_trace(reversed(data), [(2026, 1)], {2026})
    return sum([size for _, size in options])

def make_instruction(line):
    line = line[6:]
    conditional = False
    cond_kind = ">"
    cond = 0
    if ">" in line:
        conditional = True
        cond = int(line.split("> ")[1])
    elif "<" in line:
        conditional = True
        cond = int(line.split("< ")[1])
        cond_kind = "<"
    line = line.split(" if")[0]
    kind = "ADD"
    num = 0
    if line.startswith("acc"):
        # +
        num = int(line.split("+ ")[1])
    else:
        # -
        kind = "SUB"
        num = int(line.split(" -")[0])
    return (kind, num, conditional, cond_kind, cond)

def eval_data(data, acc):
    for  (kind, num, conditional, cond_kind, cond) in data:
        if conditional:
            if cond_kind == "<" and acc >= cond:
                continue
            if cond_kind == ">" and acc <= cond:
                continue
        if kind == "ADD":
            acc = acc + num
        else:
            acc = num - acc
    return acc

def rev_trace_no_ranges(data,values):
    for i, (kind, num, conditional, cond_kind, cond) in enumerate(data):
        newvalues = set()
        for value in values:
            a = 0
            if conditional:
                if eval_data([(kind, num, conditional, cond_kind, cond)], value) == value:
                    newvalues.add(value)
                if kind == "ADD":
                    a = value - num
                else:
                    a = num - value
                if eval_data([(kind, num, conditional, cond_kind, cond)], a) == value:
                    newvalues.add(a)
            else:
                if kind == "ADD":
                    a = value - num
                else:
                    a = num - value
                newvalues.add(a)
        values = newvalues
        print([i, len(values), sorted(values)])
    return value

def one_step_no_ranges(values, kind, num, conditional, cond_kind, cond):
    newvalues = set()
    for value in values:
        a = 0
        if conditional:
            if eval_data([(kind, num, conditional, cond_kind, cond)], value) == value:
                newvalues.add(value)
            if kind == "ADD":
                a = value - num
            else:
                a = num - value
            if eval_data([(kind, num, conditional, cond_kind, cond)], a) == value:
                newvalues.add(a)
        else:
            if kind == "ADD":
                a = value - num
            else:
                a = num - value
            newvalues.add(a)
    return newvalues

def make_range(start, end):
    delta = abs(end - start)
    return (start, delta)


def make_ranges(values):
    ranges = []
    p = None
    s = False
    for i in sorted(values):
        if p == None:
            p = i
            s = i
            continue
        #print([i, p+1])
        if i != p+1:
            ranges.append(make_range(s, p+1))
         #   print(ranges)
            s = i
            p = s
            continue
        p = i
    ranges.append(make_range(s, p+1))
    return ranges


def one_step_ranges(values, kind, num, conditional, cond_kind, cond):
    newvalues = []
    for start, size in values:
        a = 0
        b = 0
        if conditional:

            if eval_data([(kind, num, conditional, cond_kind, cond)], start) == start:
                if eval_data([(kind, num, conditional, cond_kind, cond)], start+size-1) == start+size-1:
                    newvalues.append((start, size))
        #            print("a")
                else:
         #           print("b")
                    newvalues.append(make_range(start, cond+1))
            elif eval_data([(kind, num, conditional, cond_kind, cond)], start+size-1) == start+size-1:
         #       print("c")
                newvalues.append(make_range(cond, start+size))

            if kind == "ADD":
                a = start - num
                b = start+size-1 - num
            else:
                a = num - start
                b = num - (start+size-1)

            if a <= b:
                if eval_data([(kind, num, conditional, cond_kind, cond)], a) == start:
                    if eval_data([(kind, num, conditional, cond_kind, cond)], b) == start+size-1:
        #                print("d")
                        newvalues.append((a, size))
                    else:
        #                print("e")
                        newvalues.append(make_range(a, cond))
                elif eval_data([(kind, num, conditional, cond_kind, cond)], b) == start+size-1:
        #            print("f")
                    newvalues.append(make_range(cond+1, a+size))
            else:
                if eval_data([(kind, num, conditional, cond_kind, cond)], b) == start+size-1:
                    if eval_data([(kind, num, conditional, cond_kind, cond)], a) == start:
        #                print("g")
                        newvalues.append((b, size))
                    else:
        #                print("h")
                        newvalues.append(make_range(b, cond))
                elif eval_data([(kind, num, conditional, cond_kind, cond)], a) == start:
        #            print("i")
                    newvalues.append(make_range(cond+1, b+size))
       #     print(newvalues)
        else:
            if kind == "ADD":
                a = start - num
            else:
                a = num - (start+size-1)
            newvalues.append((a, size))
    return combine_ranges(newvalues)

def rev_trace(data, values, values2):
    #d = []
    for i, (kind, num, conditional, cond_kind, cond) in enumerate(data):
        values = one_step_ranges(values, kind, num, conditional, cond_kind, cond)
        #values2 = one_step_no_ranges(values2, kind, num, conditional, cond_kind, cond)
        range_total = sum([size for _, size in values])
        v_total = len(values2)
        print([i, range_total, (kind, num, conditional, cond_kind, cond)])
        """
        if range_total != v_total:
            print(values)
            print(make_ranges(values2))
            raise "aha!!!!"
        """
    return values

def combine_ranges(ranges):
    combined = []
    for start, size in sorted(ranges):
        if len(combined) > 0:
            pstart,psize = combined[-1]
            if start <= pstart+psize:
                end = start+size - 1
                pend = pstart +psize - 1
                combined[-1] = (pstart, max(end,pend) - pstart + 1)
            else:
                combined.append((start, size))
        else:
            combined.append((start,size))
    return combined

def test():
    test_data = """
acc = acc + 48 if acc < 460
acc = 1538 - acc
acc = 2109 - acc if acc > 1055
acc = acc + 513
acc = acc + -8 if acc > 1554
acc = 3937 - acc
acc = 4773 - acc if acc > 2385
acc = acc + 1 if acc > 2380
acc = 4765 - acc if acc < 2382
acc = acc + -1 if acc < 2384
acc = 4769 - acc if acc < 2385
acc = acc + -359
"""

    assert part1(parse_data(test_data)) == 3545, "Should be 11"
    assert part2(parse_data(test_data)) == 40, "Should be 31"
