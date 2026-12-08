"""Reference interpreter of the clock calculus of Faust.

It applies to the letter the equations of `clocks.md` and `clocked-signals.md`:

- the clocks: parent, cadence, the law p · 1 = p, fait(t), the lift π(n);
- the semantics of the signals, the bracket ⟦s⟧_c(n) of a signal seen from a clock;
- the clock rules (the judgement ⊢ s : c);
- the propagation ⟦C⟧_k(x1, x2, …) of a circuit under a current clock.

It is a judge, not a compiler: nothing is optimised, a value is found by unfolding
its equation, and remembered. Each function names the section of the documents it
transcribes.

Two things are not in the documents and belong to the interpreter:

- a recursive group is a named object (one symbol per group), and the propagation
  is remembered, so that the same circuit propagated twice with the same inputs
  under the same clock gives the same signals: this stands for the identity of the
  trees of the compiler;
- an index out of its table is refused, where the compiler saturates it.
"""

import math

# ---------------------------------------------------------------------------------
# Trees
# ---------------------------------------------------------------------------------
# Clocks, signals and circuits are trees, built once: two trees built from the same
# parts are the same object. Equality is then identity, as in the documents
# ("comparé par identité d'arbre").


class Node:
    __slots__ = ("tag", "args")

    def __repr__(self):
        return show(self)


_NODES = {}


def node(tag, *args):
    key = (tag,) + tuple((type(a).__name__, a) if isinstance(a, (int, float)) else a for a in args)
    n = _NODES.get(key)
    if n is None:
        n = Node()
        n.tag = tag
        n.args = args
        _NODES[key] = n
    return n


class ClockError(Exception):
    """A clock rule fails, or an instant that does not exist is read."""


# ---------------------------------------------------------------------------------
# Clocks (clocks.md)
# ---------------------------------------------------------------------------------

ROOT = node("root")  # ⊤


def const(v):
    return node("const", v)


def is_const(s, v=None):
    return s.tag == "const" and (v is None or s.args[0] == v)


def derive(p, r, occurrence=None):
    """p · r, normalised: the cadence 1 is neutral, p · 1 = p.

    The occurrence names the place that the clock is the clock of : the application of a
    region to its inputs, numbered by the propagation. Two regions of the same parent and
    of the same cadence have the same instants, but two clocks : the computations of each
    one are made in its own place. A clock built by hand, for the laws, has none."""
    if is_const(r, 1):
        return p
    if occurrence is None:
        return node("derive", p, r)
    return node("derive", p, r, occurrence)


def occurrence(c):
    """The occurrence of a clock, None for a clock that has none"""
    return c.args[2] if (c.tag == "derive" and len(c.args) > 2) else None


def parent(c):
    return c if c is ROOT else c.args[0]


def cadence(c):
    return const(1) if c is ROOT else c.args[1]


def ancestors(c):
    """c, its parent, and so on up to ⊤."""
    chain = [c]
    while c is not ROOT:
        c = parent(c)
        chain.append(c)
    return chain


def leq(c, a):
    """c ≤ a: a is an ancestor of c."""
    return a in ancestors(c)


def compatible(c1, c2):
    return leq(c1, c2) or leq(c2, c1)


def deepest(clocks, what="signals"):
    """c1 ⊓ c2 ⊓ … : the deepest of clocks that must be compatible."""
    c = ROOT
    for d in clocks:
        if leq(d, c):
            c = d
        elif not leq(c, d):
            raise ClockError("%s on incompatible clocks: %s and %s" % (what, show(c), show(d)))
    return c


# ---------------------------------------------------------------------------------
# Signals (clocked-signals.md, « Les signaux », « Les tables », « L'entrelacement »)
# ---------------------------------------------------------------------------------

COUNT = node("count")  # the cadence of S: 0 during the steps of the tables, then the length of each block
S = derive(ROOT, COUNT)  # the clock of the samples
SR = node("sr")  # the sampling rate of the run, a constant


def slider(name, default=0):
    return node("slider", name, default)


def inp(i):
    """The audio input number i of process, a signal of S."""
    return node("input", i)


def op(name, *args):
    """An operation without memory."""
    assert name in OPS, name
    return node("op", name, *args)


def delay(c, x, d):
    return node("delay", c, x, d)


def mem(c, x):
    """Mem(c, x) is Delay(c, x, 1)."""
    return delay(c, x, const(1))


def prefix(c, x0, x):
    return node("prefix", c, x0, x)


def up(c, y):
    """Up(c, y), the exit towards the parent of c. Never written with the cadence 1."""
    if c is ROOT:
        raise ClockError("Up carries the root clock")
    return node("up", c, y)


def tblrate(L, G):
    """τ(L, G), the cadence of the clock of a table: L during its step, 0 elsewhere."""
    return node("tblrate", L, G)


def gen(T, g):
    return node("gen", T, g)


def rotbl(L, table):
    return node("rotbl", L, table)


def wrtbl(k, L, table, w, x):
    return node("wrtbl", k, L, table, w, x)


def rdtbl(table, i):
    return node("rdtbl", table, i)


def unbraid(c, x, j, k):
    return node("unbraid", c, x, j, k)


def braid(c, ys):
    return node("braid", c, tuple(ys))


_GROUPS = {}  # the definitions of each recursive group


def group():
    """A new recursive group W, to be defined once with define()."""
    return node("group", len(_NODES))


def define(W, defs):
    assert W not in _GROUPS
    _GROUPS[W] = tuple(defs)


def proj(i, W):
    return node("proj", i, W)


def table_size(s):
    """The size of a table signal, None for an ordinary signal."""
    if s.tag == "gen":
        r = cadence(s.args[0])
        if r.tag != "tblrate":
            raise ClockError("Gen carries a clock that is not the clock of a table")
        return r.args[0]
    if s.tag == "rotbl":
        return s.args[0]
    if s.tag == "wrtbl":
        return s.args[1]
    return None


def zero(s):
    """What a signal is worth before the instant 0: 0, or the null array for a table."""
    L = table_size(s)
    return 0 if L is None else (0,) * L


# ---------------------------------------------------------------------------------
# Operations without memory
# ---------------------------------------------------------------------------------


def _wrap(v):
    """The integers of Faust are 32 bits wide."""
    if isinstance(v, int):
        return (v + 2**31) % 2**32 - 2**31
    return v


def _div(a, b):
    return a / b  # the division of Faust is real


def _rem(a, b):
    if isinstance(a, int) and isinstance(b, int):
        return int(math.fmod(a, b))
    return math.fmod(a, b)


OPS = {
    "+": lambda a, b: _wrap(a + b),
    "-": lambda a, b: _wrap(a - b),
    "*": lambda a, b: _wrap(a * b),
    "/": _div,
    "%": _rem,
    "<": lambda a, b: int(a < b),
    "<=": lambda a, b: int(a <= b),
    ">": lambda a, b: int(a > b),
    ">=": lambda a, b: int(a >= b),
    "==": lambda a, b: int(a == b),
    "!=": lambda a, b: int(a != b),
    "&": lambda a, b: a & b,
    "|": lambda a, b: a | b,
    "min": min,
    "max": max,
    "select2": lambda s, a, b: b if s != 0 else a,
    "int": lambda a: _wrap(int(a)),
    "float": float,
    "sin": math.sin,
    "cos": math.cos,
}

ARITY = {"select2": 3, "int": 1, "float": 1, "sin": 1, "cos": 1}


# ---------------------------------------------------------------------------------
# The clock rules (clocked-signals.md, « Les règles d'inférence »)
# ---------------------------------------------------------------------------------

_CLOCKS = {}  # ⊢ s : c, for the closed judgements
_CHECKED = set()  # ⊢ c ok


def clock(s):
    """The clock c such that ⊢ s : c. Raises ClockError when no rule applies."""
    return _clock(s, {}, _CLOCKS)


def check_clock(c):
    """⊢ c ok — rules (racine) and (clk), but for r ∈ ℕ, which is checked on the values."""
    if c is ROOT or c in _CHECKED:
        return
    _CHECKED.add(c)  # a cadence may depend on its own region, through a delay
    try:
        p, r = parent(c), cadence(c)
        check_clock(p)
        if not leq(p, clock(r)):
            raise ClockError("the cadence of %s is not visible from its parent" % show(c))
    except ClockError:
        _CHECKED.discard(c)
        raise


def _visible(c, s, hyps, cache, what):
    """c ≤ a, where ⊢ s : a."""
    a = _clock(s, hyps, cache)
    if not leq(c, a):
        raise ClockError("%s reads a signal of %s, that is not visible from %s" % (what, show(a), show(c)))


def _clock(s, hyps, cache):
    if s in cache:
        return cache[s]
    if s in _CLOCKS:
        return _CLOCKS[s]
    tag, a = s.tag, s.args
    if tag in ("const", "slider", "count", "tblrate", "sr"):  # (constante), (slider), (base)
        c = ROOT
    elif tag == "input":  # (entrée)
        c = S
    elif tag in ("op", "rdtbl", "rotbl"):  # (op)
        args = a[1:] if tag in ("op", "rotbl") else a
        c = deepest([_clock(x, hyps, cache) for x in args])
    elif tag in ("delay", "prefix", "wrtbl"):  # (mem)
        c = a[0]
        if c is ROOT:
            raise ClockError("an operation that counts time is written on the root clock")
        check_clock(c)
        for x in a[1:]:
            if isinstance(x, Node):
                _visible(c, x, hyps, cache, tag)
    elif tag == "unbraid":  # (mem), the argument being visible from the parent
        c = a[0]
        check_clock(c)
        _visible(parent(c), a[1], hyps, cache, tag)
    elif tag in ("up", "gen"):  # (up)
        check_clock(a[0])
        _visible(a[0], a[1], hyps, cache, tag)
        c = parent(a[0])
    elif tag == "braid":  # (up)
        check_clock(a[0])
        for y in a[1]:
            _visible(a[0], y, hyps, cache, tag)
        c = parent(a[0])
    elif tag == "proj":  # (hyp) and (proj)
        return _group_clock(a[1], hyps)
    else:
        raise ClockError("not a signal: " + tag)
    cache[s] = c
    return c


_GROUP_CLOCKS = {}


def _group_clock(W, hyps):
    if W in hyps:  # (hyp)
        return hyps[W]
    if W in _GROUP_CLOCKS:
        return _GROUP_CLOCKS[W]
    defs = _GROUPS[W]
    # (proj): the definitions are checked under the hypothesis W : c, then c must be
    # the deepest of their clocks. c is found with the hypothesis W : ⊤, that hides
    # nothing: it is the deepest of what the definitions read besides the group.
    guess = dict(hyps)
    guess[W] = ROOT
    c = deepest([_clock(e, guess, {}) for e in defs], "the definitions of a group")
    final = dict(hyps)
    final[W] = c
    if deepest([_clock(e, final, {}) for e in defs], "the definitions of a group") is not c:
        raise ClockError("the projections of a group do not share a clock")
    if not hyps:
        _GROUP_CLOCKS[W] = c
    return c


# ---------------------------------------------------------------------------------
# The zones (clocked-signals.md, « Les zones de calcul »)
# ---------------------------------------------------------------------------------

_RANKS = {}


def rank(s, c):
    """rg(s), the rank of the signal s in the clock c: the largest number of exits of c
    crossed by a path of immediate dependencies that leads to s. s is any signal of the
    program, of the clock c or not."""
    return _rank(s, c, set())


def clock_rank(d, c):
    """(rg-horloge): the rank in c of the clock d is the rank of its cadences."""
    return _clock_rank(d, c, set())


def _clock_rank(d, c, open_):
    if d is ROOT:
        return 0
    return max(_clock_rank(parent(d), c, open_), _rank(cadence(d), c, open_))


def _rank(s, c, open_):
    key = (s, c)
    if key in _RANKS:
        return _RANKS[key]
    if key in open_:
        raise ClockError("%s depends on itself in the same instant" % show(s))
    open_.add(key)
    tag, a = s.tag, s.args

    def rg(x):
        return _rank(x, c, open_) if isinstance(x, Node) else 0

    if tag in ("const", "slider", "count", "tblrate", "sr", "input", "gen"):  # (rg-feuille)
        k = 0  # (the content of a table is computed before the samples)
    elif tag in ("op", "rdtbl", "rotbl"):  # (rg-op)
        k = max([rg(x) for x in a] + [0])
    elif tag in ("up", "braid"):
        ys = a[1] if tag == "braid" else (a[1],)
        k = max(rg(y) for y in ys)
        if a[0] is c:  # (rg-sortie), the only rule that adds a detour
            k += 1
        else:  # (rg-autre-sortie)
            k = max(k, _clock_rank(a[0], c, open_))
    elif tag == "delay":  # (rg-mem): the amount, and the signal when the delay may be null
        k = max(_clock_rank(a[0], c, open_), rg(a[2]))
        if not (is_const(a[2]) and a[2].args[0] >= 1):
            k = max(k, rg(a[1]))
    elif tag == "prefix":  # (rg-mem): the initial value is read at the first instant
        k = max(_clock_rank(a[0], c, open_), rg(a[1]))
    elif tag == "wrtbl":  # (rg-mem): the index and the value written
        k = max(_clock_rank(a[0], c, open_), rg(a[3]), rg(a[4]))
    elif tag == "unbraid":  # (rg-mem): Delay(p, x, k−1−j) seen from c
        k = _clock_rank(a[0], c, open_)
        if a[3] - 1 - a[2] == 0:
            k = max(k, rg(a[1]))
    elif tag == "proj":  # (rg-proj): well founded, a definition reads its group through a delay
        k = rg(_GROUPS[a[1]][a[0]])
    else:
        raise ClockError("not a signal: " + tag)
    open_.discard(key)
    _RANKS[key] = k
    return k


def zone(s):
    """The zone of the signal s: its clock and its ranks, in that clock and in each of its
    ancestors below the clock of the samples, the deepest first. The zone of a signal of S,
    or of the root clock, is ()."""
    z, c = [], clock(s)
    while c is not ROOT and c is not S:
        z.append((c, rank(s, c)))
        c = parent(c)
    return tuple(z)


def is_selection(c):
    """A clock whose cadence is at most 1. Read on the form of the cadence: the cadence of a
    subdivision is a constant larger than 1, the one of an upsampling."""
    r = cadence(c)
    return not (is_const(r) and r.args[0] > 1)


def unexit(signals):
    """The signals where an exit of a selection, read from its own clock or from a descendant
    clock, is replaced by its signal: Up(c, y) is worth y there. Every clock is rewritten as
    the signals are, its cadence being one of them."""
    done, groups = {}, {}

    def read(x, k):
        """x, read from the clock k"""
        while isinstance(x, Node) and x.tag == "up" and is_selection(x.args[0]) and leq(k, x.args[0]):
            x = x.args[1]
        return rw(x)

    def rw_clock(d):
        return d if d is ROOT else derive(rw_clock(parent(d)), rw(cadence(d)), occurrence(d))

    def rw(x):
        if not isinstance(x, Node):
            return x
        if x in done:
            return done[x]
        tag, a = x.tag, x.args
        if tag in ("const", "slider", "count", "tblrate", "sr", "input", "gen", "group"):
            r = x
        elif tag == "proj":
            W = a[1]
            if W not in groups:
                groups[W] = group()
                define(groups[W], [rw(e) for e in _GROUPS[W]])
            r = proj(a[0], groups[W])
        elif tag in ("op", "rdtbl", "rotbl"):
            k = clock(x)
            r = node(tag, *[read(y, k) for y in a])
        elif tag == "braid":
            r = node(tag, rw_clock(a[0]), tuple(read(y, a[0]) for y in a[1]))
        elif tag in ("up", "delay", "prefix", "wrtbl", "unbraid"):  # read from the clock they carry
            r = node(tag, rw_clock(a[0]), *[read(y, a[0]) for y in a[1:]])
        else:
            raise ClockError("not a signal: " + tag)
        done[x] = r
        return r

    return [rw(x) for x in signals]


# ---------------------------------------------------------------------------------
# The semantics (clocks.md « La remontée », clocked-signals.md « La sémantique »)
# ---------------------------------------------------------------------------------


class Run:
    """One execution: the steps of the root clock, and the values given from outside.

    tables  : the tables of the program, in the order of their steps
    blocks  : the length of each block, one step per block, after the tables
    inputs  : inputs[i][n], the audio input i at the sample n
    sliders : sliders[name][b], the value set for the block b (the default otherwise)
    sr      : the sampling rate
    """

    def __init__(self, tables=(), blocks=(), inputs=(), sliders=None, sr=44100):
        self.tables = list(tables)
        self.blocks = list(blocks)
        self.inputs = inputs
        self.sliders = sliders or {}
        self.sr = sr
        self._fait = {}  # per clock: fait(0), fait(1), …
        self._pi = {}  # per clock: π(0), π(1), …
        self._values = {}

    # -- clocks.md, « La remontée » -------------------------------------------------

    def exists(self, c, n):
        """Is n an instant where c runs, in this run?"""
        if n < 0:
            return False
        if c is ROOT:
            return n < len(self.tables) + len(self.blocks)
        return self._reach(c, n)

    def _more(self, c):
        """One more instant of the parent of c: its cadence there, added to fait."""
        acc = self._fait.setdefault(c, [])
        t = len(acc)
        p = parent(c)
        if not self.exists(p, t):
            return False
        r = self.at(cadence(c), p, t)
        if not (isinstance(r, int) and r >= 0):  # (clk): r ∈ ℕ
            raise ClockError("the cadence of %s is %r at the instant %d of its parent" % (show(c), r, t))
        acc.append((acc[-1] if acc else 0) + r)
        self._pi.setdefault(c, []).extend([t] * r)
        return True

    def _reach(self, c, n):
        lifts = self._pi.setdefault(c, [])
        while len(lifts) <= n:
            if not self._more(c):
                return False
        return True

    def fait(self, c, t):
        """fait(t) = r(0) + … + r(t): the instants of c done at the end of the instant t of its parent."""
        if t < 0:
            return 0
        if c is ROOT:
            return t + 1
        acc = self._fait.setdefault(c, [])
        while len(acc) <= t:
            if not self._more(c):
                raise ClockError("the parent of %s has no instant %d" % (show(c), t))
        return acc[t]

    def pi(self, c, n):
        """π(n): the least t such that fait(t) > n. A negative instant lifts to a negative one."""
        if n < 0 or c is ROOT:
            return n
        if not self._reach(c, n):
            raise ClockError("%s has no instant %d" % (show(c), n))
        return self._pi[c][n]

    def lift(self, c, a, n):
        """π(c → a)(n), for an ancestor a of c."""
        while c is not a:
            n = self.pi(c, n)
            c = parent(c)
        return n

    # -- clocked-signals.md, « La sémantique » ---------------------------------------

    def at(self, s, c, n):
        """⟦s⟧_c(n): the signal s, seen from the clock c, at the instant n of c."""
        if n < 0:  # « Avant l'instant 0 »
            return zero(s)
        a = clock(s)
        if not leq(c, a):
            raise ClockError("a signal of %s is not visible from %s" % (show(a), show(c)))
        return self._own(s, a, self.lift(c, a, n))  # « Vue »

    def _own(self, s, c, n):
        """⟦s⟧_c(n) for the clock c of s, n ≥ 0."""
        key = (s, n)
        if key not in self._values:
            if not self.exists(c, n):
                raise ClockError("%s has no instant %d" % (show(c), n))
            self._values[key] = self._equation(s, c, n)
        return self._values[key]

    def _equation(self, s, c, n):
        tag, a = s.tag, s.args
        if tag == "const":  # « Constante »
            return a[0]
        if tag == "sr":
            return self.sr
        if tag == "slider":  # a value per step: the default during the steps of the tables
            b = n - len(self.tables)
            values = self.sliders.get(a[0], ())
            return values[b] if 0 <= b < len(values) else a[1]
        if tag == "count":
            b = n - len(self.tables)
            return self.blocks[b] if b >= 0 else 0
        if tag == "tblrate":  # L during the step of the table, 0 elsewhere
            return a[0] if n == self.tables.index((a[0], a[1])) else 0
        if tag == "input":
            return self.inputs[a[0]][n]
        if tag == "op":  # « Opération sans mémoire »
            return OPS[a[0]](*[self.at(x, c, n) for x in a[1:]])
        if tag == "delay":  # « Retard »
            d = self.at(a[2], c, n)
            if not (isinstance(d, int) and d >= 0):
                raise ClockError("a delay of %r instants" % (d,))
            return self.at(a[1], c, n - d)
        if tag == "prefix":
            return self.at(a[1], c, 0) if n == 0 else self.at(a[2], c, n - 1)
        if tag == "up":  # « Sortie » : c is here the parent, n is t
            return self.at(a[1], a[0], self.fait(a[0], n) - 1)
        if tag == "proj":
            return self.at(_GROUPS[a[1]][a[0]], c, n)
        # « La sémantique des tables »
        if tag == "gen":
            T, g = a
            done = self.fait(T, n)
            return tuple(self.at(g, T, j) if j < done else 0 for j in range(table_size(s)))
        if tag == "rotbl":
            return self.at(a[1], c, n)
        if tag == "rdtbl":
            table = self.at(a[0], c, n)
            return table[self._index(self.at(a[1], c, n), len(table))]
        if tag == "wrtbl":
            k, L, table, w, x = a
            before = self.at(table, k, 0) if n == 0 else self._own(s, c, n - 1)
            i = self._index(self.at(w, k, n), L)
            return before[:i] + (self.at(x, k, n),) + before[i + 1 :]
        # « Détresser et tresser »
        if tag == "unbraid":
            cc, x, j, k = a
            return self.at(x, parent(cc), k * n + j)
        if tag == "braid":
            cc, ys = a
            return self.at(ys[(n + 1) % len(ys)], cc, self.fait(cc, n) - 1)
        raise ClockError("not a signal: " + tag)

    @staticmethod
    def _index(i, L):
        """An index stays in [0, L): the interpreter does not saturate, it refuses."""
        if not (isinstance(i, int) and 0 <= i < L):
            raise ClockError("the index %r is not in [0, %d)" % (i, L))
        return i

    def seen(self, s, c, count):
        """The first values of s seen from c."""
        return [self.at(s, c, n) for n in range(count)]


# ---------------------------------------------------------------------------------
# Circuits (clocked-signals.md, « La propagation »)
# ---------------------------------------------------------------------------------

WIRE = node("c:wire")  # _
CUT = node("c:cut")  # !
MEM = node("c:mem")  # '
DELAY = node("c:delay")  # @
PREFIX = node("c:prefix")
SRC = node("c:sr")  # the sampling rate seen


def num(v):
    return node("c:num", v)


def prim(name):
    assert name in OPS, name
    return node("c:prim", name)


def hslider(name, default=0):
    return node("c:slider", name, default)


def captured(s):
    """A circuit without input that gives a signal already built: a captured signal."""
    return node("c:sig", s)


def route(n, sources):
    """A circuit of n inputs whose output number j is its input number sources[j]."""
    return node("c:route", n, tuple(sources))


def seq(*cs):
    """A : B : …"""
    c = cs[-1]
    for a in reversed(cs[:-1]):
        c = node("c:seq", a, c)
    return c


def par(*cs):
    """A , B , …"""
    c = cs[-1]
    for a in reversed(cs[:-1]):
        c = node("c:par", a, c)
    return c


def split(a, b):
    return node("c:split", a, b)


def merge(a, b):
    return node("c:merge", a, b)


def rec(a, b):
    """A ~ B"""
    return node("c:rec", a, b)


def ondemand(C):
    return node("c:ondemand", C)


def upsampling(C):
    return node("c:upsampling", C)


def downsampling(C):
    return node("c:downsampling", C)


def interleaved(n, m, C):
    return node("c:interleaved", n, m, C)


def rdtable(L, G):
    return node("c:rdtable", L, G)


def rwtable(L, G):
    return node("c:rwtable", L, G)


def apply(C, *args):
    """C(a, b, …): the arguments are plugged into the first inputs of C."""
    rest = arity(C)[0] - sum(arity(x)[1] for x in args)
    return seq(par(*(args + (WIRE,) * rest)), C)


_ARITIES = {}


def arity(C):
    """(number of inputs, number of outputs)"""
    if C not in _ARITIES:
        _ARITIES[C] = _arity(C)
    return _ARITIES[C]


def _arity(C):
    tag, a = C.tag, C.args
    if tag == "c:wire":
        return (1, 1)
    if tag == "c:cut":
        return (1, 0)
    if tag in ("c:num", "c:slider", "c:sr", "c:sig"):
        return (0, 1)
    if tag == "c:prim":
        return (ARITY.get(a[0], 2), 1)
    if tag == "c:route":
        return (a[0], len(a[1]))
    if tag == "c:mem":
        return (1, 1)
    if tag in ("c:delay", "c:prefix"):
        return (2, 1)
    if tag == "c:seq":
        (i, m), (m2, o) = arity(a[0]), arity(a[1])
        if m != m2:
            raise ValueError("A : B, with %d outputs for %d inputs" % (m, m2))
        return (i, o)
    if tag == "c:par":
        (i1, o1), (i2, o2) = arity(a[0]), arity(a[1])
        return (i1 + i2, o1 + o2)
    if tag == "c:split":
        (i, m), (m2, o) = arity(a[0]), arity(a[1])
        if m == 0 or m2 % m:
            raise ValueError("A <: B, with %d outputs for %d inputs" % (m, m2))
        return (i, o)
    if tag == "c:merge":
        (i, m), (m2, o) = arity(a[0]), arity(a[1])
        if m2 == 0 or m % m2:
            raise ValueError("A :> B, with %d outputs for %d inputs" % (m, m2))
        return (i, o)
    if tag == "c:rec":
        (ia, oa), (ib, ob) = arity(a[0]), arity(a[1])
        if ob > ia or ib > oa:
            raise ValueError("A ~ B, with arities that do not fit")
        return (ia - ob, oa)
    if tag in ("c:ondemand", "c:upsampling", "c:downsampling"):
        i, o = arity(a[0])
        return (i + 1, o)
    if tag == "c:interleaved":
        n, m, body = a
        frame_size(C)
        return (n, m)
    if tag == "c:rdtable":
        return (1, 1)
    if tag == "c:rwtable":
        return (3, 1)
    raise ValueError("not a circuit: " + tag)


def frame_size(C):
    """The size k of the frames of interleaved(n, m, C): deduced from the arities of C."""
    n, m, body = C.args
    i, o = arity(body)
    if n == 0 or m == 0 or i % n or o % m or i // n != o // m:
        raise ValueError("interleaved(%d, %d, C), with a circuit C of %d inputs and %d outputs" % (n, m, i, o))
    return i // n


class Propagation:
    """⟦C⟧_k(x1, x2, …) = (y1, y2, …).

    Besides the current clock, the propagation carries the sampling rate seen
    (« Les trois primitives du langage »).
    """

    _memo = {}
    _counters = {}
    _occurrences = [0]  # the number of the last occurrence of a region

    def _occurrence(self):
        """A new occurrence : the region applied to its inputs, propagated once (the memo
        gives the same signals, and the same clock, to the same application)"""
        self._occurrences[0] += 1
        return self._occurrences[0]

    def __call__(self, C, k, sr, xs=()):
        xs = tuple(xs)
        key = (C, k, sr, xs)
        if key not in self._memo:
            if len(xs) != arity(C)[0]:
                raise ValueError("%d signals for a circuit of %d inputs" % (len(xs), arity(C)[0]))
            self._memo[key] = tuple(self._rule(C, k, sr, xs))
        return self._memo[key]

    def _rule(self, C, k, sr, xs):
        tag, a = C.tag, C.args
        # « Les règles de propagation » : the circuits that do not count time
        if tag == "c:wire":
            return xs
        if tag == "c:cut":
            return ()
        if tag == "c:num":
            return (const(a[0]),)
        if tag == "c:slider":
            return (slider(a[0], a[1]),)
        if tag == "c:sig":
            return (a[0],)
        if tag == "c:sr":
            return (sr,)
        if tag == "c:prim":
            return (op(a[0], *xs),)
        if tag == "c:route":
            return tuple(xs[i] for i in a[1])
        # the compositions hand the current clock, unchanged, to their branches
        if tag == "c:seq":
            return self(a[1], k, sr, self(a[0], k, sr, xs))
        if tag == "c:par":
            i = arity(a[0])[0]
            return self(a[0], k, sr, xs[:i]) + self(a[1], k, sr, xs[i:])
        if tag == "c:split":
            ys = self(a[0], k, sr, xs)
            return self(a[1], k, sr, [ys[j % len(ys)] for j in range(arity(a[1])[0])])
        if tag == "c:merge":
            ys = self(a[0], k, sr, xs)
            m = arity(a[1])[0]
            sums = []
            for j in range(m):
                total = ys[j]
                for y in ys[j + m :: m]:
                    total = op("+", total, y)
                sums.append(total)
            return self(a[1], k, sr, sums)
        # the circuits that count time receive it
        if tag == "c:mem":
            return (mem(k, xs[0]),)
        if tag == "c:delay":
            return (delay(k, xs[0], xs[1]),)
        if tag == "c:prefix":
            return (prefix(k, xs[0], xs[1]),)
        if tag == "c:rec":  # A ~ B, with W the recursive group created
            A, B = a
            W = group()
            zs = self(B, k, sr, [mem(k, proj(i, W)) for i in range(arity(B)[0])])
            ys = self(A, k, sr, zs + xs)
            define(W, ys)
            return tuple(proj(i, W) for i in range(len(ys)))
        if tag in ("c:ondemand", "c:upsampling", "c:downsampling"):
            return self._region(tag, a[0], k, sr, xs)
        if tag == "c:interleaved":
            return self._framed(C, k, sr, xs)
        if tag == "c:rdtable":  # « La règle de la table »
            L, G = a
            return (rdtbl(rotbl(L, self._generator(L, G)), xs[0]),)
        if tag == "c:rwtable":
            L, G = a
            return (rdtbl(wrtbl(k, L, self._generator(L, G), xs[0], xs[1]), xs[2]),)
        raise ValueError("not a circuit: " + tag)

    def _modulo(self, k, N):
        """The counter modulo N written on the clock k: it is worth t mod N at the instant t."""
        if (k, N) not in self._counters:
            V = group()  # V(t) = (t + 1) mod N
            define(V, [op("%", op("+", mem(k, proj(0, V)), const(1)), const(N))])
            self._counters[(k, N)] = (mem(k, proj(0, V)), proj(0, V))
        return self._counters[(k, N)]

    def _region(self, tag, C, k, sr, xs):
        """« La règle de la région »"""
        first, xs = xs[0], xs[1:]
        if tag == "c:ondemand":
            r, inside = first, sr
        else:
            # N is a constant signal, an integer ≥ 1
            if not (first.tag == "const" and isinstance(first.args[0], int) and first.args[0] >= 1):
                raise ClockError("the factor of an upsampling or of a downsampling is not a constant integer ≥ 1")
            N = first.args[0]
            if N == 1:
                r, inside = first, sr
            elif tag == "c:upsampling":
                r, inside = first, op("*", sr, first)
            else:  # 1 when the counter modulo N, written on the current clock, is worth 0
                r, inside = op("==", self._modulo(k, N)[0], const(0)), op("/", sr, first)
        c = derive(k, r, self._occurrence())
        if c is k:  # the constant cadence 1: no new clock, no exit
            return self(C, k, sr, xs)
        return tuple(up(c, y) for y in self(C, c, inside, xs))

    def _framed(self, C, p, sr, xs):
        """« La règle de l'entrelacement »"""
        n, m, body = C.args
        k = frame_size(C)
        if k == 1:
            return self(body, p, sr, xs)
        # the frame cadence of size k: 1 when t mod k = k − 1
        c = derive(p, op("==", self._modulo(p, k)[1], const(0)), self._occurrence())
        ys = self(body, c, sr, [unbraid(c, x, j, k) for x in xs for j in range(k)])
        return tuple(braid(c, ys[b * k : b * k + k]) for b in range(m))

    def _generator(self, L, G):
        """Gen(T, g), where (g) = ⟦G⟧_T() and T = ⊤ · τ(L, G)."""
        T = derive(ROOT, tblrate(L, G))
        (g,) = self(G, T, SR, ())
        return gen(T, g)


def tables_of(signals):
    """The tables that signals read, in the order of their steps: a table comes after
    those its generator reads (« L'initialisation comme un tout »)."""
    tables, seen = [], set()

    def visit(x):
        if isinstance(x, tuple):
            for y in x:
                visit(y)
        if not isinstance(x, Node) or x in seen:
            return
        seen.add(x)
        if x.tag == "group":
            visit(_GROUPS[x])
        elif not x.tag.startswith("c:"):
            visit(x.args)
        if x.tag == "gen":
            r = cadence(x.args[0])
            if (r.args[0], r.args[1]) not in tables:
                tables.append((r.args[0], r.args[1]))

    visit(tuple(signals))
    return tables


class Program:
    """process, propagated with the clock of the samples."""

    def __init__(self, process):
        self.process = process
        self.inputs = arity(process)[0]
        self.outputs = Propagation()(process, S, SR, [inp(i) for i in range(self.inputs)])
        self.tables = tables_of(self.outputs)
        for o in self.outputs:  # the clock rules, and an output visible from S
            if not leq(S, clock(o)):
                raise ClockError("an output of process is on %s" % show(clock(o)))

    def start(self, blocks, inputs=(), sliders=None, sr=44100):
        return Run(self.tables, blocks, inputs, sliders, sr)

    def run(self, samples, inputs=(), sliders=None, sr=44100, block=None):
        """The outputs, sample by sample: one list per output."""
        block = block or samples
        blocks = [block] * (samples // block) + ([samples % block] if samples % block else [])
        run = self.start(blocks, inputs, sliders, sr)
        return [run.seen(o, S, samples) for o in self.outputs]


# ---------------------------------------------------------------------------------
# Printing
# ---------------------------------------------------------------------------------


def show(x):
    if not isinstance(x, Node):
        return repr(x)
    tag, a = x.tag, x.args
    if x is ROOT:
        return "⊤"
    if x is S:
        return "S"
    if tag == "derive":  # the occurrence of a clock, when it has one, after its cadence
        return "%s · %s%s" % (show(a[0]), show(a[1]), "" if len(a) < 3 else "#%d" % a[2])
    if tag == "const":
        return repr(a[0])
    if tag == "count":
        return "count"
    if tag == "sr":
        return "SR"
    if tag == "tblrate":
        return "τ(%d, …)" % a[0]
    if tag == "slider":
        return a[0]
    if tag == "input":
        return "x%d" % a[0]
    if tag == "group":
        return "W%d" % a[0]
    if tag == "proj":
        return "Proj(%d, %s)" % (a[0], show(a[1]))
    if tag == "op":
        return "%s(%s)" % (a[0], ", ".join(show(y) for y in a[1:]))
    if tag == "braid":
        return "Braid(%s, %s)" % (show(a[0]), ", ".join(show(y) for y in a[1]))
    names = {"delay": "Delay", "prefix": "Prefix", "up": "Up", "gen": "Gen", "rotbl": "ROTbl",
             "wrtbl": "WRTbl", "rdtbl": "RDTbl", "unbraid": "Unbraid"}  # fmt: skip
    if tag in names:
        return "%s(%s)" % (names[tag], ", ".join(show(y) for y in a))
    return tag
