import copy
from heapq import heappush, heappop
import sys
sys.setrecursionlimit(40000)


def run(data):
    data1 = parse_data(data)
    data2 = parse_data(data)
    return (part1(data1), part2(data2))

def parse_data(data):
    return [list(line) for line in data.strip().split("\n")]

def part1(data):
    
    fill_out_as_much_as_you_can(data)
    return calc_cost(data)

def part2(data):
    data = fill_until_single_loop(data)
    return calc_cost(data)

def calc_cost(grid):
    BC = {
        "|" : 2,
        "-" : 3,
        "F" : 5,
        "7" : 7,
        "L" : 11,
        "J" : 13
    }
    cost = 0
    for y, line in enumerate(grid):
        for x, c in enumerate(line):
            if c not in '|-F7LJ':
                continue
            bc = BC[c]
            cost += bc * (1 + y + 1000*x)
    return cost

def fill_out_as_much_as_you_can(grid):
    prev_cost = 0
    cost = calc_cost(grid)
    while cost != prev_cost:
        for y, line in enumerate(grid):
            for x, c in enumerate(line):
                if c in '#-|F7LJ':
                    continue
                    # 44,67 (J)
                    # 44,68 (|)
                options = gimme_options(y,x, grid)
                #if len(options) == 0:
                    #print(y,x)
                    #print_grid(grid, (y-2,y+2), (x-2, x+2))
                    #raise "oh hai, I has no options"
                if len(options) == 1:
                    if grid[y][x] != '.':
                        print([(y,x), options[0]])
                        print_grid(grid, (y-3,y+3), (x-3, x+3))
                    grid[y][x] = options[0]
        prev_cost = cost
        cost = calc_cost(grid)

    return grid

def neighbors(y,x,grid):
    top, right, bottom, left = (None, None, None, None)
    c = grid[y][x]
    use_char_as_wall = False
    if c != ".":
        use_char_as_wall = True
    if y == 0 or grid[y-1][x] in "#-LJ" or use_char_as_wall and grid[y-1][x] == c:
        top = False
    elif grid[y-1][x] in "|7F":
        top = True
    if x == len(grid[y]) - 1 or grid[y][x+1] in "#|LF" or use_char_as_wall and grid[y][x+1] == c:
        right = False
    elif grid[y][x+1] in "-7J":
        right = True
    if y == len(grid) - 1 or grid[y+1][x] in "#-7F" or use_char_as_wall and grid[y+1][x] == c:
        bottom = False
    elif grid[y+1][x] in "|LJ":
        bottom = True
    if x == 0 or grid[y][x-1] in "#|7J" or use_char_as_wall and grid[y][x-1] == c:
        left = False
    elif grid[y][x-1] in "-LF":
        left = True
    return (top, right, bottom, left)

def fill_until_single_loop(grid):
    
    circuit_tgt_len = len(grid) * len(grid[0]) - count_blocks(grid)
    grid = fill_out_as_much_as_you_can(grid)
    
    prev_cost = 0
    cost = calc_cost(grid)
    while prev_cost != cost:
        print("trace adding...")
        add_traces(grid)
        #unpatch_traces(grid)
        grid = fill_out_as_much_as_you_can(grid)
        unpatch_traces(grid)
        prev_cost = cost
        cost = calc_cost(grid)

    #print_grid_with_traces(grid)
    #raise "whatevs"
    print_grid(grid)
    #unpatch_traces(grid)

    
    return walk_grid_until_full(grid, circuit_tgt_len)

def unpatch(patched_data):
    return [unpatch_line(line) for line in patched_data.strip().split("\n")]

def unpatch_line(line):
    line = list(line)
    for i, c in enumerate(line):
        if c not in "#-|F7LJ.":
            line[i] = "."
    return line

def unpatch_traces(grid):
    for y, line in enumerate(grid):
        for x, c in enumerate(line):
            if c not in "#-|F7LJ.":
                grid[y][x] = "."



def go_next(frontier, path, y, x, c, grid, tgt_len, seen):
    if len(path) == tgt_len:
        return True
    if  c == "|":
        if (y+1,x) not in path:
            if grid[y+1][x] == ".":
                options = gimme_options(y+1, x, grid)
                if len(options) == 0:
                    return False
                if len(options) == 1:
                    grid[y+1][x] = options[0]
                    return go_next(frontier, path.union({ (y+1,x) }), y+1,x, grid[y+1][x], grid, tgt_len, seen)
                else:
                    seen_key = to_seen((y+1,x), (y,x), path)
                    if seen_key not in seen:
                        seen.add(seen_key)
                        heappush(frontier, (-(len(path)+1) ,((y+1,x), path.union({ (y+1,x) }), grid)))
            else:
                return go_next(frontier, path.union({ (y+1,x) }), y+1,x, grid[y+1][x], grid, tgt_len, seen)
        elif (y-1,x) not in path:
            if grid[y-1][x] == ".":
                options = gimme_options(y-1, x, grid)
                if len(options) == 0:
                    return False
                if len(options) == 1:
                    grid[y-1][x] = options[0]
                    return go_next(frontier, path.union({ (y-1,x) }), y-1,x, grid[y-1][x], grid, tgt_len, seen)
                else:
                    seen_key = to_seen((y-1,x), (y,x), path)
                    if seen_key not in seen:
                        seen.add(seen_key)
                        heappush(frontier, (-(len(path)+1), ((y-1,x), path.union({ (y-1,x) }), grid)))
            else:
                return go_next(frontier, path.union({ (y-1,x) }), y-1, x, grid[y-1][x], grid, tgt_len, seen)
    elif c == "-":
        if (y,x+1) not in path:
            if grid[y][x+1] == ".":
                options = gimme_options(y, x+1, grid)
                if len(options) == 0:
                    return False
                if len(options) == 1:
                    grid[y][x+1] = options[0]
                    return go_next(frontier, path.union({ (y,x+1) }), y,x+1, grid[y][x+1], grid, tgt_len, seen)
                else:
                    seen_key = to_seen((y,x+1), (y,x), path)
                    if seen_key not in seen:
                        seen.add(seen_key)
                        heappush(frontier, (-(len(path)+1), ((y,x+1), path.union({ (y,x+1) }), grid)))
            else:
                return go_next(frontier, path.union({ (y,x+1) }), y, x+1, grid[y][x+1], grid, tgt_len, seen)
        elif (y, x-1) not in path:
            if grid[y][x-1] == ".":
                options = gimme_options(y, x-1, grid)
                if len(options) == 0:
                    return False
                if len(options) == 1:
                    grid[y][x-1] = options[0]
                    return go_next(frontier, path.union({ (y,x-1) }), y,x-1, grid[y][x-1], grid, tgt_len, seen)
                else:
                    seen_key = to_seen((y,x-1), (y,x), path)
                    if seen_key not in seen:
                        seen.add(seen_key)
                        heappush(frontier, (-(len(path)+1), ((y,x-1), path.union({ (y,x-1) }), grid)))
            else:
                 return go_next(frontier, path.union({ (y,x-1) }), y, x-1, grid[y][x-1], grid, tgt_len, seen)
    elif c == "F":
        if (y,x+1) not in path:
            if grid[y][x+1] == ".":
                options = gimme_options(y, x+1, grid)
                if len(options) == 0:
                    return False
                if len(options) == 1:
                    grid[y][x+1] = options[0]
                    return go_next(frontier, path.union({ (y,x+1) }), y,x+1, grid[y][x+1], grid, tgt_len, seen)
                else:
                    seen_key = to_seen((y,x+1), (y,x), path)
                    if seen_key not in seen:
                        seen.add(seen_key)
                        heappush(frontier, (-(len(path)+1), ((y,x+1), path.union({ (y,x+1) }), grid)))
            else:
                return go_next(frontier, path.union({ (y,x+1) }), y, x+1, grid[y][x+1], grid, tgt_len, seen)
        elif (y+1,x) not in path:
            if grid[y+1][x] == ".":
                options = gimme_options(y+1, x, grid)
                if len(options) == 0:
                    return False
                if len(options) == 1:
                    grid[y+1][x] = options[0]
                    return go_next(frontier, path.union({ (y+1,x) }), y+1,x, grid[y+1][x], grid, tgt_len, seen)
                else:
                    seen_key = to_seen((y+1,x), (y,x), path)
                    if seen_key not in seen:
                        seen.add(seen_key)
                        heappush(frontier, (-(len(path)+1) ,((y+1,x), path.union({ (y+1,x) }), grid)))
            else:
                return go_next(frontier, path.union({ (y+1,x) }), y+1,x, grid[y+1][x], grid, tgt_len, seen)
    elif c == "L":
        if (y,x+1) not in path:
            if grid[y][x+1] == ".":
                options = gimme_options(y, x+1, grid)
                if len(options) == 0:
                    return False
                if len(options) == 1:
                    grid[y][x+1] = options[0]
                    return go_next(frontier, path.union({ (y,x+1) }), y,x+1, grid[y][x+1], grid, tgt_len, seen)
                else:
                    seen_key = to_seen((y,x+1), (y,x), path)
                    if seen_key not in seen:
                        seen.add(seen_key)
                        heappush(frontier, (-(len(path)+1), ((y,x+1), path.union({ (y,x+1) }), grid)))
            else:
                return go_next(frontier, path.union({ (y,x+1) }), y, x+1, grid[y][x+1], grid, tgt_len, seen)
        elif (y-1, x) not in path:
            if grid[y-1][x] == ".":
                options = gimme_options(y-1, x, grid)
                if len(options) == 0:
                    return False
                if len(options) == 1:
                    grid[y-1][x] = options[0]
                    return go_next(frontier, path.union({ (y-1,x) }), y-1,x, grid[y-1][x], grid, tgt_len, seen)
                else:
                    seen_key = to_seen((y-1,x), (y,x), path)
                    if seen_key not in seen:
                        seen.add(seen_key)
                        heappush(frontier, (-(len(path)+1), ((y-1,x), path.union({ (y-1,x) }), grid)))
            else:
                return go_next(frontier, path.union({ (y-1,x) }), y-1, x, grid[y-1][x], grid, tgt_len, seen)
    elif c == "7":
        if (y,x-1) not in path:
            if grid[y][x-1] == ".":
                options = gimme_options(y, x-1, grid)
                if len(options) == 0:
                    return False
                if len(options) == 1:
                    grid[y][x-1] = options[0]
                    return go_next(frontier, path.union({ (y,x-1) }), y,x-1, grid[y][x-1], grid, tgt_len, seen)
                else:
                    seen_key = to_seen((y,x-1), (y,x), path)
                    if seen_key not in seen:
                        seen.add(seen_key)
                        heappush(frontier, (-(len(path)+1), ((y,x-1), path.union({ (y,x-1) }), grid)))
            else:
                 return go_next(frontier, path.union({ (y,x-1) }), y, x-1, grid[y][x-1], grid, tgt_len, seen)
        elif (y+1, x) not in path:
            if grid[y+1][x] == ".":
                options = gimme_options(y+1, x, grid)
                if len(options) == 0:
                    return False
                if len(options) == 1:
                    grid[y+1][x] = options[0]
                    return go_next(frontier, path.union({ (y+1,x) }), y+1,x, grid[y+1][x], grid, tgt_len, seen)
                else:
                    seen_key = to_seen((y+1,x), (y,x), path)
                    if seen_key not in seen:
                        seen.add(seen_key)
                        heappush(frontier, (-(len(path)+1) ,((y+1,x), path.union({ (y+1,x) }), grid)))
            else:
                return go_next(frontier, path.union({ (y+1,x) }), y+1,x, grid[y+1][x], grid, tgt_len, seen)
    elif c == "J":
        if (y,x-1) not in path:
            if grid[y][x-1] == ".":
                options = gimme_options(y, x-1, grid)
                if len(options) == 0:
                    return False
                if len(options) == 1:
                    grid[y][x-1] = options[0]
                    return go_next(frontier, path.union({ (y,x-1) }), y,x-1, grid[y][x-1], grid, tgt_len, seen)
                else:
                    seen_key = to_seen((y,x-1), (y,x), path)
                    if seen_key not in seen:
                        seen.add(seen_key)
                        heappush(frontier, (-(len(path)+1), ((y,x-1), path.union({ (y,x-1) }), grid)))
            else:
                 return go_next(frontier, path.union({ (y,x-1) }), y, x-1, grid[y][x-1], grid, tgt_len, seen)

        elif (y-1, x) not in path:
            if grid[y-1][x] == ".":
                options = gimme_options(y-1, x, grid)
                if len(options) == 0:
                    return False
                if len(options) == 1:
                    grid[y-1][x] = options[0]
                    return go_next(frontier, path.union({ (y-1,x) }), y-1,x, grid[y-1][x], grid, tgt_len, seen)
                else:
                    seen_key = to_seen((y-1,x), (y,x), path)
                    if seen_key not in seen:
                        seen.add(seen_key)
                        heappush(frontier, (-(len(path)+1), ((y-1,x), path.union({ (y-1,x) }), grid)))
            else:
                return go_next(frontier, path.union({ (y-1,x) }), y-1, x, grid[y-1][x], grid, tgt_len, seen)
    return False

def to_seen(point, prev, path):
    return (point, prev, tuple([x for x in sorted(path)]))

def to_other_seen(point, path):
    return (point, tuple([x for x in sorted(path)]))

def walk_grid_until_full(grid, tgt_len):
    pos = (0,1)
    path = {(0,0), (0,1)}
    frontier = [(0, (pos, path, grid))]
    l = len(path)
    seen = set()
    other_seen = set()
    while frontier:
        p, (pos,path,grid) = heappop(frontier)
        sk = to_other_seen(pos, path)
        if sk in other_seen:
            continue
        other_seen.add(sk)
        #pos, path, grid = frontier.popleft()
        if l < len(path):
            print(f"{pos}, {len(path)}/{tgt_len}, qsize: {len(frontier)}")
            #print_grid(grid)
            l = len(path)
        if len(path) == tgt_len:
            return grid
        y,x = pos
        c = grid[y][x]
        if c == ".":
            options = gimme_options(y,x,grid)
            if len(options) == 0:
                continue
            if len(options) == 1:
                grid[y][x] = options[0]
                if go_next(frontier, path, y, x, c, grid, tgt_len, seen) == True:
                    return grid
                continue

            for option in options:
                clone = copy.deepcopy(grid)
                clone[y][x] = option
                if go_next(frontier, path, y, x, option, clone, tgt_len, seen) == True:
                    return clone
            
        else:
            if go_next(frontier, path, y, x, c, grid, tgt_len, seen):
                return grid
    print_grid(grid)
    raise "wait what!!!"

def gimme_options(y,x,grid):
    n = neighbors(y,x,grid)
    if sum([1 for t in n if t == True]) > 2 or sum([1 for t in n if t == False]) > 2:
        return []
    (top, right, bottom, left) = n
    if (top == True and right == True) or (left == False and bottom == False):
        return ["L"]
    elif (top == True and left == True) or (right == False and bottom == False):
        return ["J"]
    elif (top == True and bottom == True) or (left == False and right == False):
        return ["|"]
    elif (left == True and right == True) or (top == False and bottom == False):
        return ["-"]
    elif (bottom == True and right == True) or (top == False and left == False):
        return ["F"]
    elif (bottom == True and left == True) or (top == False and right == False):
        return ["7"]
    options = []
    if top == True:
        if bottom != False:
            options.append("|")
        if left != False:
            options.append("J")
        if right != False:
            options.append("L")
    elif bottom == True:
        if top != False:
            options.append("|")
        if left != False:
            options.append("7")
        if right != False:
            options.append("F")
    elif left == True:
        if right != False:
            options.append("-")
        if top != False:
            options.append("J")
        if bottom != False:
            options.append("7")
    elif right == True:
        if left != False:
            options.append("-")
        if top != False:
            options.append("L")
        if bottom != False:
            options.append("F")
    return options

def print_grid_with_traces(grid):
    add_traces(grid)
    print_grid(grid)

def add_traces(grid):
    areas = []
    for y, line in enumerate(grid):
        for x, c in enumerate(line):
            if c not in "#|-FLJ7":
                found = False
                for area in areas:
                    if (y,x) in area:
                        found = True
                        break
                if found:
                    continue
                
                area = flood_area_and_add_traces(grid, (y,x))
                areas.append(area)

def flood_area_and_add_traces(grid, point):
    area = { point }
    delta = [(-1, 0), (0, +1), (1, 0), (0, -1)]
    q = [point]
    for y,x in q:
        for dy, dx in delta:
            if in_grid(y+dy, x+dx, grid) and grid[y+dy][x+dx] == "." and (y+dy, x+dx) not in area:
                area.add((y+dy, x+dx))
                q.append((y+dy, x+dx))
    # print(area)
    chars = list("abcdefghijklmnopqrstuvwz123456890")
    i = 0
    delta_varieties = ["F|7", "-7J", "|JL", "-LF"]
    for y,x in area:
        if grid[y][x] != ".":
            continue
        for k, (dy, dx) in enumerate(delta):
            if in_grid(y+dy, x+dx, grid) and grid[y+dy][x+dx] in delta_varieties[k]:
                other_end = trace_line(grid, y+dy, x+dx, y, x)
                if other_end in area:
                    # print(f"traced {y,x} to {other_end} whithin this area, will both it as {chars[i]}")
                    oy,ox = other_end
                    grid[y][x] = chars[i]
                    grid[oy][ox] = chars[i]
                    i += 1

    return area

def in_grid(y,x, grid):
    if y < 0 or x < 0:
        return False
    if y == len(grid) or x == len(grid[0]):
        return False
    return True

def trace_line(grid, y, x, py, px):
    seen = [(y,x)]
    while grid[y][x] != ".":
        ny, nx = (0,0)
        c = grid[y][x]
        if c == "-":
            ny, nx = y,x-(px-x)
        elif c == "|":
            ny, nx = y-(py-y),x
        elif c == "F":
            if py == y:
                ny, nx = y+1, x
            else:
                ny, nx = y, x+1
        elif c == "L":
            if py == y:
                ny, nx = y-1, x
            else:
                ny, nx = y, x+1
        elif c == "7":
            if py == y:
                ny, nx = y+1, x
            else:
                ny, nx = y, x-1
        elif c == "J":
            if py == y:
                ny, nx = y-1, x
            else:
                ny, nx = y, x-1
        else:
            return y,x
            print_grid(grid)
            print(c)
            raise("huh")
        py, px = y,x
        y, x = ny, nx
        if (y,x) in seen:
            print_grid(grid)
            print([(y,x), (py, px), seen])
            raise "wtf!!!"
        seen.append((y,x))
    return y,x



def print_grid(grid, y_cons = False, x_cons = False):
    print("")
    for y, line in enumerate(grid):
        if not y_cons:
            print("".join(line))
        else:
            miny, maxy = y_cons
            minx, maxx = x_cons
            if y < miny or y > maxy:
                continue
            print("".join([c for x, c in enumerate(line) if x > minx and x < maxx ]))
    print("")

def count_blocks(grid):
    total = 0
    for row in grid:
        for c in row:
            if c == "#":
                total += 1
    return total

def test():
    test_data = """
F-7
|#|
L-J
"""
    test_data_2 = """
..........
.|.F..|...
..|....-..
...L.F-..J
L...#...-.
.....-...|
..7#L..|..
|.........
..||..-.-.
..........
"""
    test_data_3 = """
...#..
......
F...F.
L..7..
......
...#..
    """
    test_data_4 = """
J||||
FJ..L
JFba7
7LbaJ
L----
#F7F7
-JLJL
"""
    assert part1(parse_data(test_data)) == 50104, "Should be 50104"
    assert part1(parse_data(test_data_2)) == 1853455, "Should be 1853455"
    assert part2(parse_data(test_data_3)) == 662985, "Should be 662985"
    assert part2(parse_data(test_data_2)) == 2663193, "Should be 2663193"
    parsed4 = parse_data(test_data_4)
    print(gimme_options(2,2,parsed4))
    assert len(gimme_options(2,2, parsed4)) == 2, "I should have two options"

