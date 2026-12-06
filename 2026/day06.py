
def run(data):
    data1 = parse_data(data)
    data2 = parse_data(data)
    return (part1(data1), part2(data2, False))

def parse_data(data):
    return make_graph(data.strip().split("\n"))

def part1(data):
    return find_middle(data)

def part2(data, test_mode):
    grid = {}
    target = 0
    if test_mode:
        grid[1] = (11,20)
        grid[2] = (10,22)
        grid[3] = (12,20)
        target = 7
    else:
        grid[1] = (47,30)
        grid[2] = (29,59)
        grid[3] = (56,35)
        target = 2026
    grid = flood_fill(grid, data)
    return grid[target]

def make_graph(items):
    graph = {}
    for item in items:
        parts = item.split("-")
        rels = [int(x) for x in parts[1].split(",")]
        key = int(parts[0])
        if key in graph:
            for rel in rels:
                graph[key].add(rel)
        else:
            graph[key] = set(rels)
        for rel in rels:
            if rel in graph:
                graph[rel].add(key)
            else:
                graph[rel] = { key }
    return graph

def find_middle(graph):
    corner = find_any_corner(graph)
    diagonal = walk_diagonal(graph, corner, [corner], {corner})
    return diagonal[len(diagonal)//2]

def find_any_corner(graph):
    for k, v in graph.items():
        if len(v) == 2:
            return k
    raise "wtf no corners"

def walk_diagonal(graph, item, diagonal, seen):
    unseen = [x for x in graph[item] if x not in seen]
    if len(unseen) == 0:
        return diagonal
    unseen_next = [x for x in graph[unseen[0]].intersection(graph[unseen[1]]) if x not in seen]
    seen.add(unseen[0])
    seen.add(unseen[1])
    seen.add(unseen_next[0])
    diagonal.append(unseen_next[0])
    return walk_diagonal(graph, unseen_next[0], diagonal, seen)

def flood_fill(grid, graph):
    y1,x1 = grid[1]
    y2,x2 = grid[2]
    y3,x3 = grid[3]
    dx_12 = x2-x1
    dx_13 = x3-x1
    dy_12 = y2-y1
    dy_13 = y3-y1

    seen = {1}
    neighbors = graph[1]
    for n in neighbors:
        if go_right_and_then_up(n, dx_12 - 1, -dy_12, 2, graph, {1,n}):
            grid[n] = (y1, x1+1)
            if opposite(1,n,graph):
                grid[opposite(1,n,graph)] = (y1, x1-1)
        if go_right_and_then_up(n, dy_13 - 1, dx_13, 3, graph, {1,n}):
            grid[n] = (y1+1, x1)
            if opposite(1, n, graph):
                grid[opposite(1,n,graph)] = (y1-1, x1)
        seen.add(n)
    frontier = [n for n in neighbors]
    for item in frontier:
        #print(grid)
        #print(f"dealing with {item}")
        y,x = grid[item]
        neighbors = graph[item]
        for n in neighbors:
            #print(f"dealing with neighbor {n} of {item}")
            if n in seen:
                continue
            else:
                op = opposite(item, n, graph)
                if op and op in grid:
                    ny,nx = grid[op]
                    #print("math1")
                    grid[n] = (y-(ny-y), x-(nx-x))
                else:
                    nn = [kk for kk in [k for k in graph[n] if k != item] if kk in seen]
                    if len(nn) != 1:
                        print(nn)
                        raise "hmm bad assumptions"
                    nn = nn[0]
                    diag_oppos = [kk for kk in graph[item].intersection(graph[nn]) if kk != n]
                    if len(diag_oppos) != 1 and diag_oppos[0] not in grid:
                        raise "another bad assumption"
                    doy,dox = grid[diag_oppos[0]]
                    nny,nnx = grid[nn]
                    #print(f"math2: {item}: ({y},{x}) {diag_oppos[0]}: ({doy},{dox}) {nn}: ({nny},{nnx})")
                    grid[n] = (doy-(doy-y)-(doy-nny),dox-(dox-x)-(dox-nnx))
                seen.add(n)
                frontier.append(n)
    return grid

def opposite(a, b, graph):
    candidates = [i for i in graph[a] if i != b]
    for c in candidates:
        if len(graph[c].intersection(graph[b])) == 1:
            return c
    return None

def go_right_and_then_up(n, dx, dy, tgt, graph, seen):
    if dx == 0 and dy == 0 and n == tgt:
        return True
    elif dx == 0 and dy == 0:
        return False
    elif dx == 0:
        seen_n = [nn for nn in graph[n] if nn in seen]
        op = opposite(n, seen_n[0], graph)
        unseen = [nn for nn in graph[n] if nn not in seen and nn != op]
        for u in unseen:
            seen.add(u)
            if go_straight(u, dy-1, tgt, graph, seen):
                return True
        return False
    seen_n = [nn for nn in graph[n] if nn in seen]
    op = opposite(n, seen_n[0], graph)
    if not op:
        return False
    seen.add(op)
    return go_right_and_then_up(op, dx-1, dy, tgt, graph, seen)
        
def go_straight(n, d, tgt, graph, seen):
    if d == 0 and n == tgt:
        return True
    elif d == 0:
        return False
   
    seen_n = [nn for nn in graph[n] if nn in seen]
    op = opposite(n, seen_n[0], graph)
    if not op:
        return False
    seen.add(op)
    return go_straight(op, d-1, tgt, graph, seen)


def test():
    test_data = """
7-8
6-9,8
1-4,6
5-7,6,2
9-2,4
3-1
8-3
"""
    assert part1(parse_data(test_data)) == 6, "Should be 6"
    assert part2(parse_data(test_data), True) == (12,22), "Should be 31"
