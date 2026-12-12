
def run(data):
    data1 = parse_data(data)
    data2 = parse_data(data)
    return (part1(data1), part2(data2))

def parse_data(data):
    rooms = {}
    for room_data in data.strip().split("\n\n\n"):
        parts = room_data.split("\n\n")
        name = parse_name(parts[0])
        template = [list(line) for line in parts[1].split("\n")]
        actual = [list(line) for line in parts[2].split("\n")]
        rooms[name] = (template, actual)
    return rooms

def parse_name(name_str):
    return name_str[-3:-2]

cache = {}

def recursive_path(rooms, room, depth, entry):
    if (room, depth, entry) in cache: 
        return cache[(room, depth, entry)]
    (t, actual) = rooms[room]
    if depth == 0:
        seen = {entry}
        directions = [(-1,0), (0,1), (1,0), (0,-1)]
        exits = [ (0, len(actual)//2), ( len(actual) //2, len(actual) - 1 ), ( len(actual) - 1, len(actual)//2), (  len(actual) //2, 0)  ]
        paths = []
        frontier = [(entry, 0)]
        for point, steps in frontier:
            y,x = point
            if point in exits and point != entry:
                ey, ex = entry
                dy, dx = directions[exits.index(point)]
                paths.append(((y+dy - ey, x+dx - ex), steps + 1))
            for dy, dx in directions:
                if y+dy >= 0 and x+dx >= 0 and y < len(actual) and x < len(actual) and actual[y][x] == "." and (y+dy, x+dx) not in seen:
                    seen.add((y+dy, x+dx))
                    frontier.append(((y+dy, x+dx), steps+1))
        cache[(room, depth, entry)] = paths
        return paths
    else:
        paths = []
        seen = { entry }
        frontier = [ ( entry, 0 ) ]
        for point, steps in frontier:
            y,x = point
            grid_y,grid_x = y // (len(t) ** depth), x // (len(t) ** depth)
            if room == "T":
                print([depth, y, x, grid_y, grid_x, t[grid_y][grid_x], (y % (len(t) ** depth),x % (len(t) ** depth) )])
            directions = recursive_path(rooms, t[grid_y][grid_x], depth-1, (y % (len(t) ** depth),x % (len(t) ** depth) ) )
            for (dy, dx), d_steps in directions:
                if (y+dy, x+dx) in seen:
                    continue
                seen.add((y+dy, x+dx))
                if y+dy < 0 or x+dx < 0 or y+dy >= len(t) ** (depth + 1) or x+dx >= len(t) ** (depth+1):
                    ey, ex = entry
                    paths.append(((y+dy - ey, x+dx - ex), steps+d_steps))
                    continue
                frontier.append(((y+dy, x+dx), steps+d_steps))
                # get grid coords
                # if we leave grid, add to exits
                # if we stay in grid add to frontier
        cache[(room, depth, entry)] = paths
        return paths

    

def part1(data, maxdepth = 9):
    t,a = data["T"]
    min_path = None
    progress = 0
    paths = recursive_path(data, "T", maxdepth, ((len(t) ** maxdepth // 2)  * len(t) + len(t) // 2 , 0 ))
    if len(paths) > 0:
        print("lucky!")
        print(paths)
    for (y,x), steps in paths:
        if x == len(t) ** (maxdepth+1) and (min_path == None or min_path > steps-1):
            min_path = steps - 1
    if min_path != None:
        return min_path
    for i in range(len(t) ** maxdepth):
        if i*100 // (len(t) ** maxdepth) > progress:
            progress = i*100 // (len(t) ** maxdepth)
            print(progress)
        paths = recursive_path(data, "T", maxdepth, ( i*len(t) + len(t) // 2 , 0 ))
        if len(paths) > 0:
            print([ ( i*len(t) + len(t) // 2 , 0 ), paths])
        for (y,x), steps in paths:
            if x == len(t) ** (maxdepth+1) and (min_path == None or min_path > steps-1):
                min_path = steps - 1
    # print(cache)
    return min_path

def part2(data):
    return 0


def test():
    test_data = """
Room "T":

92tt9
2929t
TTt2T
ttt29
99t9t

##.##
##..#
..#..
#...#
##.##


Room "t":

t9tt9
9t2tt
t9t9t
tt22t
9tt29

##.##
##..#
..#..
#..##
##.##


Room "9":

92229
ttt9t
t2ttt
t9t29
9tt9t

##.##
###.#
..#..
#.###
##.##


Room "2":

92299
222t2
222t2
9t222
29229

##.##
#..##
..#..
##..#
##.##
"""
    assert part1(parse_data(test_data), 1) == 40, "the simple problem"
    assert part1(parse_data(test_data), 2) == 222, "the simple problem"
    assert part1(parse_data(test_data)) == 19472200, "Should be 19472200"
    assert part2(parse_data(test_data)) == 0, "Should be 31"
