def samples(rng):
    # a case is a list of (type, extra references) and a list of (container, member)
    tree = lambda ns: ([(t, e) for t, e, _ in ns], [(p, k) for k, (_, _, p) in enumerate(ns) if k])
    fixed = [tree([])] + [tree([(t, 0, 0)]) for t in range(8)]
    fixed += [tree([(c, 0, 0)] + [(t % 8, 0, 0) for t in range(7)]) for c in (0, 1)]                 # one wide container
    fixed += [tree([(k % 2, 0, max(k - 1, 0)) for k in range(8)]), tree([(0, 0, max(k - 1, 0)) for k in range(8)])]  # deep nesting
    fixed += [tree([(1, 0, 0), (0, 1, 0), (2, 0, 1), (1, 0, 1), (3, 0, 3)]), tree([(0, 0, 0), (1, 200, 0), (4, 5, 1)])]
    fixed += [([(c, 0), (t, e)], [(0, 1)] * r) for c in (0, 1) for t, e, r in ((2, 0, 2), (3, 0, 10), (0, 1, 10), (5, 0, 3))]  # one member many times
    fixed += [([(0, 0), (1, 0), (0, e), (2, 0)], [(0, 1), (0, 2), (1, 2), (1, 3), (2, 3)]) for e in (0, 1)]       # shared by two containers
    fixed += [([(1, 0), (0, 0), (1, 1), (4, 0)], [(0, 1), (0, 2), (1, 3), (2, 3)])]                               # one of two containers stays
    fixed += [([(0, 0)] * 8, [(k, k + 1) for k in range(7)] + [(0, 2), (0, 3), (1, 7)]), ([(0, 0)] * 8, [(0, k) for k in range(1, 8)] + [(0, 7)] * 3)]
    for k in range(200):
        if k < len(fixed): ns, ls = fixed[k]
        else:
            ns = [(rng.randrange(2), 0)]; ls = []
            pick = lambda i: rng.choice([j for j in range(i) if ns[j][0] < 2])
            for i in range(1, rng.randrange(2, 9)):
                ls.append((pick(i), i))
                ns.append((rng.choice([0, 0, 1, 1, 2, 3, 4, rng.randrange(8)]), rng.choice([0, 0, 0, 0, 1, 2, rng.randrange(201)])))
            for _ in range(rng.randrange(11 - len(ls))):
                c = rng.randrange(1, len(ns)); ls.append((pick(c), c))
            rng.shuffle(ls)
        yield [len(ns), len(ls)], [bytes(x for v in ns for x in v), bytes(x for l in ls for x in l), bytes(rng.randrange(256) for _ in range(2 * len(ns)))]
