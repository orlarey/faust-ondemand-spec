"""The tables, the laws and the examples of clocks.md and clocked-signals.md, replayed.

Each test names the section it replays. Run it with: python3 test_documents.py
"""

import random
import unittest

import clocked
from clocked import *  # noqa: F403

# -- a few circuits -----------------------------------------------------------------

ADD, SUB, MUL = prim("+"), prim("-"), prim("*")
RAMP = rec(apply(ADD, num(1)), WIRE)  # +(1) ~ _ : 1, 2, 3, …
ONE_POLE = rec(ADD, apply(MUL, num(0.5)))  # + ~ *(0.5)
NOISE = rec(apply(ADD, num(12345)), apply(MUL, num(1103515245)))  # the random of no.noise


def delayed(v, d):
    """v@d"""
    return apply(DELAY, num(v), num(d))


def region(c, cadence):
    """S · cadence, for a cadence given as a signal"""
    return derive(c, cadence)


def bare(signals):
    """The text of signals, without the occurrences of their clocks : a signal built by hand
    has clocks without occurrence"""
    import re

    return re.sub(r"#[0-9]+", "", ", ".join(show(x) for x in signals))


def some(n, lo=0, hi=1, seed=1):
    rnd = random.Random(seed)
    return [rnd.randint(lo, hi) for _ in range(n)]


def reals(n, seed=2):
    rnd = random.Random(seed)
    return [rnd.uniform(-1, 1) for _ in range(n)]


class Clocks(unittest.TestCase):
    """clocks.md"""

    def test_cadence_one_is_neutral(self):
        # « La construction p · r » : p · 1 = p, for every clock
        c = derive(S, inp(0))
        self.assertIs(derive(S, const(1)), S)
        self.assertIs(derive(c, const(1)), c)
        self.assertIs(parent(c), S)
        self.assertIs(cadence(c), inp(0))
        self.assertIsNot(derive(S, const(2)), S)

    def test_root(self):
        # « L'horloge racine » : its own parent, of cadence 1 ; ⊤ = ⊤ · 1 is the general law
        self.assertIs(parent(ROOT), ROOT)
        self.assertTrue(is_const(cadence(ROOT), 1))
        self.assertIs(derive(ROOT, const(1)), ROOT)
        run = Run(blocks=[3, 3])
        self.assertEqual([run.fait(ROOT, t) for t in range(2)], [1, 2])
        self.assertEqual([run.pi(ROOT, n) for n in range(2)], [0, 1])

    def lift_table(self, r):
        c = derive(S, inp(0))
        run = Run(blocks=[len(r)], inputs=[r])
        fait = [run.fait(c, t) for t in range(len(r))]
        return fait, [f - 1 for f in fait], [run.pi(c, n) for n in range(fait[-1])], run, c

    def test_lift_first_example(self):
        # « La remontée », first table : the cadence 1, 0, 3, 1
        fait, current, pi, run, c = self.lift_table([1, 0, 3, 1])
        self.assertEqual(fait, [1, 1, 4, 5])
        self.assertEqual(current, [0, 0, 3, 4])
        self.assertEqual(pi, [0, 2, 2, 2, 3])
        self.assertFalse(run.exists(c, 5))  # a finite clock has no instant after its last one

    def test_lift_second_example(self):
        # « La remontée », second table : a cadence that starts with 0
        fait, current, pi, _, _ = self.lift_table([0, 0, 1, 2])
        self.assertEqual(fait, [0, 0, 1, 3])
        self.assertEqual(current, [-1, -1, 0, 2])  # −1 while the clock has not started
        self.assertEqual(pi, [2, 3, 3])

    def test_steps(self):
        # « Les étapes du programme » : one step per table, then one per block
        g1, g2 = RAMP, apply(MUL, RAMP, num(2))
        P = Program(par(apply(rdtable(3, g1), num(0)), apply(rdtable(5, g2), num(0))))
        run = P.start(blocks=[4, 2])
        steps = range(4)
        self.assertEqual([run.at(COUNT, ROOT, t) for t in steps], [0, 0, 4, 2])
        self.assertEqual([run.at(tblrate(3, g1), ROOT, t) for t in steps], [3, 0, 0, 0])
        self.assertEqual([run.at(tblrate(5, g2), ROOT, t) for t in steps], [0, 5, 0, 0])
        self.assertEqual([run.fait(S, t) for t in steps], [0, 0, 4, 6])

    def test_order(self):
        # « Les ancêtres » : the tree of the drawing
        h = inp(0)
        T1, T2 = derive(ROOT, tblrate(3, RAMP)), derive(ROOT, tblrate(5, RAMP))
        Sh, S4 = derive(S, h), derive(S, const(4))
        Sh2 = derive(Sh, const(2))
        self.assertEqual(ancestors(Sh2), [Sh2, Sh, S, ROOT])
        self.assertTrue(leq(Sh2, S) and leq(Sh2, Sh2) and leq(S, ROOT))
        self.assertFalse(leq(S, Sh))
        for a, b in [(Sh, S4), (T1, T2), (T1, S), (Sh2, S4)]:
            self.assertFalse(compatible(a, b))
        self.assertIs(deepest([S, Sh2, ROOT, Sh]), Sh2)
        with self.assertRaises(ClockError):
            deepest([Sh, S4])

    def test_cadence_zero(self):
        # p · 0 is an ordinary clock that never runs ; it keeps its parent
        c = derive(S, const(0))
        run = Run(blocks=[4])
        self.assertIs(parent(c), S)
        self.assertEqual([run.fait(c, t) for t in range(4)], [0, 0, 0, 0])
        self.assertFalse(run.exists(c, 0))
        self.assertEqual(run.seen(up(c, const(7)), S, 4), [0, 0, 0, 0])  # law « Cadence nulle »


class Signals(unittest.TestCase):
    """clocked-signals.md, « Les signaux » and « La sémantique »"""

    def test_views(self):
        # « Voir un signal depuis un repère descendant »
        x, h = [10, 11, 12, 13, 14, 15], [0, 1, 0, 1, 1, 0]
        run = Run(blocks=[3, 3], inputs=[x, h], sliders={"u": [5, 7]})
        u = slider("u", 1)
        self.assertEqual(run.seen(const(3), S, 6), [3] * 6)
        self.assertEqual(run.seen(u, S, 6), [5, 5, 5, 7, 7, 7])  # the value of its block
        self.assertEqual(run.seen(inp(0), derive(S, inp(1)), 3), [11, 13, 14])  # at the demands
        self.assertEqual(run.seen(inp(0), derive(S, const(2)), 6), [10, 10, 11, 11, 12, 12])  # kept N instants

    def test_slider_seen_from_a_generator(self):
        # a slider seen from the generator of a table is worth its default value
        P = Program(apply(rdtable(4, hslider("u", 9)), num(2)))
        self.assertEqual(P.run(4, sliders={"u": [1]}), [[9, 9, 9, 9]])

    def test_exit(self):
        # « Sortir un signal vers le repère parent »
        x, h = [10, 11, 12, 13, 14, 15], [0, 1, 0, 1, 1, 0]
        run = Run(blocks=[6], inputs=[x, h])
        c = derive(S, inp(1))
        self.assertEqual(run.seen(up(c, inp(0)), S, 6), [0, 11, 11, 13, 14, 14])  # held, 0 before the start
        n = RAMP_SIGNAL(derive(S, const(3)))
        self.assertEqual(run.seen(up(derive(S, const(3)), n), S, 3), [3, 6, 9])  # the last of each group

    def test_delayed_slider(self):
        # « Un slider retardé » : blocks of 4 samples, u worth a then b
        a, b = 5, 7
        run = Run(blocks=[4, 4], sliders={"u": [a, b]})
        u = slider("u")
        self.assertEqual(run.seen(u, S, 8), [a, a, a, a, b, b, b, b])
        self.assertEqual(run.seen(mem(S, u), S, 8), [0, a, a, a, a, b, b, b])

    def test_see_then_delay(self):
        # « Voir puis retarder n'est pas retarder puis voir »
        x, h = [1, 2, 3, 4, 5, 6], [1, 0, 0, 1, 0, 1]
        run = Run(blocks=[6], inputs=[x, h])
        c = derive(S, inp(1))
        self.assertEqual(run.seen(mem(c, inp(0)), c, 3), [0, 1, 4])  # counted in c
        self.assertEqual(run.seen(mem(S, inp(0)), c, 3), [0, 3, 5])  # counted in S, then seen


def RAMP_SIGNAL(c):
    """The signal of +(1) ~ _ written on the clock c"""
    W = group()
    define(W, [op("+", mem(c, proj(0, W)), const(1))])
    return proj(0, W)


class DelayInEachRegion(unittest.TestCase):
    """clocked-signals.md, « Un retard dans chaque région » : 1@2"""

    def test_no_region(self):
        self.assertEqual(Program(delayed(1, 2)).run(5), [[0, 0, 1, 1, 1]])

    def test_ondemand(self):
        h = [0, 0, 1, 0, 0, 1, 1, 0, 1, 0]
        P = Program(ondemand(delayed(1, 2)))
        (o,) = P.outputs
        c, y = o.args
        run = P.start([10], [h])
        self.assertEqual([run.fait(c, t) for t in range(10)], [0, 0, 1, 1, 1, 2, 3, 3, 4, 4])
        self.assertEqual([run.pi(c, n) for n in range(4)], [2, 5, 6, 8])
        self.assertEqual(run.seen(y, c, 4), [0, 0, 1, 1])
        self.assertEqual(run.seen(o, S, 10), [0, 0, 0, 0, 0, 0, 1, 1, 1, 1])

    def test_upsampling(self):
        P = Program(apply(upsampling(delayed(1, 2)), num(3)))
        (o,) = P.outputs
        c, y = o.args
        run = P.start([3])
        self.assertEqual(run.seen(y, c, 9), [0, 0, 1, 1, 1, 1, 1, 1, 1])
        self.assertEqual([run.fait(c, t) for t in range(3)], [3, 6, 9])
        self.assertEqual(run.seen(o, S, 3), [1, 1, 1])

    def test_downsampling(self):
        P = Program(apply(downsampling(delayed(1, 2)), num(3)))
        (o,) = P.outputs
        c, y = o.args
        run = P.start([10])
        self.assertEqual(run.seen(cadence(c), S, 10), [1, 0, 0, 1, 0, 0, 1, 0, 0, 1])
        self.assertEqual([run.fait(c, t) for t in range(10)], [1, 1, 1, 2, 2, 2, 3, 3, 3, 4])
        self.assertEqual(run.seen(y, c, 4), [0, 0, 1, 1])
        self.assertEqual(run.seen(o, S, 10), [0, 0, 0, 0, 0, 0, 1, 1, 1, 1])

    def test_when_the_output_becomes_one(self):
        # the table that closes the section
        def first(values):
            return values.index(1)

        for d in range(0, 7):
            self.assertEqual(first(Program(delayed(1, d)).run(40)[0]), d)
            h = some(60, seed=d)
            demands = [t for t in range(60) if h[t]]
            self.assertEqual(first(Program(ondemand(delayed(1, d))).run(60, [h])[0]), demands[d])
            for N in (2, 3, 4):
                self.assertEqual(first(Program(apply(upsampling(delayed(1, d)), num(N))).run(40)[0]), d // N)
                self.assertEqual(first(Program(apply(downsampling(delayed(1, d)), num(N))).run(40)[0]), d * N)


class Propagating(unittest.TestCase):
    """clocked-signals.md, « La propagation »"""

    def test_cadence_one_is_no_region(self):
        # « La règle de la région », second case : the signals of C itself
        for C in (RAMP, ONE_POLE, delayed(1, 2)):
            plain = Program(C).outputs
            self.assertEqual(Program(apply(ondemand(C), num(1))).outputs, plain)
            self.assertEqual(Program(apply(upsampling(C), num(1))).outputs, plain)
            self.assertEqual(Program(apply(downsampling(C), num(1))).outputs, plain)

    def test_factor_is_a_constant(self):
        # N is a constant signal
        with self.assertRaises(ClockError):
            Program(upsampling(RAMP))  # the factor comes from an input
        with self.assertRaises(ClockError):
            Program(apply(downsampling(RAMP), num(0)))

    def test_cadence_is_a_natural_number(self):
        # (clk) : r ∈ ℕ ; no fallback
        with self.assertRaises(ClockError):
            Program(ondemand(RAMP)).run(3, [[1, -1, 0]])
        with self.assertRaises(ClockError):
            Program(ondemand(RAMP)).run(3, [[1, 0.5, 0]])

    def test_sampling_rate_seen(self):
        # « Les trois primitives du langage » : SR, SR / N, N · SR
        self.assertEqual(Program(SRC).run(1, sr=48000), [[48000]])
        self.assertEqual(Program(apply(ondemand(SRC), num(1))).run(1, sr=48000), [[48000]])
        self.assertEqual(Program(ondemand(SRC)).run(2, [[1, 1]], sr=48000), [[48000, 48000]])
        self.assertEqual(Program(apply(downsampling(SRC), num(2))).run(2, sr=48000), [[24000, 24000]])
        self.assertEqual(Program(apply(upsampling(SRC), num(2))).run(2, sr=48000), [[96000, 96000]])
        nested = apply(upsampling(apply(downsampling(SRC), num(2))), num(2))
        self.assertEqual(Program(nested).run(2, sr=48000), [[48000, 48000]])

    def test_mixed_cadence_by_nesting(self):
        # upsampling(ondemand(C)(j < x))(N) : C runs x times during each instant, while x ≤ N
        N = 4
        # j, the number of the instant of the subdivision modulo N : 0, 1, …, N−1, 0, …
        j = seq(rec(apply(ADD, num(1)), WIRE), apply(SUB, WIRE, num(1)), apply(prim("%"), WIRE, num(N)))
        body = apply(ondemand(RAMP), seq(par(j, WIRE), prim("<")))  # one input, x
        P = Program(apply(upsampling(body), num(N)))
        x = [2, 0, 4, 1, 3, 0]
        totals = [sum(x[: t + 1]) for t in range(len(x))]
        self.assertEqual(P.run(len(x), [x]), [totals])

    def test_two_ramps(self):
        # « Trois sortes d'opérations » : ramp, ondemand(ramp) — two distinct ramps
        h = [1, 0, 0, 1, 1, 0]
        a, b = Program(par(RAMP, ondemand(RAMP))).run(6, [h])
        self.assertEqual(a, [1, 2, 3, 4, 5, 6])
        self.assertEqual(b, [1, 1, 1, 2, 3, 3])

    def test_recursive_group_clock(self):
        # (proj) : the clock of a group is the one of the Mem that closes its loop
        P = Program(ondemand(RAMP))
        (o,) = P.outputs
        c, y = o.args
        self.assertIs(clock(y), c)
        self.assertIs(clock(o), S)


class Tables(unittest.TestCase):
    """clocked-signals.md, « Les tables »"""

    def test_gen_keeps_all_the_values(self):
        # « La sémantique des tables » : null before the step of the table, complete from it
        P = Program(par(apply(rdtable(4, RAMP), WIRE), RAMP))
        table = P.outputs[0].args[0]
        run = P.start([3], [[0, 0, 0]])
        self.assertEqual(run.at(table, ROOT, 0), (1, 2, 3, 4))
        self.assertEqual(run.at(table, ROOT, 1), (1, 2, 3, 4))
        self.assertEqual(run.at(table, ROOT, -1), (0, 0, 0, 0))
        self.assertEqual(P.run(4, [[3, 0, 2, 1]])[0], [4, 1, 3, 2])

    def test_generator_restarts_from_zero(self):
        # the generator runs on the clock of its table, not on the one of the samples
        P = Program(par(RAMP, apply(rdtable(4, RAMP), WIRE)))
        self.assertEqual(P.run(4, [[0, 1, 2, 3]]), [[1, 2, 3, 4], [1, 2, 3, 4]])

    def test_table_read_in_a_region(self):
        # the table and its content are computed outside the region
        P = Program(ondemand(apply(rdtable(4, RAMP), RAMP)))  # h, then the reading index is a ramp of the region
        self.assertEqual(P.run(5, [[0, 1, 1, 0, 1]]), [[0, 2, 3, 3, 4]])

    def test_generator_with_regions(self):
        P = Program(apply(rdtable(4, apply(upsampling(RAMP), num(4))), WIRE))
        self.assertEqual(P.run(4, [[0, 1, 2, 3]]), [[4, 8, 12, 16]])
        T = P.outputs[0].args[0].args[1].args[0]
        self.assertIs(parent(T), ROOT)  # the clock of the table derives from the root clock

    def test_reading_sees_the_writing_of_the_same_instant(self):
        P = Program(rwtable(4, num(0)))  # w, x, i
        w, x, i = [0, 1, 2, 3, 0], [10, 11, 12, 13, 14], [0, 0, 2, 1, 0]
        self.assertEqual(P.run(5, [w, x, i]), [[10, 10, 12, 11, 14]])

    def test_initial_content(self):
        P = Program(rwtable(4, RAMP))
        w, x, i = [0, 0, 0, 0], [9, 9, 9, 9], [1, 2, 3, 0]
        self.assertEqual(P.run(4, [w, x, i]), [[2, 3, 4, 9]])

    def test_two_rwtables_in_two_regions(self):
        # « La table en lecture-écriture » : two tables, as two delays would be two delays
        T = rwtable(2, num(0))
        body = seq(par(num(0), WIRE, num(0)), T)  # writes its input at the index 0, and reads it
        P = Program(par(ondemand(body), ondemand(body)))
        h1, x, h2 = [1, 0, 1, 0], [5, 6, 7, 8], [0, 1, 0, 0]
        self.assertEqual(P.run(4, [h1, x, h2, x]), [[5, 5, 7, 7], [0, 6, 6, 6]])
        self.assertIsNot(P.outputs[0].args[1].args[0], P.outputs[1].args[1].args[0])

    def test_rwtable_written_at_the_demands(self):
        # in an ondemand the table keeps the slider of the last demand, not its current value
        body = seq(par(num(0), hslider("u"), num(0)), rwtable(2, num(0)))
        P = Program(ondemand(body))
        self.assertEqual(P.run(4, [[1, 0, 0, 1]], sliders={"u": [1, 2, 3, 4]}, block=1), [[1, 1, 1, 4]])

    def test_same_table_twice_is_shared(self):
        P = Program(par(apply(rdtable(4, RAMP), WIRE), apply(rdtable(4, RAMP), WIRE)))
        self.assertEqual(len(P.tables), 1)
        self.assertIs(P.outputs[0].args[0], P.outputs[1].args[0])

    def test_table_that_reads_a_table(self):
        # « L'initialisation comme un tout » : two tables of the same size, two steps, the read one first
        inner = rdtable(4, RAMP)  # 1 2 3 4
        outer_gen = seq(RAMP, apply(SUB, WIRE, num(1)), inner, apply(MUL, WIRE, num(10)))  # 10 20 30 40
        P = Program(apply(rdtable(4, outer_gen), WIRE))
        self.assertEqual(P.tables, [(4, RAMP), (4, outer_gen)])
        self.assertEqual(P.run(4, [[0, 1, 2, 3]]), [[10, 20, 30, 40]])
        run = P.start([4], [[0, 1, 2, 3]])
        self.assertEqual([run.at(COUNT, ROOT, t) for t in range(3)], [0, 0, 4])
        outer = P.outputs[0].args[0]  # null before its step, complete from it
        self.assertEqual([run.at(outer, ROOT, t) for t in range(3)], [(0, 0, 0, 0), (10, 20, 30, 40), (10, 20, 30, 40)])

    def test_generator_cannot_capture(self):
        # « Ce qu'un générateur peut capturer » : process(x) = rdtable(16, x, index)
        with self.assertRaises(ClockError):
            Program(apply(rdtable(16, captured(inp(0))), WIRE))
        Program(apply(rdtable(16, captured(slider("u", 3))), WIRE))  # a signal of the root clock

    def test_index_out_of_the_table(self):
        with self.assertRaises(ClockError):
            Program(apply(rdtable(4, RAMP), WIRE)).run(1, [[4]])


class Interleaving(unittest.TestCase):
    """clocked-signals.md, « L'entrelacement »"""

    K = 4

    def scaled(self, factors):
        """A circuit with one output per input, each one scaled"""
        return par(*[apply(MUL, WIRE, num(f)) for f in factors])

    def test_the_table(self):
        # « La primitive » : n = m = 1, k = 4 ; C receives a frame, the output unrolls its results
        x = [1, 2, 3, 4, 5, 6, 7, 8]
        P = Program(interleaved(1, 1, self.scaled([1, 10, 100, 1000])))
        self.assertEqual(P.run(8, [x]), [[0, 0, 0, 1, 20, 300, 4000, 5]])

    def test_latency(self):
        x = reals(40)
        P = Program(interleaved(1, 1, par(WIRE, WIRE, WIRE, WIRE)))
        self.assertEqual(P.run(40, [x]), [[0, 0, 0] + x[:37]])

    def test_frame_cadence(self):
        P = Program(interleaved(1, 1, par(WIRE, WIRE, WIRE, WIRE)))
        c = P.outputs[0].args[0]
        run = P.start([8], [[0] * 8])
        self.assertEqual(run.seen(cadence(c), S, 8), [0, 0, 0, 1, 0, 0, 0, 1])

    def test_frames_are_reversed(self):
        # a body that reverses each frame
        x = list(range(1, 13))
        expected = [0, 0, 0, 4, 3, 2, 1, 8, 7, 6, 5, 12]
        self.assertEqual(Program(interleaved(1, 1, route(4, (3, 2, 1, 0)))).run(12, [x]), [expected])

    def test_two_inputs_one_output(self):
        # the inputs of C : the k samples of the first input, then those of the second
        C = par(ADD, ADD)  # (a0 + a1, b0 + b1)
        a, b = [1, 2, 3, 4, 5, 6], [10, 20, 30, 40, 50, 60]
        P = Program(interleaved(2, 1, C))
        # the output braids the two results of each frame : a0 + a1, then b0 + b1
        self.assertEqual(P.run(6, [a, b]), [[0, 3, 30, 7, 70, 11]])

    def test_equivalence(self):
        # « L'équivalence avec les autres opérations » : the same values by the two paths
        k = self.K
        x = reals(41)
        P = Program(interleaved(1, 1, seq(par(RAMP_TIMES, WIRE, MEM, WIRE))))
        (o,) = P.outputs
        c, ys = o.args
        run = P.start([41], [x])
        # Unbraid(c, x, j) is Delay(p, x, k − 1 − j), taken in the parent and seen from c
        for j in range(k):
            direct = unbraid(c, inp(0), j, k)
            translated = delay(S, inp(0), const(k - 1 - j))
            self.assertEqual(run.seen(direct, c, 10), run.seen(translated, c, 10))
        # Braid(c, y0 … yk−1) is, at the instant t, Up(c, yj) for j = (t + 1) mod k
        braided = run.seen(o, S, 41)
        ups = [run.seen(up(c, y), S, 41) for y in ys]
        self.assertEqual(braided, [ups[(t + 1) % k][t] for t in range(41)])

    def test_sampling_rate_seen(self):
        # « La règle de l'entrelacement » : the sampling rate seen by C is the one of the outside
        C = seq(par(CUT, CUT), par(SRC, SRC))
        self.assertEqual(Program(interleaved(1, 1, C)).run(4, [[0] * 4], sr=48000), [[0, 48000, 48000, 48000]])

    def test_frame_of_one(self):
        # with k = 1 there is no region : interleaved(n, m, C) is C
        self.assertEqual(Program(interleaved(1, 1, ONE_POLE)).outputs, Program(ONE_POLE).outputs)

    def test_refused(self):
        with self.assertRaises(ValueError):
            arity(interleaved(2, 1, par(WIRE, WIRE, WIRE)))
        with self.assertRaises(ValueError):
            arity(interleaved(1, 1, par(ADD, WIRE)))


RAMP_TIMES = seq(par(WIRE, RAMP), MUL)  # its input times the ramp of the region


class ClockRules(unittest.TestCase):
    """clocked-signals.md, « Les règles d'horloge »"""

    def test_three_sorts(self):
        h, x = inp(0), inp(1)
        c = derive(S, h)
        self.assertIs(clock(const(1)), ROOT)
        self.assertIs(clock(slider("u")), ROOT)
        self.assertIs(clock(COUNT), ROOT)
        self.assertIs(clock(x), S)
        self.assertIs(clock(op("+", x, const(1))), S)  # without memory : the deepest
        self.assertIs(clock(op("+", mem(c, x), slider("u"))), c)
        self.assertIs(clock(mem(c, const(1))), c)  # with a clock : the one it carries
        self.assertIs(clock(up(c, mem(c, x))), S)  # an exit : the parent
        self.assertIs(clock(up(c, const(1))), S)

    def test_incompatible(self):
        c1, c2 = derive(S, inp(0)), derive(S, inp(1))
        with self.assertRaises(ClockError):
            clock(op("+", mem(c1, inp(2)), mem(c2, inp(2))))
        with self.assertRaises(ClockError):
            clock(mem(c1, mem(c2, inp(2))))  # not visible from c1
        with self.assertRaises(ClockError):
            clock(up(c1, mem(c2, inp(2))))

    def test_nothing_counts_time_on_the_root(self):
        with self.assertRaises(ClockError):
            clock(mem(ROOT, const(1)))
        with self.assertRaises(ClockError):
            up(ROOT, const(1))

    def test_cadence_must_be_visible_from_the_parent(self):
        # (clk) : ⊢ r : a with p ≤ a
        c = derive(S, inp(0))
        bad = derive(S, mem(c, inp(1)))  # a cadence of S written on a region of S
        with self.assertRaises(ClockError):
            clock(mem(bad, inp(1)))

    def test_unbraid_reads_the_parent(self):
        c = derive(S, inp(0))
        with self.assertRaises(ClockError):
            clock(unbraid(c, mem(c, inp(1)), 0, 2))


class Values(unittest.TestCase):
    """clocked-signals.md, « Règles de valeur » and « Le domaine d'horizon »"""

    def test_zero_before_the_first_instant(self):
        # the exit of a region is worth 0 while its clock has not started
        self.assertEqual(Program(ondemand(num(1))).run(5, [[0, 0, 1, 0, 0]]), [[0, 0, 1, 1, 1]])
        self.assertEqual(Program(apply(upsampling(num(1)), num(3))).run(3), [[1, 1, 1]])  # a subdivision always starts

    def test_horizon_checks(self):
        # a counter y(n) = n + 1 written in the region
        h = some(50)
        out = Program(ondemand(RAMP)).run(50, [h])[0]
        self.assertTrue(all(0 <= out[t] <= 1 + t for t in range(50)))  # no more than t + 1 demands
        out = Program(apply(upsampling(RAMP), num(4))).run(20)[0]
        self.assertEqual(out, [4 + 4 * t for t in range(20)])  # the slope is multiplied by 4


class Laws(unittest.TestCase):
    """clocked-signals.md, « Lois » : c = p · r"""

    N = 60

    def setUp(self):
        self.h = [0, 0, 1] + some(self.N - 3, seed=3)  # a clock that does not start at once
        self.x, self.z = reals(self.N, 4), reals(self.N, 5)
        self.run_ = Run(blocks=[self.N], inputs=[self.h, self.x, self.z, some(self.N, seed=6), some(self.N, 0, 3, seed=7)])
        self.hs, self.xs, self.zs, self.h2, self.ds = inp(0), inp(1), inp(2), inp(3), inp(4)

    def same(self, a, b, c=S, n=None):
        self.assertEqual(self.run_.seen(a, c, n or self.N), self.run_.seen(b, c, n or self.N))

    def differ(self, a, b, c=S, n=None):
        self.assertNotEqual(self.run_.seen(a, c, n or self.N), self.run_.seen(b, c, n or self.N))

    def instants(self, c):
        return self.run_.fait(c, self.N - 1)

    def test_subdivision(self):
        # if c is a subdivision and y a signal of an ancestor of p, Up(c, y) = y
        for r in (const(1 + 1), const(3), op("+", self.h2, const(1))):
            self.same(up(derive(S, r), self.xs), self.xs)
        self.differ(up(derive(S, self.hs), self.xs), self.xs)  # not for a selection

    def test_selection(self):
        # if r ≤ 1, Up(c, y) seen from c is worth y ; in particular Mem(c, Up(c, y)) = Mem(c, y)
        c = derive(S, self.hs)
        y = op("+", mem(c, self.xs), self.zs)
        n = self.instants(c)
        self.same(up(c, y), y, c, n)
        self.same(mem(c, up(c, y)), mem(c, y), c, n)
        c3 = derive(S, const(3))  # not for a subdivision
        y3 = RAMP_SIGNAL(c3)
        self.differ(up(c3, y3), y3, c3)

    def test_distribution(self):
        # Up(c, ⋆(y1, y2)) = ⋆(Up(c, y1), Up(c, y2)), if r(0) ≥ 1 or ⋆(0, 0) = 0
        c = derive(S, self.hs)
        y1, y2 = mem(c, self.xs), op("+", self.zs, const(1))
        self.assertEqual(self.h[0], 0)  # the clock does not start at once
        self.same(up(c, op("*", y1, y2)), op("*", up(c, y1), up(c, y2)))
        self.same(up(c, op("+", y1, y2)), op("+", up(c, y1), up(c, y2)))
        eq = lambda a, b: op("==", a, b)  # ==(0, 0) = 1 : the two members differ before the first instant
        self.differ(up(c, eq(y1, y1)), eq(up(c, y1), up(c, y1)))
        c2 = derive(S, const(2))  # r(0) ≥ 1
        w1 = mem(c2, self.xs)
        self.same(up(c2, eq(w1, w1)), eq(up(c2, w1), up(c2, w1)))

    def test_delays(self):
        # Delay(c, Delay(c, x, d1), d2) = Delay(c, x, d1 + d2), for a constant inner delay d1
        c = derive(S, self.hs)
        n = self.instants(c)
        x = op("+", self.xs, mem(c, self.zs))
        for d1 in (0, 1, 3):
            self.same(delay(c, delay(c, x, const(d1)), self.ds), delay(c, x, op("+", const(d1), self.ds)), c, n)
        self.differ(delay(c, delay(c, x, self.ds), const(2)), delay(c, x, op("+", self.ds, const(2))), c, n)

    def test_delay_seen_from_a_selection(self):
        # if r ≤ 1 and x is visible from c, Mem(p, Up(c, x)) seen from c is worth Mem(c, x)
        c = derive(S, self.hs)
        n = self.instants(c)
        for x in (self.xs, op("*", self.xs, mem(c, self.zs))):
            self.same(mem(S, up(c, x)), mem(c, x), c, n)

    def test_composition(self):
        # (p · h1) · h0 has the same instants as p · (h1 × Up(p · h1, h0))
        h1 = self.hs
        c1 = derive(S, h1)
        h0 = op("<", mem(c1, self.xs), const(0.3))  # a cadence written on the intermediate clock
        c10 = derive(c1, h0)
        flat = derive(S, op("*", h1, up(c1, h0)))
        n = self.instants(flat)
        self.assertEqual(n, self.run_.fait(c10, self.instants(c1) - 1))
        self.assertGreater(n, 3)
        self.assertEqual([self.run_.lift(c10, S, i) for i in range(n)], [self.run_.pi(flat, i) for i in range(n)])
        # if h0 is visible from p, this cadence is h1 × h0
        c10 = derive(c1, self.h2)
        flat = derive(S, op("*", h1, self.h2))
        n = self.instants(flat)
        self.assertEqual([self.run_.lift(c10, S, i) for i in range(n)], [self.run_.pi(flat, i) for i in range(n)])
        # two successive exits reduce to a single one, when no signal lives on the intermediate clock
        y = lambda c: op("+", mem(c, self.zs), self.xs)
        self.same(up(c1, up(c10, y(c10))), up(flat, y(flat)))

    def test_fusion(self):
        # ondemand(P)(h) : ondemand(Q)(h) = ondemand(P : Q)(h) ; false for an upsampling
        Pc, Qc = ONE_POLE, RAMP_TIMES
        h, x = self.h, self.x
        two = seq(par(split(WIRE, par(WIRE, WIRE)), WIRE), par(WIRE, ondemand(Pc)), ondemand(Qc))  # the same demand
        one = ondemand(seq(Pc, Qc))
        self.assertEqual(Program(two).run(self.N, [h, x]), Program(one).run(self.N, [h, x]))
        two = seq(par(split(WIRE, par(WIRE, WIRE)), WIRE), par(WIRE, ondemand(Pc)), ondemand(Pc))
        self.assertEqual(Program(two).run(self.N, [h, x]), Program(ondemand(seq(Pc, Pc))).run(self.N, [h, x]))
        up2 = seq(apply(upsampling(Pc), num(2)), apply(upsampling(Pc), num(2)))
        up1 = apply(upsampling(seq(Pc, Pc)), num(2))
        self.assertNotEqual(Program(up2).run(self.N, [x]), Program(up1).run(self.N, [x]))


class Examples(unittest.TestCase):
    """clocked-signals.md, « Exemples »"""

    def test_sample_and_hold(self):
        # ondemand(_) gives Up(c, x)
        P = Program(ondemand(WIRE))
        c = derive(S, inp(0))
        self.assertEqual(bare(P.outputs), bare((up(c, inp(1)),)))
        self.assertEqual(P.run(6, [[0, 1, 0, 0, 1, 0], [1, 2, 3, 4, 5, 6]]), [[0, 2, 2, 2, 5, 5]])

    def test_undersampled_noise(self):
        # the noise is a group of clock c, of definition Mem(c, Proj(0, V)) * 1103515245 + 12345
        P = Program(ondemand(seq(NOISE, apply(MUL, WIRE, num(4.65e-10)))))
        h = [1 if t % 5 == 0 else 0 for t in range(20)]
        state, expected = 0, []
        for t in range(20):
            if h[t]:
                state = (state * 1103515245 + 12345 + 2**31) % 2**32 - 2**31
            expected.append(state * 4.65e-10)
        self.assertEqual(P.run(20, [h])[0], expected)
        (o,) = P.outputs
        self.assertIs(clock(o.args[1]), o.args[0])

    def test_nested_ondemand(self):
        # ondemand(ondemand(C)) : a single clock S · (h1 × h0) would give the same
        h1, h0 = some(40, seed=8), some(40, seed=9)
        nested = Program(ondemand(ondemand(RAMP))).run(40, [h1, h0])
        flat = Program(apply(ondemand(RAMP), MUL)).run(40, [h1, h0])
        self.assertEqual(nested, flat)

    def test_recursion_through_the_boundary(self):
        # process(h) = y letrec { 'y = ondemand(+(1))(h, y); } : if (h) { iRec0 = iRec0 + 1; }
        P = Program(rec(seq(route(2, (1, 0)), ondemand(apply(ADD, num(1)))), WIRE))
        h = some(30, seed=10)
        counts, n = [], 0
        for v in h:
            n += v
            counts.append(n)
        self.assertEqual(P.run(30, [h]), [counts])

    def test_upsampling_and_filter(self):
        # upsampling(+ ~ *(0.5)) : for (j < N) { fRec0[0] = input + 0.5 * fRec0[1]; } output = fRec0[0]
        N, x = 3, reals(20)
        state, expected = 0, []
        for v in x:
            for _ in range(N):
                state = v + 0.5 * state
            expected.append(state)
        self.assertEqual(Program(apply(upsampling(ONE_POLE), num(N))).run(20, [x]), [expected])

    def test_constant(self):
        # ondemand(1) : 0 until the first demand, then 1
        self.assertEqual(Program(ondemand(num(1))).run(6, [[0, 0, 0, 1, 0, 1]]), [[0, 0, 0, 1, 1, 1]])

    def test_switch(self):
        # « Aiguillage » : par(i, m, ondemand(Ci)(s == i)) followed by a selector
        s = [0, 0, 1, 2, 1, 1, 0, 2, 2, 0]
        circuits = [RAMP, seq(RAMP, apply(MUL, WIRE, num(10))), seq(RAMP, apply(MUL, WIRE, num(100)))]
        p = S
        ys = [up(derive(p, op("==", inp(0), const(i))), Propagation()(C, derive(p, op("==", inp(0), const(i))), SR)[0])
              for i, C in enumerate(circuits)]  # fmt: skip
        o = op("select2", op("==", inp(0), const(2)), op("select2", op("==", inp(0), const(1)), ys[0], ys[1]), ys[2])
        run = Run(blocks=[10], inputs=[s])
        # each circuit keeps its state, frozen when it is not chosen
        self.assertEqual(run.seen(o, S, 10), [1, 2, 10, 100, 20, 30, 3, 200, 300, 4])



def cone(signals):
    """Every signal the signals depend on, through the clocks and the definitions of the groups"""
    seen, work = [], list(signals)
    while work:
        x = work.pop()
        if isinstance(x, tuple):
            work.extend(x)
        elif isinstance(x, Node) and x not in seen:
            seen.append(x)
            work.extend(x.args)
            if x.tag == "proj":
                work.extend(clocked._GROUPS[x.args[1]])
    return [x for x in seen if x.tag not in ("derive", "root", "group")]


def exits(signals):
    """The exits that the signals read, in the order of the cone"""
    return [x for x in cone(signals) if x.tag == "up"]


class Zones(unittest.TestCase):
    """« Les zones de calcul » : each region has its own clock, the clock of its occurrence.

    Two regions of the same parent and of the same cadence have the same instants, and two
    clocks : a computation is made in the place that its clock names. A path of immediate
    dependencies cannot leave a clock and come back to it in the same instant : the rank of
    every signal is 0, and the zone of a signal is its clock."""

    ACC = rec(ADD, WIRE)  # + ~ _ : the sum of its input

    def between(self, middle):
        """ondemand(RAMP)(h) : middle : ondemand(ACC)(h)"""
        both = route(1, (0, 0))  # h, for the two regions
        first = seq(par(ondemand(RAMP), WIRE), par(middle, WIRE), route(2, (1, 0)))
        return Program(seq(both, first, ondemand(self.ACC)))

    def no_detour(self, P):
        """every signal of P has the rank 0 in its own clock, and in each of its ancestors : no
        path leaves a clock and comes back to it in the same instant (a signal of the parent
        read after an exit has the rank 1 in that clock, but is not in it)"""
        ranks = set()
        for x in cone(P.outputs):
            for c in ancestors(clock(x)):
                if c is not S and c is not ROOT:
                    ranks.add(rank(x, c))
        self.assertTrue(ranks <= {0}, ranks)

    def test_one_zone(self):
        # ondemand(+(1)~_)(h) * x : R is in the zone of c, the product in the zone of S
        P = Program(seq(par(ondemand(RAMP), WIRE), MUL))
        (out,) = P.outputs
        (u,) = exits([out])
        c = u.args[0]
        self.assertEqual(bare([c]), bare([derive(S, inp(0))]))
        self.assertEqual(zone(u.args[1]), ((c, 0),))
        self.assertEqual(zone(out), ())
        self.no_detour(P)

    def test_two_regions_of_one_cadence(self):
        # ondemand(A)(h) : (+ ~ *(0.5)) : ondemand(B)(h) : two regions, two clocks of the same
        # instants. The filter is between them, there is no detour : two zones, two clocks.
        P = self.between(ONE_POLE)
        (out,) = P.outputs
        (u,) = exits([out.args[1]])
        c1, c2 = u.args[0], out.args[0]
        self.assertIsNot(c1, c2)
        self.assertEqual(bare([c1]), bare([c2]))  # same parent, same cadence
        self.no_detour(P)
        self.assertEqual(zone(u.args[1]), ((c1, 0),))
        self.assertEqual(zone(out.args[1]), ((c2, 0),))
        # the values of the code of the section : two blocks, the filter between them
        h = some(40, seed=5)
        va = vf = vb = u_ = v_ = 0
        expected = []
        for demand in h:
            if demand:
                va += 1
                u_ = va
            vf = u_ + 0.5 * vf
            if demand:
                vb += vf
                v_ = vb
            expected.append(v_)
        self.assertEqual(P.run(40, [h]), [expected])

    def test_same_application_is_one_computation(self):
        # the same region applied twice to the same inputs : one occurrence, one clock, one
        # computation, as Faust shares any expression
        D = ondemand(RAMP)
        P = Program(seq(route(1, (0, 0)), par(D, D)))
        self.assertIs(P.outputs[0], P.outputs[1])
        # two regions applied to the same inputs : two clocks, two computations
        P = Program(seq(route(1, (0, 0)), par(ondemand(RAMP), ondemand(seq(RAMP, WIRE)))))
        self.assertIsNot(P.outputs[0].args[0], P.outputs[1].args[0])

    def test_exit_read_back(self):
        # ondemand(A)(h) : ondemand(B)(h) : B reads the exit of A from another clock. No exit
        # is read from its own clock or from a descendant : that would need the inputs of a
        # region to depend on its exit in the same instant. unexit has nothing to rewrite.
        P = self.between(WIRE)
        self.no_detour(P)
        self.assertEqual(len(exits(unexit(P.outputs))), len(exits(P.outputs)))  # (it renames the groups)
        Q = Program(seq(apply(upsampling(RAMP), num(2)), apply(upsampling(self.ACC), num(2))))
        self.no_detour(Q)
        # two successive loops : A gives 2, 4, 6, 8 ; B adds each one twice
        self.assertEqual(Q.run(4), [[4, 12, 24, 40]])

    def test_signal_of_two_regions(self):
        # upsampling(ramp)(2) : (+ ~ *(0.5)) : upsampling(+(ramp) : + ~ _)(2) : each region has
        # its ramp, on its own clock. The values are those that one ramp would give : the two
        # clocks have the same instants.
        body = seq(par(WIRE, RAMP), ADD, self.ACC)
        P = Program(seq(apply(upsampling(RAMP), num(2)), ONE_POLE, apply(upsampling(body), num(2))))
        self.no_detour(P)
        ramps = [x for x in cone(P.outputs) if x.tag == "proj" and clock(x) is not S]
        self.assertEqual(len({clock(x) for x in ramps}), 2)
        a = f = acc = 0
        expected = []
        for t in range(8):
            values = []
            for _ in range(2):
                a += 1
                values.append(a)
            f = a + 0.5 * f
            for r in values:
                acc += f + r
            expected.append(acc)
        self.assertEqual(P.run(8), [expected])

    def test_nested(self):
        # ondemand(ondemand(A)(h2) : B)(h) : the inner region is a zone in the zone of c
        inner = seq(par(ondemand(RAMP)), self.ACC)
        P = Program(ondemand(inner))
        (out,) = P.outputs
        b = out.args[1]
        c = out.args[0]
        (u,) = exits([b])
        c2 = u.args[0]
        self.assertIs(parent(c2), c)
        self.assertEqual(zone(b), ((c, 0),))
        self.assertEqual(zone(u.args[1]), ((c2, 0), (c, 0)))
        self.no_detour(P)


class ImpulseTestWrappers(unittest.TestCase):
    """The wrappers of tests/impulse-tests/Make.od, on a small program.

    T has an audio input, a state, a delay, a table, and reads the sampling rate.
    """

    N = 64

    def setUp(self):
        rate = seq(SRC, apply(prim("/"), WIRE, num(44100)))  # 1 at 44100 Hz
        phase = rec(seq(apply(ADD, num(1)), apply(prim("%"), WIRE, num(8))), WIRE)
        self.T = seq(
            split(WIRE, par(ONE_POLE, apply(DELAY, WIRE, num(3)))),
            ADD,
            apply(MUL, WIRE, rate),
            apply(ADD, WIRE, seq(phase, rdtable(8, RAMP))),
        )
        self.impulse = [1.0] + [0.0] * (2 * self.N)

    def reference(self, sr=44100, x=None, n=None):
        return Program(self.T).run(n or self.N, [x or self.impulse], sr=sr)[0]

    def test_twin(self):
        # two copies in two ondemand, same inputs, outputs added : the response of T
        D = ondemand(self.T)
        always, never = [1] * self.N, [0] * self.N
        P = Program(seq(route(3, (0, 1, 2, 1)), par(D, D), ADD))  # the demand of each copy, and x for both
        self.assertEqual(P.run(self.N, [always, self.impulse, never])[0], self.reference())

    def test_one(self):
        # ondemand(T)(1) : the signals of T
        self.assertEqual(Program(apply(ondemand(self.T), num(1))).outputs, Program(self.T).outputs)

    def held(self, values):
        return [v for v in values[: self.N // 2] for _ in (0, 1)]

    def test_half(self):
        # ondemand(T)((1-_)~_) : each value held for two samples
        clk = rec(apply(SUB, num(1), WIRE), WIRE)  # 1, 0, 1, 0, …
        P = Program(apply(ondemand(self.T), clk))
        self.assertEqual(P.run(self.N, [self.impulse])[0], self.held(self.reference()))

    def test_down(self):
        # downsampling(T)(2) at twice the rate : T sees the rate of its reference
        P = Program(apply(downsampling(self.T), num(2)))
        self.assertEqual(P.run(self.N, [self.impulse], sr=88200)[0], self.held(self.reference(44100)))
        self.assertNotEqual(P.run(self.N, [self.impulse], sr=44100)[0], self.held(self.reference(44100)))

    def test_up(self):
        # upsampling(T)(2) : T alone at twice the rate, its inputs held twice as long, the second sample out of two
        P = Program(apply(upsampling(self.T), num(2)))
        double = self.reference(88200, [1.0, 1.0] + [0.0] * (2 * self.N), 2 * self.N)
        self.assertEqual(P.run(self.N, [self.impulse])[0], double[1::2])

    def test_updown(self):
        # upsampling(downsampling(T)(2))(2) : the response of T
        P = Program(apply(upsampling(apply(downsampling(self.T), num(2))), num(2)))
        self.assertEqual(P.run(self.N, [self.impulse])[0], self.reference())


if __name__ == "__main__":
    unittest.main()
