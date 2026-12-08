import sys
import inspect
from collections import defaultdict
#sys.setrecursionlimit(800_000_000)

def run(data):
    data1 = parse_data(data)
    data2 = parse_data(data)
    return (part1(data1), part2(data2))

def parse_data(data):
    return to_instruction_map(data.strip().split("\n"))

def part1(data):
    data, whatevs, po = data
    cache = {}
    print( data["SHOVEL"][0](data, cache, set()) )
    # print(cache)
    return  tuple([int(i) for i in cache["SHOVEL"]])

def part2(data):
    cache = {}
    data, deps, em = data
    p_size = -1
    for fn in data["X"]:
        v = fn(data,cache,set())
        if v != None:
            return tuple([int(i) for i in v])
    # return data["X"][0](data, cache, set())
    while "X" not in cache:
        print(f"got {len(cache)} of {len(data)}")
        if p_size == len(cache):
            print(cache)
            """
            for key, deps_of_key in deps.items():
                if key not in cache:
                    print(f"key {key}: deps: ")
                    for dd in deps_of_key:
                        print("{")
                        for d in dd:
                            if d in cache:
                                print(f"  {d} - cached")
                            else:
                                print(f"  {d}")
                        print("}")
"""
            #raise "meh, done I guess, very sad"
            break
        p_size = len(cache)
        for key, deps_of_key in deps.items():
            if key in cache:
                continue
            print(f"trying to figure out {key}")
            for d in deps_of_key:
                if None in d:
                    #print("nodeps")
                    # print(f"{data[key]}")
                    for func in data[key]:
                        if func.__name__ != "is_at":
                            continue
                     #   print(f"{func.__name__}")
                        n = func(data, cache, set())
                        if n != None:
                            for e in em[key]:
                                cache[e] = n
                            break
                    if key not in cache:
                        raise f"hmm, did get into cache {key}"
                elif all_resolved(d, cache):
                   # print(f"{d}")
                    #print(f"{data[key]}")
                    for func in data[key]:
                        if len(d) == 1 and (func.__name__ == "between" or func.__name__ == "unbetween"):
                            continue
                        if func.__name__ == "frm":
                            closurevars = inspect.getclosurevars(func)
                            if closurevars.nonlocals['other'] not in cache:
                                continue
                        if func.__name__ == "between" or func.__name__ == "unbetween":
                            closurevars = inspect.getclosurevars(func)
                            if closurevars.nonlocals['a'] not in cache or closurevars.nonlocals['b'] not in cache:
                                continue
                        print(f"trying {func.__name__} {inspect.getclosurevars(func)}")
                        n = func(data, cache, set())
                        if n != None:
                            for e in em[key]:
                                cache[e] = n
                            break
                    if key not in cache:
                        raise f"hmm, did get into cache2 {key}"
    for fn in data["X"]:
        v = fn(data, cache, set())
        if v != None:
            return v
    return None

def all_resolved(deps, cache):
    for d in deps:
        if d not in cache:
            return False
    return True

def make_unbetween(k,a,b):
    def unbetween(im, cache, seen):
        if k in cache:
            return cache[k]
        if k in seen:
            return None
        #print(f"getting {k} from ub {a} and {b}")
        if a not in im:
            return None
        if b not in im:
            return None
        a_val = None
        for afn in im[a]:
            a_val = afn(im, cache, seen.union({k}))
            if a_val != None:
                break
        if a_val == None:
            return None
        ay,ax = a_val
        b_val = None
        for bfn in im[b]:
            b_val = bfn(im, cache, seen.union({k}))
            if b_val != None:
                break
        if b_val == None:
            return None
        by,bx = b_val
        if k == "SWDJVG":
            print("got via unbetween")
        cache[k] = (2*ay-by),(2*ax-bx)
        return cache[k]
    return unbetween

def make_between(k,a,b):
    def between(im, cache,seen):
        if k in cache:
            return cache[k]
        if k in seen:
            return None
        #print(f"getting {k} from {a} and {b}")
        a_val = None
        if a not in im:
            return None
        if b not in im:
            return None
        for afn in im[a]:
            a_val = afn(im, cache, seen.union({k}))
            if a_val != None:
                break
        if a_val == None:
            return None
        ay,ax = a_val
        b_val = None
        for bfn in im[b]:
            b_val = bfn(im, cache, seen.union({k}))
            if b_val != None:
                break
        if b_val == None:
            return None
        by,bx = b_val
        if k == "SWDJVG":
            print("got via make_between")
        cache[k] = (ay+by)/2,(ax+bx)/2
        return cache[k]
    return between

def make_from(k, other, dy, dx):
    def frm(im, cache, seen):
        if k in cache:
            return cache[k]
        if k in seen:
            return None
        #print(f"getting {k} from {other}")
        val = None
        if other not in im:
            return None
        for fn in im[other]:
            val = fn(im, cache, seen.union({k}))
            if val != None:
                break
        if val == None:
            return None
        y,x = val
        if k == "SWDJVG":
            print([k, other, dy, dx])
            print("got via make_from")
        cache[k] = y+dy,x+dx
        return cache[k]
    return frm

def make_is_at(k,y,x):
    def is_at(im, cache, seen):
        cache[k] = y,x
        return y,x
    return is_at

def make_equals(a,b):
    if a == "SWDJVG" and b == "GCDP":
        raise "it's not tho"
    return make_from(a,b, 0, 0)

def to_instruction_map(instructions):
    rev_map = {} 
    instr_map = defaultdict(lambda: list())
    deps_map = defaultdict(lambda: set())
    equalities_map = defaultdict(lambda: set())
    line_map = {}

    def add_equiv(ok, key, rev_seen, kind):
        if kind == "offset":
            f_string = f"{kind}{ok}"
        else:
            f_string = f"{kind}{ok[0]}/{ok[1]}"
        if f_string in rev_map:
            for rmk in rev_map[f_string]:
                if rmk in equalities_map[key]:
                    continue
                if rmk == key:
                    print( f"whoa what? {f_string} {key} {rev_map[f_string]}" )
                    #raise "whoa what"
                    continue
                instr_map[key].append( make_equals(key, rmk))
                instr_map[rmk].append( make_equals(rmk, key))
                equalities_map[key].add(rmk)
                equalities_map[rmk].add(key)
                rev_seen.add(rmk)
                deps_map[key].add(tuple([rmk]))
                deps_map[rmk].add(tuple([key]))
            rev_map[f_string].add(key)
        else:
            rev_map[f_string] = {key}

    for line in instructions:
        if "is at" in line:
            parts = line.split(" is at ")
            key = parts[0]
            coords = [int(x) for x in parts[1].split(",")]
            instr_map[key].append(make_is_at(key, coords[0], coords[1]))
            deps_map[key].add( tuple([None]) )
        elif "is between" in line:
            parts = line.split(" is between ")
            key = parts[0]
            other_keys = sorted(parts[1].split(" and "))
            instr_map[key].append( make_between(key, other_keys[0], other_keys[1]) )

            deps_map[key].add(tuple(sorted(other_keys)))

            rev_seen = set()
            add_equiv(other_keys, key, rev_seen, "b")
           
            if other_keys[0] in equalities_map:
                for ek in equalities_map[other_keys[0]]:
                    ok = sorted([ek, other_key[1]])
                    add_equiv(ok, key, rev_seen, "b")
                    
                    if other_keys[1] in equalities_map:
                        for ek2 in equalities_map[other_keys[1]]:
                            ok = sorted([ek, ek2])
                            add_equiv(ok, key, rev_seen.union({other_keys[1]}), "b")


            if other_keys[1] in equalities_map:
                for ek2 in equalities_map[other_keys[1]]:
                    ok = sorted([other_keys[0], ek2])
                    add_equiv(ok, key, rev_seen.union({other_keys[1]}), "b")

            instr_map[other_keys[0]].append( make_unbetween(other_keys[0], key, other_keys[1]) )

            deps_map[other_keys[0]].add( tuple( sorted([key, other_keys[1]]) ))

            add_equiv([key, other_keys[1]], other_keys[0], rev_seen, "ub")
            
            if key in equalities_map:
                for ek in equalities_map[key]:
                    ok = [ek, other_key[1]]
                    add_equiv(ok, other_keys[0], rev_seen, "ub")

                    if other_keys[1] in equalities_map:
                        for ek2 in equalities_map[other_keys[1]]:
                            ok = [ek, ek2]
                            add_equiv(ok, other_keys[0], rev_seen.union({other_keys[1]}), "ub")


            if other_keys[1] in equalities_map:
                for ek2 in equalities_map[other_keys[1]]:
                    ok = [key, ek2]
                    add_equiv(ok, other_keys[0], rev_seen, "ub")

            instr_map[other_keys[1]].append( make_unbetween(other_keys[1], key, other_keys[0]) )

            deps_map[other_keys[1]].add( tuple( sorted([key, other_keys[0]])))

            add_equiv([key, other_keys[0]], other_keys[1], rev_seen, "ub")

            """ This shit was not needed and was causing a bug
            if key in equalities_map:
                for ek in equalities_map[key]:
                    ok = [ek, other_key[0]]
                    add_equiv(ok, other_keys[1], rev_seen, "ub")

                    if other_keys[0] in equalities_map:
                        for ek2 in equalities_map[other_keys[0]]:
                            ok = [ek, ek2]
                            add_equiv(ok, other_keys[1], rev_seen.union({other_keys[0]}), "ub")


            if other_keys[0] in equalities_map:
                for ek2 in equalities_map[other_keys[0]]:
                    ok = [key, ek2]
                    add_equiv(ok, other_keys[1], rev_seen.union({other_keys[0]}), "ub")           
            """
        else:
            parts = line.split(" is ")
            key = parts[0]
            more_parts = parts[1].split(" from ")
            other_key = more_parts[1]
            offsets = [int(x) for x in more_parts[0].split(",")]
            instr_map[key].append(make_from(key, other_key, offsets[0], offsets[1]))
            line_map[f"{key}/{other_key}"] = (offsets[0], offsets[1])
            instr_map[other_key].append(make_from(other_key, key, -offsets[0], -offsets[1]))
            line_map[f"{other_key}/{key}"] = (-offsets[0], -offsets[1])

            deps_map[key].add( tuple([other_key]) )
            deps_map[other_key].add( tuple( [key]) )

            add_equiv(parts[1], key, set(), "offset")
            add_equiv(parts[1].replace("-","#").replace("+","-").replace("#","+").replace(other_key, key), other_key, set(), "offset")

            """ This shit was not needed
            for off_key in rev_map.keys():
                if "offset" in off_key and off_key.endswith(f"from {key}") and other_key not in rev_map[off_key]:
                    pts = [int(x) for x in off_key[6:].split(" from ")[0].split(",")]
                    for rmk in rev_map[off_key]:
                        instr_map[other_key].append( make_from(other_key, rmk, -pts[0]-offsets[0], -pts[1] - offsets[1]))
                        line_map[f"{other_key}/{rmk}"] = (-pts[0]-offsets[0], -pts[1] - offsets[1])
                        instr_map[rmk].append( make_from(rmk, other_key, pts[0]+offsets[0], pts[1] + offsets[1]))
                        line_map[f"{rmk}/{other_key}"] = (pts[0]+offsets[0], pts[1] + offsets[1])
                        deps_map[other_key].add(tuple([rmk]))
                        deps_map[rmk].add(tuple([other_key]))
            """

    for i,line in enumerate(instructions):
        if "is between" not in line:
            continue
        parts = line.split(" is between ")
        key = parts[0]
        other_keys = sorted(parts[1].split(" and "))

        for l2 in instructions[i+1:]:
            if "is between" not in l2:
                continue
            if l2 == line:
                continue
            parts2 = l2.split(" is between ")
            key2 = parts2[0]
            other_keys2 = sorted(parts2[1].split(" and "))
            if key == key2:
                continue
            if key in other_keys2:
                continue
            if key2 in other_keys:
                continue
            should_continue = False
            for k in other_keys:
                if k in other_keys2:
                    should_continue = True
                    break
            if should_continue:
                continue
            for pair1,pair2 in [
                    ((other_keys[0], other_keys2[0]), (other_keys[1], other_keys2[1])), 
                    ((other_keys[1], other_keys2[0]), (other_keys[0], other_keys2[1]))]:
                a,b = pair1
                c,d = pair2
                if f"{a}/{b}" in line_map and f"{c}/{d}" in line_map and line_map[f"{a}/{b}"] == line_map[f"{c}/{d}"]:
                    y,x = line_map[f"{a}/{b}"]
                    instr_map[key].append( make_from(key, key2, y,x) )
                    instr_map[key2].append( make_from(key2, key, -y,-x) )
                    deps_map[key].add(tuple([key2]))
                    deps_map[key2].add(tuple([key]))



    for key in equalities_map:
        old_items = equalities_map[key]
        equalities_map[key] = gimme_all(key, equalities_map, set(), {key})
        for kk in equalities_map[key].difference(old_items):
            instr_map[key].append( make_equals(key, kk))
        print(f"added {equalities_map[key].difference(old_items)}")

    print(equalities_map)
    #print(rev_map)
    return instr_map, deps_map, equalities_map


def gimme_all(key, equalities_map, full, seen):
    for item in equalities_map[key]:
        if item in seen:
            continue
        seen.add(item)
        full.add(item)
        full = full.union(gimme_all(item, equalities_map, full, seen))
    return full


def test():
    test_data = """
A is at 10606,13707
B is +17,-161 from A
C is -91,+60 from D
E is at 10379,13888
G is +0,-0 from H
SHOVEL is between F and C
F is at 9960,13817
D is between E and B
X is +5, -5 from Z
Y is +5, -5 from Z
Y is at 1,1
"""
    test_data2 = """
A is at 1,1
A is between B and F
C is +1,+1 from B
X is between C and E
E is +1,+1 from F
"""
    assert part1(parse_data(test_data)) == (10185,13797), "Should be 10185,13797"
    assert part2(parse_data(test_data)) == (1, 1), "Should be 31"
    assert part2(parse_data(test_data2)) == (2, 2), "Should be 31"
