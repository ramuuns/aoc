from heapq import heappush, heappop

def run(data):
    data1 = parse_data(data)
    data2 = parse_data(data)
    return (part1(data1), part2(data2))

def parse_data(data):
    return data.strip().split("\n\n")

def part1(data):
    ret = 1
    for region in data:
        starts_and_targets, grid = get_starts_targets_and_grid(region)
        ret *= sum([ min_instr(grid, start, target) for start, target in starts_and_targets ])
    return ret

def part2(data):
    ret = 1
    oracle = False
    #if len(data) == 5:
        # cheating a bit - these are known upper bound values for each of the things in my input
        # so if we go above these we know that it won't give the right answer
    #    oracle = [31, 34, 32, 79, 542]
    for i,region in enumerate(data):
        starts_and_targets, grid = get_starts_targets_and_grid(region)
        o = False
        if oracle:
            o = oracle[i]
        steps = min_instr_broadcast_mode(starts_and_targets, grid, o)
        print(steps)
        ret *= steps
    return ret


def get_starts_targets_and_grid(region):
    starts = []
    targets = []
    grid = [list(line) for line in region.split("\n")]
    for y,line in enumerate(grid):
        for x, c in enumerate(line):
            if c == "@":
                grid[y][x] = "."
                starts.append((y,x))
            if c == "S":
                grid[y][x] = "."
                targets.append((y,x))
    return zip(starts, targets), grid

def min_instr(grid, start, end):
    pq = [(0, start, 0, {start,})]
    seen = {}
    seen[start] = 0
    dirs = [(0,1), (1,0), (0,-1), (-1,0)]
    while len(pq):
        _, p, steps, path = heappop(pq)
        if p == end:
            return steps
        y,x = p
        for d in dirs:
            dy, dx = d
            if grid[y+dy][x+dx] == '.' and ( (y+dy, x+dx) not in seen or seen[(y+dy, x+dx)] > steps + 1):
                seen[(y+dy, x+dx)] = steps + 1
                heappush(pq, ( steps +1 - md((y+dy, x+dx), end), (y+dy, x+dx), steps+1, path | {(y+dy, x+dx),}))
    return -1

def mass_move(positions, dy,dx, grid):
    return [(y+dy, x+dx) if grid[y+dy][x+dx] == "." else (y,x) for y,x in positions]

def seen_key(positions):
    return tuple(positions)

def are_all_at(positions, tgt):
    return tuple(positions) == tuple(tgt)

def min_instr_broadcast_mode(starts_and_targets, grid, oracle = False):
    st = [(s,t) for s,t in starts_and_targets]
    start = [start for start, tgt in st]
    tgt = [tgt for s, tgt in st]
    dm = distance_map(grid, tgt)
    pq = [(0, start, 0 )]
    seen = {}
    seen[seen_key(start)] = 0
    dirs = [(0,1), (1,0), (0,-1), (-1,0)]
    i = 0
    while len(pq):
        _, p, steps = heappop(pq)
        if i == 13_000_000:
            print([steps, p])
            break
        #print([steps, p])
        i += 1
        if are_all_at(p, tgt):
            return steps
        if oracle and steps >= oracle:
            continue
        if seen[seen_key(p)] < steps:
            steps = seen[seen_key(p)]
        for d in dirs:
            dy, dx = d
            newp = mass_move(p, dy, dx, grid)
            sk = seen_key(newp)
            if sk not in seen or seen[sk] > steps + 1:
                seen[sk] = steps + 1
                heappush(pq, ( steps+1 +  mass_dm(newp, dm), newp, steps+1))
    return -1

def mass_md(pos, tgts):
    return sum([md(p, tgt) for p,tgt in zip(pos,tgts)]) / len(tgts)

def mass_dm(pos, dm):
    return max([dm[p] for p in pos]) #// len(pos)

def distance_map(grid, sources):
    dm = {}
    dirs = [(0,1), (1,0), (0,-1), (-1,0)]
    for source in sources:
        dm[source] = 0
        seen = {source}
        q = [(source, 0)]
        for (y,x), steps in q:
            for d in dirs:
                dy, dx = d
                if grid[y+dy][x+dx] == '.' and (y+dy, x+dx) not in seen:
                    seen.add((y+dy, x+dx))
                    dm[(y+dy, x+dx)] = steps+1
                    q.append(((y+dy, x+dx), steps+1))
    return dm


def md(s,t):
    sy,sx = s
    ty,tx = t
    return abs(sy-ty) + abs(sx-tx)


def test():
    test_data = """
###################
#@#...#@....#@....#
#.#.#.#.###.#.#####
#...#.#.#.#.#.#...#
#.#####.#.#.#.#.#.#
#....S#...#S#...#S#
###################

#########################
#@..#.#@....#@..#.#@....#
#.###.#.#####.#.#.#####.#
#.....#.#...#.#.#.#.#...#
#####.#.#.###.###.#.#.###
#....S#....S#....S#....S#
#########################

#########################
#@..#...#@....#.#@......#
#.#.#.#.#.#####.#.#.#####
#.#...#.#.#.....#.#.....#
#.#######.#.###.#.#####.#
#...#...#.#...#.#.#...#.#
#.#.#.###.###.#.#.###.#.#
#.#....S#.....#S#...#..S#
#########################
"""
    assert part1(parse_data(test_data)) == 48384, "Should be 11"
    assert part2(parse_data(test_data)) == 21*16*34, "Should be 31"
