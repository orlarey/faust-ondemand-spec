---
title: The Clock Calculus of Faust
subtitle: A synthesis of clocks.md (v52) and clocked-signals.md (v70)
author: Yann Orlarey
date: 28 November 2026
document-style: article-a4
language: en
---

::: toc+
- **Purpose** — what the calculus is for, and where its full specification is.
- **Why clocks** — from one time to several.
- **Clocks** — a parent and a cadence.
  - **The construction p · r** — the cadence 1 is neutral.
  - **The root clock** — the clock that is its own parent.
  - **From one clock to another** — instants done, current instant, lift.
  - **Selection and subdivision** — the two remarkable cadences.
  - **The steps of a program** — the tables, then the blocks.
  - **The tree of clocks** — ancestors and compatibility.
- **Signals on clocks** — a signal has a clock.
  - **View and exit** — the two ways to cross from one clock to another.
  - **The cadence is a signal** — and the equality of clocks.
- **Semantics** — the usual equations, indexed by a clock.
- **Propagation** — how clocks are born.
  - **The rule of the region** — ondemand, upsampling, downsampling.
  - **A delay in each region** — one program, three regions.
- **Tables** — a construction that receives circuits.
- **Frames** — the primitive interleaved, for block processing.
- **Clock rules** — on which clock a result is.
- **Values and laws** — what an exit is worth, and what can be rewritten.
- **Examples** — six short programs.
- **In the compiler** — the clock in the algebraic signature, and the state of the prototype.
  - **Computation zones** — where each computation is executed: the scheduling, one zone per clock, the rank as a check.
  - **Vector mode** — one loop per zone, and the crossing from a zone to its parent by cadence.
- **Decisions** — taken, pending.
:::

# Purpose

This note summarizes the clock calculus designed for the new implementation of `ondemand`, `upsampling` and `downsampling` in the Faust compiler, with a fourth primitive, `interleaved`, for processing by frames. It is a synthesis: the complete specification, with its justifications and all its worked examples, is in two documents written in French.

| Document | Content |
| :--- | :--- |
| `clocks.md` (v52) | time only: clocks are built on the integers, without signals |
| `clocked-signals.md` (v70) | signals on these clocks: semantics, propagation, tables, frames, clock rules, laws |
| `interpreter/` | a reference interpreter that applies the equations of both, and replays their tables, laws and examples |

The aim of the specification is to be simple and regular, and to propose the right abstractions. Its guiding idea fits in one sentence: **there is no global time**. The semantics of Faust keeps its form; its bracket only receives an index, the clock from which one looks.

Three marks are used below: **[D]** for a decision taken, **[P]** for a proposal still to be validated, and code written in `this font` for what belongs to the language or to the compiler.

# Why clocks

In monorate Faust, time raises no question: every audio computation is done at every sample. A signal has one value per sample, and instant t of a signal is instant t of all the others.

With `ondemand`, `upsampling` and `downsampling` this is no longer true. A computation may be done only at some samples, when it is demanded, or several times during the same sample. One needs a way to say at which instants a computation is done: this is the role of a **clock**.

A clock is a **time frame**. Inside a frame, time stays as simple as in monorate Faust: a sequence of instants numbered by the integers, where computations start at instant 0. But each frame has its own time, and instant 5 of one has a priori nothing to do with instant 5 of another. What is new is that there are several frames, and that one must be able to go from one to another.

Frames are nested. The body of an `ondemand` has its own frame, placed in the frame of the surrounding program, itself possibly placed in another one. Frames form a hierarchy in which each one has a parent, and at its root a single frame on which all the others are built.

# Clocks

A clock is given by two things: the frame it is placed in, its parent, and the number of its instants that take place during each instant of that parent, its cadence.

::: definition [Clock]
The instants of a **clock** are numbered by integers, as the time of Faust is. It starts at instant 0: its instants 0, 1, 2… are those where it runs, its negative instants are those before its start, where nothing happens. If it has finitely many instants, its time stops at the last one. **[D]**

Every clock c has:

- a **parent**, parent(c), which is a clock;
- a **cadence**, cadence(c), which gives a non-negative integer at each instant of its parent: cadence(c)(t) is the number of instants of c that take place during instant t of parent(c). It is 0 at the negative instants of the parent.
:::

Two clocks are equal when they have the same parent and the same cadence. (In the signals, the clock of a region also carries its occurrence: see below.)

## The construction p · r

A clock is built from a clock p and a cadence r on p; the result is written p · r. A number N written in place of a cadence, as in **S** · 4, denotes the cadence that is worth N at each instant where the parent runs, and 0 before its start.

**[D] The cadence 1 is neutral.** A clock of cadence 1 would have exactly one instant during each instant of its parent: it would not differ from it. It is not a new clock.

```math
p · 1 = p \qquad\text{for every clock } p
```

For any other cadence, p · r is the clock whose parent is p and whose cadence is r. The construction is thus normalized: a derivation of cadence 1 disappears.

## The root clock

Every clock is built on another one, so a first one is needed. For the definition to apply to it without a special case, it is made its own parent.

::: definition [Root clock]
The **root clock**, written ⊤, is the clock that is its own parent. Its cadence is therefore 1.

```math
\mathit{parent}(⊤) = ⊤ \qquad \mathit{cadence}(⊤) = 1
```

Every clock reaches ⊤ in a finite number of steps to the parent.
:::

The root clock is the only fixed point of the function parent, as the root of a file system is its own parent directory, and the only clock whose cadence is 1. Its time is not deduced from another one: it is given, and the host of the program makes it advance. The number of steps needed to reach ⊤ is the **depth** of a clock; a clock of depth m is written ⊤ · r₁ · r₂ · … · rₘ.

## From one clock to another

Let c be a clock, p its parent and r its cadence. Three notions convert the time of one into the time of the other.

Instants done
:   At the end of instant t of p, the number of instants of c that have taken place is done(t) = r(0) + r(1) + … + r(t). It is 0 before instant 0. (The French documents and the interpreter call it *fait*.)

Current instant
:   The last instant of c that has taken place at the end of t: done(t) − 1. As long as the cadence has stayed null, it is −1: the clock has not started yet. **[D]**

Lift
:   The lift π maps each instant n where c runs to the instant of its parent during which it takes place: π(n) is the least t such that done(t) > n. Lifts compose: π(c → a) goes from c up to any of its ancestors a.

An example, with a cadence that starts with 0, as the clock of an `ondemand` that has not received a demand yet:

```
instant t of the parent clock p :   0     1     2     3
cadence r(t) of the clock c     :   0     0     1     2
done(t)                         :   0     0     1     3
current instant of c            :  −1    −1     0     2
instants n of the clock c       :               0     1  2
lift π(n)                       :               2     3  3
```

## Selection and subdivision

Selection
:   The cadence is never more than 1. There are never two instants during the same instant of the parent. This is the clock of an `ondemand` or of a `downsampling`.

Subdivision
:   The cadence is at least 1 at each instant where the parent runs. Something happens during each of them. This is the clock of an `upsampling`.

## The steps of a program

The instants where the root clock runs are the **steps** of the program: first one step per table to fill, then one step per block. **[D]** Take a program with two tables, T₁ of L₁ values and T₂ of L₂ values, then blocks of sizes B₀, B₁, B₂… given by the successive calls of `compute`:

```
step t of the root clock :   0     1     2      3      4     …
what is computed         :   T₁    T₂    block  block  block
cadence of T₁            :   L₁    0     0      0      0     …
cadence of T₂            :   0     L₂    0      0      0     …
cadence of S             :   0     0     B₀     B₁     B₂    …
```

These three clocks of depth 1 are the **base frames**: the clock of each table, and the clock of the samples, written **S**. Blocks are not a separate clock: they are instants of the root clock, that **S** cuts into samples. **[D]**

Under each base frame, **regions** are built by the same construction p · r: they are the clocks created by `ondemand`, `upsampling` and `downsampling`. Nothing distinguishes initialization from execution: a region is built in the same way under the clock of a table and under the clock of the samples.

## The tree of clocks

The **ancestors** of a clock c are c, its parent, and so on up to ⊤. One writes c ≤ a when a is an ancestor of c: c is built on a. **[D]** For this order the root clock is the greatest element, and the clocks form a tree.

```mermaid
flowchart TD
  R["⊤<br>the root clock<br>one step per table, then one per block"]
  T1["T₁<br>the instants of a table"]
  T2["T₂<br>the instants of another table"]
  S["S<br>the samples of each block"]
  A["S · h<br>an ondemand"]
  B["S · 4<br>an upsampling"]
  C["S · h · 2<br>an upsampling in the ondemand"]
  R --> T1
  R --> T2
  R --> S
  S --> A
  S --> B
  A --> C
```

Two clocks are **compatible** when one is an ancestor of the other; they then have a deepest one. Otherwise they are **incompatible**, as **S** · h and **S** · 4 above: what is computed on one and on the other can only meet after going up to a common ancestor. Compatibility is kinship, not coincidence in time.

**[D] There is no least element.** Two incompatible clocks have nothing below both of them: a computation whose arguments are on incompatible clocks can be placed on no clock, and the clock rules refuse it. A clock p · 0 is an ordinary clock, which never runs.

# Signals on clocks

::: definition [Signal]
A **signal** of clock c is a function that gives a real value at each instant of c.
:::

- A constant is a signal of the root clock.
- A slider is a signal of the root clock: one value per step. During the steps of the tables it is worth its default value. **[D]**
- An audio input is a signal of **S**: one value per sample.

**[D]** No operation that counts time is written on the root clock. `process` is translated in the frame of the samples, each table generator in the frame of its table.

## View and exit

There are exactly two ways to cross from one clock to another.

::: definition [View]
Let x be a signal of clock a, and c a clock of which a is an ancestor. The **view** of x from c is the signal of clock c that is worth, at instant n, the value of x at instant π(c → a)(n).
:::

The view is a mere composition: it requires no operation in the program. A constant seen from anywhere is always worth the same; a slider seen from **S** keeps the value of its block; an audio input seen from an `ondemand` takes the value it has at the samples where the demand is made; seen from an `upsampling` by N, it keeps its value during N instants. **[D]** No value is inserted: an input seen from an `upsampling` is repeated, not padded with zeros.

In the other direction there is no function: during one instant of the parent, a clock may have several instants, or none. Bringing a signal out requires choosing a value.

::: definition [Exit]
Let c be a clock other than the root clock, p its parent, and y a signal visible from c. The **exit** `Up(c, y)` is the signal of clock p that is worth, at instant t of p, the value of y at the current instant of c. As long as c has not started, it is worth 0.
:::

For a selection, the exit holds the value between two instants of the region. For a subdivision, it gives the last value of each group: the result of the iterations done during the instant of the parent. **[D]** An exit is never written with the cadence 1: a region of cadence 1 is not a region.

## The cadence is a signal

A cadence gives a non-negative integer at each instant of the parent, and 0 before instant 0: it is exactly an integer signal of the parent clock. A signal has a clock, and a clock has a signal as its cadence.

- The cadence is computed by the program: a constant, a control, an audio input, the output of another region.
- It may depend on the region it commands, through a delay: a region can decide its next demand.
- It is transformed like any signal: a transformation that rewrites signals rewrites clocks too.

**[D] Occurrence and equality.** A clock derived by a region also carries its **occurrence**: the place it is the clock of, the application of that region to its inputs under the current clock; it is written k ·ₒ r. Two clocks are equal when they have the same parent, the same cadence signal and the same occurrence. Two regions of the same parent and cadence thus have the same instants, but two clocks: each computes its signals in its own place. The same region applied twice to the same inputs is one occurrence, one computation, as any Faust expression. The occurrence changes no value, since the instants of a clock depend only on its parent and its cadence. The cadence signal is compared by identity of trees after normal form. This is a decidable approximation: two cadences of the same value but of different trees give two clocks, which have the same instants. Only a simplification is missed.

# Semantics

The bracket receives an index: ⟦s⟧ indexed by c is the signal s **seen from the clock c**, and its argument is an instant of c. The usual semantics is the case where c is the clock of the samples.

```math
⟦s⟧_c(n) = 0 \qquad \text{for } n < 0
```

```math
⟦v⟧_c(n) = v \qquad ⟦⋆(x, y)⟧_c(n) = ⋆(⟦x⟧_c(n),\ ⟦y⟧_c(n)) \qquad \text{for } n ≥ 0
```

A delay counts in the clock it carries; `Mem(c, x)` is `Delay(c, x, 1)`.

```math
⟦\mathsf{Delay}(c, x, d)⟧_c(n) = ⟦x⟧_c(n - ⟦d⟧_c(n))
```

The view and the exit are the only two new rules, and the only places where the index of the bracket changes.

```math
⟦s⟧_c(n) = ⟦s⟧_a(π(c → a)(n))
```

```math
⟦\mathsf{Up}(p · r, y)⟧_p(t) = ⟦y⟧_{p · r}(\mathit{done}(t) - 1)
\qquad\text{with}\qquad
\mathit{done}(t) = ⟦r⟧_p(0) + … + ⟦r⟧_p(t)
```

**Seeing then delaying is not delaying then seeing.** A delay of clock c, looked at from a deeper frame, stays computed in c. The clock of the argument says where it is defined; the clock of the delay says where one counts.

# Propagation

Clocks are not inferred afterwards: they are born during the **propagation**, the translation of a Faust circuit into signals. The propagation carries a **current clock** k and gives it to everything that counts time.

```math
⟦C⟧_k(x_1, x_2, …) = (y_1, y_2, …)
```

`process` is propagated with the clock of the samples. The circuits that do not count time ignore the current clock, the compositions hand it unchanged to their branches, and the circuits that count time receive it:

```math
⟦@⟧_k(x, d) = (\mathsf{Delay}(k, x, d)) \qquad ⟦'⟧_k(x) = (\mathsf{Mem}(k, x))
```

The recursive composition writes its feedback loop with the current clock: for A ~ B, the loop is closed by `Mem(k, W)`, where W is the recursive group created.

## The rule of the region

| Primitive | Cadence | Nature | Sampling rate seen inside |
| :--- | :--- | :--- | :--- |
| `ondemand(C)(h)` | int(h), the demand h being in [0, 1] | selection | SR |
| `downsampling(C)(N)` | 1 one instant out of N, 0 otherwise | selection | SR / N |
| `upsampling(C)(N)` | N | subdivision | N · SR |

The first input signal gives the cadence, and the body is propagated with the current clock extended by that cadence.

```math
⟦\mathsf{region}(C)⟧_k(r, x_1, x_2, …) = (\mathsf{Up}(k · r, y_1), \mathsf{Up}(k · r, y_2), …)
\quad\text{where}\quad (y_1, y_2, …) = ⟦C⟧_{k · r}(x_1, x_2, …)
```

Three things happen: the cadence forms the new clock k · r; the body is propagated with it, so that all its delays receive it; each output is brought back on k by an exit. The other inputs pass as they are: they are on an ancestor clock, hence visible. If the cadence is the constant 1 there is neither a new clock nor an exit, and the body is propagated as if it were not in a region.

- **[D]** N is a constant signal; only the demand h of an `ondemand` varies.
- **[D]** A region of the language is a selection or a subdivision. A mixed cadence, sometimes null and sometimes above 1, is written by nesting, a selection in a subdivision: `upsampling(ondemand(C)(j < x))(N)`.
- **[D]** The output of a region is always a signal of the clock where the region is written. Two neighbouring regions never read each other directly.

## A delay in each region

The same program, `1@2`, in the three regions. Outside any region it is worth 0, 0, then 1. In a region of clock c, y is `Delay(c, 1, 2)` and the output is `Up(c, y)`.

In an `ondemand`:

```
sample           t :  0  1  2  3  4  5  6  7  8  9
demand           h :  0  0  1  0  0  1  1  0  1  0
done(t)            :  0  0  1  1  1  2  3  3  4  4
instants of c    n :        0        1  2     3
y seen from c      :        0        0  1     1
Up(c, y)           :  0  0  0  0  0  0  1  1  1  1
```

In an `upsampling` by 3:

```
sample           t :  0        1        2
instants of c    n :  0  1  2  3  4  5  6  7  8
y seen from c      :  0  0  1  1  1  1  1  1  1
done(t)            :  3        6        9
Up(c, y)           :  1        1        1
```

For a delay d written in the region, the output becomes 1 at sample d outside any region, at the demand number d + 1 in an `ondemand`, at sample ⌊d / N⌋ in an `upsampling` by N, and at sample d × N in a `downsampling` by N. In an `upsampling`, a delay shorter than the factor is invisible from outside.

# Tables

Filling a table of size L is computing a signal on a base frame that has L instants, all during one step of the root clock. Each table has its own frame: each generator starts from its own instant 0, and a table that reads another one needs it to be complete.

**[D] A table is a construction that receives circuits**, its size L and its generator G, as `ondemand` receives its body. `rdtable(L, G)` gives a circuit with one input, the reading index; `rwtable(L, G)` a circuit with three inputs, the writing index, the written value and the reading index. Four operations share the roles:

| Operation | Role | Clock |
| :--- | :--- | :--- |
| `Gen(T, g)` | the exit that collects: all the L values of the generator | the root clock |
| `ROTbl(L, gen)` | the read-only table | the root clock, carries none |
| `WRTbl(k, L, gen, w, x)` | the read-write table, a memory that starts from `gen` | the current clock k |
| `RDTbl(tbl, i)` | indexing, an operation without memory | the deepest of its arguments |

```math
⟦\mathsf{rdtable}(L, G)⟧_k(i) = (\mathsf{RDTbl}(\mathsf{ROTbl}(L, \mathsf{Gen}(T, g)),\ i))
\quad\text{where}\quad (g) = ⟦G⟧_T(), \quad T = ⊤ · τ(L, G)
```

```math
⟦\mathsf{rwtable}(L, G)⟧_k(w, x, i) = (\mathsf{RDTbl}(\mathsf{WRTbl}(k, L, \mathsf{Gen}(T, g), w, x),\ i))
```

- The generator is always translated under the clock of the table, which derives from the root clock whatever the current clock: a table read in an `ondemand` is computed outside the region.
- The state of a read-write table belongs to the context where it is written: two identical `rwtable` under two current clocks are two tables. **[D]**
- **[D]** A generator captures only signals of the root clock: constants, sliders, tables. This is the only clock error a user can make, as in `process(x) = rdtable(16, x, index)`.
- **[D]** Initialization is one object: all the tables of the program, ordered once by their dependencies, each one given a step after those of the tables it reads.

**[D] The sampling rate seen by a generator is the one of the region where the table is written**, although its content is computed outside every region: the clock says when the content is computed, the sampling rate what SR is worth where the expression is written. A table gives access to the first instants of a signal, absolutely, where a delay gives access to instants past relative to the present; that signal is a signal of the region and follows its rate. Tabulating a computation, as `ba.tabulate` does, then does not change the program: a one-pole lowpass of cutoff 1000 Hz in `upsampling(…)(2)` has the same samples whether its coefficient is computed or read in a table, while a generator seeing the rate of the run would move its cutoff to about 2000 Hz. A read-only table has one copy per rate seen, a read-write table one per occurrence.

# Frames

`interleaved(n, m, C)` is for processing by frames, and spectral processing in particular: a version of C that works on interleaved signals (the keyword was `framed` before December 8; `interleave` is taken by `routes.lib`). **[D]** It turns a circuit C with k·n inputs and k·m outputs into a circuit with n inputs and m outputs, each of which carries k interleaved signals. The size k is deduced from the arities of C. C runs once every k instants, when a frame is complete, hence a latency of k − 1 instants. With n = m = 1 and k = 4:

| instant | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| input | x0 | x1 | x2 | x3 | x4 | x5 | x6 | x7 |
| C receives | | | | x0 x1 x2 x3 | | | | x4 x5 x6 x7 |
| output | 0 | 0 | 0 | a0 | b0 | c0 | d0 | a1 |

The clock of C is c = p · r, where p is the current clock and r the **frame cadence**: 1 at the last instant of each frame, 0 otherwise. Two operations work at the boundary of the region.

```math
⟦\mathsf{Unbraid}(c, x, j, k)⟧_c(q) = ⟦x⟧_p(k·q + j)
```

```math
⟦\mathsf{Braid}(c, y_0, …, y_{k-1})⟧_p(t) = ⟦y_j⟧_c(\mathit{done}(t) - 1) \qquad\text{with}\qquad j = (t + 1) \bmod k
```

`Unbraid` is the input that unbraids a frame, the only explicit input of the calculus; `Braid` is the exit that unrolls the results one by one. Neither adds a concept: `Unbraid(c, x, j, k)` is the delay `Delay(p, x, k−1−j)` seen from c, and `Braid` is the exit `Up(c, yⱼ)` for j = (t + 1) mod k. This equivalence is a definition and a means of verification, not a way to compile: it costs k per sample, where two frame buffers cost a constant. That is the reason to make it a primitive. **[D]** The sampling rate seen by C is that of the outside, and the keyword is `interleaved` because `routes.lib` already defines `ro.interleave`.

# Clock rules

A clock rule says on which clock the result of an operation is, and under which conditions its arguments are visible there. There are three sorts of operations.

| Sort | Operations | Clock of the result |
| :--- | :--- | :--- |
| without memory | arithmetic, `select2`, `RDTbl`, `ROTbl` | the deepest of those of the arguments |
| with a clock | `Mem`, `Delay`, `Prefix`, `Fir`, `Iir`, `Irm`, `Waveform`, `WRTbl`, a foreign function without argument, `Unbraid` | the clock c that the operation carries |
| exit | `Up`, `Gen`, `Braid` | the parent of the clock c that the operation carries |

**[D] An operation carries a clock when that clock does not follow from its arguments.** A constant delayed in an `ondemand` is on the clock of the region, not on the root clock of the constant; and the same circuit used under two clocks gives two computations:

```faust
ramp = +(1) ~ _;
process = ramp, ondemand(ramp);   // two distinct ramps
```

Two judgements: ⊢ s : c reads "s is a signal of clock c", and ⊢ c ok reads "c is a well-formed clock".

```inference (clk)
⊢ p \ ok; ⊢ r : a; p ≤ a; r ∈ ℕ
---
⊢ p · r \ ok
```

```inference (op)
⊢ s1 : c1; ⊢ s2 : c2; …; compat(c1, c2, …); c = c1 ⊓ c2 ⊓ …
---
⊢ ⋆(s1, s2, …) : c
```

```inference (mem)
⊢ c \ ok; ⊢ s1 : c1; ⊢ s2 : c2; c ≤ c1; c ≤ c2; c ≠ ⊤
---
⊢ Delay(c, s1, s2) : c
```

```inference (up)
⊢ c \ ok; ⊢ y : a; c ≤ a; c ≠ ⊤
---
⊢ Up(c, y) : parent(c)
```

The axioms give the root clock to constants, sliders and the cadences of the base frames, and **S** to the inputs of `process`. The projections of a recursive group share one clock, the deepest of those of its definitions; a group itself carries no clock, the `Mem` that closes its loop does. **[D]**

- **The rules verify, they do not infer.** Once the propagation has succeeded, their visibility conditions cannot fail any more: under the current clock k, every signal read has an ancestor of k as its clock. This is an invariant that each transformation must preserve; its verification is a certification obligation. **[D]**
- **The cadence must be a non-negative integer**, and a selection or a subdivision for a region of the language. If the proof fails, certification fails: there is no fallback, since a cadence corrected silently would change the number of executions of a region. **[D]**
- **The demand of an `ondemand` is a signal in [0, 1], integer or real.** The compiler checks that interval, which must hold for all time, and converts a real demand to an integer itself: a button is written as it is. **[D]** The toggle `(1-_)~_` is proved: since `b5d30e19f`, the interval of an integer `Iir` whose definition holds at every sample keeps its bound.

# Values and laws

For the value attributes (nature, booleanity, interval), `Up(p · r, y)` has those of y, **united with 0** unless the cadence is at least 1 at the first instant: 0 is what the exit is worth as long as its clock has not started. A value brought out of an `ondemand` therefore has 0 in its interval. There is no exit with an explicit initial value. **[D]** For the temporality attributes, the exit consults y and r.

**[P]** In the horizon domain, where the interval of a signal is an affine form of time, each form is written in the time of the clock of its signal; only the view and the exit convert it. The view divides slopes by the cadence, the exit multiplies them. These rules are proposed and remain to be checked against the implementation.

With c = p · r, the calculus has these laws.

| Law | Statement |
| :--- | :--- |
| Subdivision | if c is a subdivision and y a signal of an ancestor of p, `Up(c, y)` = y |
| Selection | if r ≤ 1, `Up(c, y)` seen from c is worth y; in particular `Mem(c, Up(c, y))` = `Mem(c, y)` |
| Distribution | `Up(c, ⋆(y₁, y₂))` = ⋆(`Up(c, y₁)`, `Up(c, y₂)`), provided r(0) ≥ 1 or ⋆(0, 0) = 0 |
| Delays | `Delay(c, Delay(c, x, d₁), d₂)` = `Delay(c, x, d₁ + d₂)`, on the same clock and for a constant d₁ |
| Delay seen from a selection | if r ≤ 1, `Mem(p, Up(c, x))` seen from c is worth `Mem(c, x)` |
| Composition | (p · h₁) · h₀ has the same instants as p · (h₁ × `Up(p · h₁, h₀)`) |
| Null cadence | if r is the cadence 0, every exit `Up(c, y)` is worth 0 |

The fusion `ondemand(P)(h) : ondemand(Q)(h)` = `ondemand(P:Q)(h)` follows from the law of selection and from the equality of clocks. It is false for an `upsampling`.

# Examples

Here c = **S** · h. The codes are those that the rules designate.

Sample and hold
:   `ondemand(_)` gives `Up(c, x)`.

```c
if (h) { fUp0 = input1[i]; }
output0[i] = fUp0;
```

Undersampled noise
:   `ba.beat(100) : ondemand(no.noise)`. The noise is a recursive group of clock c: it advances only at the demands.

Nested ondemand
:   `ondemand(ondemand(C))` with two demands h₁ and h₀. No signal lives on the intermediate clock: by the law of composition the two exits reduce to one, on the single clock **S** · (h₁ × h₀).

Recursion through the boundary
:   `process(h) = y letrec { 'y = ondemand(+(1))(h, y); };` The definition of the group is `Up(c, Mem(S, y) + 1)`. By the law of the delay seen from a selection, the state goes into the region.

```c
if (h) { iRec0 = iRec0 + 1; }
```

Upsampling and filter
:   `upsampling(+ ~ *(0.5))` with c = **S** · N. The input keeps its value during the N instants; the output is the value after the N iterations.

```c
for (int j = 0; j < N; j++) {
    fRec0[0] = input1[i] + 0.5f * fRec0[1];
    fRec0[1] = fRec0[0];
}
output0[i] = fRec0[0];
```

Switch
:   `switch(C₀, …, Cₘ₋₁)`, a primitive to come, runs only the circuit number s at each instant, each circuit keeping its state. The calculus expresses it without adding anything: each circuit is in a selection of cadence (s = i), as `par(i, m, ondemand(Cᵢ)(s == i))` followed by a selector.

# In the compiler

**[D] The clock is part of the algebraic signature.** The signal tree is the initial algebra of the signature `FaustAlgebra<T>`. If the tree carried a clock that the signature ignored, a transformation going through `Delay(x, d)` would rebuild a delay without its clock. A clock is a fixed structure whose cadences are values of `T`:

```cpp
template <typename T> struct Clock {
    Clock<T> parent() const;
    T        cadence() const;
    bool     isRoot() const;
};

virtual T Delay(const Clock<T>& clk, const T& x, const T& d) const = 0;
virtual T Up(const Clock<T>& clk, const T& y) const = 0;
```

In the signal tree the two constructors of clocks are nodes, and the operations that carry a clock have it as their first argument.

```adt
Clock ::= Root
        | Derive(Clock, Sig, Occ)
```

Each algebra receives the clock with its cadences already interpreted in its own domain: the tree algebra rebuilds the clock term, the interval algebra gets the intervals of the cadences, the nature algebra does nothing with them. The identity of a clock exists only at the level of trees.

## Computation zones

The clock rules say on which clock a signal is computed. The computations are then put in **zones**: a zone is a set of computations of one clock that the code executes in one piece, at each instant of that clock. It is the body of an `if` for a selection, of a `for` for a subdivision. The compiler already puts computations in three zones, the initialisation, the block and the loop over the samples; derived clocks add zones nested in that loop. The scheduling has four steps.

1. **Place.** Each signal goes in a zone of its clock. Zones are nested as clocks are.
2. **Link.** In a zone, the dependencies are the immediate dependencies between its signals; a delayed read is not one. Seen from the zone that contains it, a zone counts for a single node: it depends on its cadence and on the signals of the parent it reads, and an exit `Up(c, y)` read by the parent depends on it.
3. **Order.** Each zone is sorted alone, topologically.
4. **Emit.** The code of a zone follows that order; at the node of a child zone, its block is emitted.

**One zone per clock.** The clock of a region is the clock of its occurrence. A path of immediate dependencies therefore cannot leave a clock and come back to it in the same instant: the inputs of the region, or the signals its body captures, would have to depend on its own exit without a delay, a circular term, and Faust puts a delay in every loop. Each clock has one zone, and the zone of a signal is its clock. In `ondemand(A)(h) : (+ ~ *(0.5)) : ondemand(B)(h)`, A and B have the same instants and two clocks, c₁ = **S** ·₁ h and c₂ = **S** ·₂ h; the filter, an operation of the parent, runs at each sample between their two zones:

```cpp
for (int i = 0; i < count; i++) {
    h = …;
    if (h) { a = …; u = a; }           // the zone of c1
    f = u + 0.5 * f1;                   // the filter, in the zone of S
    if (h) { b = … f …; v = b; }       // the zone of c2
    output0[i] = v;
    f1 = f;
}
```

The same expression written in both regions gives two signals, each with its state: two instances of a component. Their values are those one signal would have.

The **rank** of a signal in a clock c, the largest number of exits of c crossed by a path of immediate dependencies that leads to it, is found by rules, one for each kind of signal:

| Signal | Rank in c |
| :--- | :--- |
| constant, slider, input | 0 |
| operation without memory | the largest rank of its arguments |
| exit `Up(c, y)` | rank of y, plus 1 |
| exit `Up(d, y)` of another clock | the largest of the ranks of y and of d |
| operation with a clock d | the largest of the rank of d and of the ranks of the arguments read at the current instant |
| `Proj(i, W)` | the rank of its definition |
| clock p · r | the largest of the ranks of p and of r |

With clocks of occurrence it is 0 for every signal of c and of its descendants. It is no longer a datum of the scheduling but a check: a non-zero rank in its own clock is a defect of the compiler.

**What the occurrence removed.** With clocks identified by their parent and cadence only, two regions of the same cadence had one clock, and the same expression written in both was one signal needed in two places. The places had then to be separated again: ranks, several zones for one clock, two successive loops for one `upsampling`, a signal carried from one to the other, and two refused cases. All of it came from a clock that did not say the place.

Each clock has its own count of instants, and its delay lines advance at the end of its instant. A line belongs to the clock of the operation that reads the past, not to the clock of the delayed signal. An exit costs one variable, which keeps the last value computed.

## Vector mode

The vector mode splits the computation into several loops that each run over the whole block and communicate through buffers. A loop runs over the instants of one clock, so it lies within one zone; the zones, convex with clocks of occurrence, are a hierarchy in the sense of `HIERARCHY-SPEC.md` (DirectedGraph), and within each zone the super-node partition and the loop fusion of `LOOPMERGING.md` (loop-splitting) apply as today. Crossing from a zone to its parent depends on the cadence:

- **constant cadence N** (`upsampling`): separate loops over N·count instants; a view reads index j ÷ N, an exit takes index N·t + N − 1;
- **periodic cadence** (`downsampling`): loops over about count ÷ N instants, with strides of N; a phase φ kept from block to block gives the first instant o = (N − φ) mod N and their number k;
- **variable cadence** (`ondemand`): **[D]** by default the *nested* form, the region under an `if` in a loop of its parent, correct in every case and mandatory when a recursion crosses the boundary; the *compacted* form, where the parent collects the instants of the region (π and done) and the region runs over them without a test, is an optimisation for heavy regions.

In the prototype, the vector emitter (`-ls`) writes its loops without conditions; the nested form is realised for now by the scalar emission of the whole program, and the regions enter `-ls` in the order where they need no condition: `upsampling`, `downsampling`, the demand at block rate and the compacted form (done, the last one under `-ls-compact`). **[D]**

A demand at block rate, from a button or a checkbox, is the first case to optimise: the region runs at all the instants of a block or at none, the test leaves the loop, a disabled module costs nothing and an enabled one runs in full loops. It is the case of a modular synthesiser, where many modules are present and few are used.

**State of the prototype.** The prototype is in the repository `orlarey/faust-ondemand`, branch `ondemand-master-dev`, on top of `master-dev` `b5d30e19f` (where `master-dev-certification-9` is merged); the branch `ondemand-prototype`, on top of `master-dev-certification-7`, keeps the history from before the rebase.

| Step | Content | State |
| :--- | :--- | :--- |
| A | the reference interpreter, which replays the documents | done |
| B1–B4 | clocks as trees; `Mem`, `Delay`, `Prefix`, `Fir`, `Iir`, `Irm`, `Waveform` and `WRTbl` carry their clock | done: emitted code identical for programs without region |
| B5 | current clock in the propagation, the exit `Up`, the rule of the region for `ondemand` | done: the propagated trees are those of the interpreter |
| C | clock rules checked by the compiler after the propagation and after the normal form, and on request after each pass | done: every program of the corpus, wrapped in an `ondemand`, keeps its clocks through the normal form |
| D | a cadence simplified to 1 makes no region; the obligation (clk), read on the type of the cadence in the normal form | done: a comparison is proved, a real signal or an unbounded integer is refused |
| E | scalar code of an `ondemand` (`-lang ocpp`): zones, guards, exits, delay lines per clock | done: the corpus wrapped in regions gives its reference responses |
| F1 | `interleaved`: `Unbraid` and `Braid` as operations of the signature, each with a buffer of the frame in the code | done: six programs give the samples of their model; the cost per sample does not depend on the size of the frame |
| F2 | `upsampling` and `downsampling`: the sampling rate seen, a loop for a subdivision, blocks really nested, a state that advances at each iteration | done: the corpus wrapped in the three regions made for them gives its responses |
| G | clocks of occurrence: the clock of a region names its place, the application of the region to its inputs | done: same values in the interpreter and on the corpus; the rank is 0 everywhere; the carrying and the two refusals are removed |
| H1 | the vector mode of `upsampling`: the loop-split emitter (`-ls`) runs a loop over the instants of one clock, F·count per block; a signal of an enclosing clock is read at i ÷ (F/M), an exit at K·i + K − 1; a recursion through a region and the other regions go through the scalar emission | done: nine twins identical bit for bit to the scalar emission; the wrapped corpus `up` gives its 103 responses under `-vec`, 79 programs through `-ls` |
| H2 | the vector mode of `downsampling`: a phase per clock gives the first instant o and the number k of the instants of the region in the block; its instant j is the instant o + j·N of the parent; the exit reads (i − o) ÷ N, and before o the value kept from the block before; the two regions nest in any order | done: the wrapped corpus `down` gives its 103 responses under `-vec`, 80 through `-ls`, and `updown` its 104, 81 through `-ls`; six more twins identical bit for bit to the scalar emission |
| H3 | the vector mode of an `ondemand` whose demand changes at the rate of the block: the region receives k = h ? n : 0 instants, the test out of the loops; its exit keeps its value while it does not run | done: the wrapped corpus `twin` (two demands read from checkboxes) gives its 104 responses under `-vec`, 81 through `-ls`; 16 modules under ondemand cost 2.8 ns per sample all off, 23.2 with two on, against 161 when the 16 are computed |
| H4 | the compacted form of an `ondemand` of a demand of the samples, under `-ls-compact`: a scan of the demand finds the instants of the region, `idx[k] = i; k += (h != 0); done[i] = k`; the region runs over its k instants; by default, the nested form, the scalar emission, as the rule **[D]** says | done: the wrapped corpus `half` (a demand alternating at each sample) gives its 103 responses under `-vec -ls-compact`, 80 through the compacted form; the compacted form never beats the nested one in the measures made, `-ls` being already slower than the scalar emission on their bodies |
| then | `interleaved` in `-ls`; a measured criterion for the compacted form; the other backends | to do |

Checked on the wrapped corpus, the clock rules found three defects of one kind: a transformation that rewrote one occurrence of a clock and left another as it was, so that an operation was no longer on the clock of its region. The identity of a clock is an identity of trees, and its cadence is a signal that every transformation rewrites; hence the rule that the clock of a node built by a transformation is the image, by that transformation, of the clock of the node it comes from.

In the prototype a table generator stays on the clock of the samples, as today; the clock proper to a table is not introduced yet. A foreign function without argument does not carry its clock yet.

# Decisions

Taken, in the order of this note:

- A clock has a parent and a cadence; the root clock is its own parent. The cadence 1 is neutral: p · 1 = p.
- A clock that has not started is at instant −1. The steps of the root clock are the tables, then the blocks.
- The clocks form a tree with ⊤ as its greatest element and no least element.
- Constants and sliders are signals of the root clock; no operation that counts time is written there.
- A signal of an ancestor clock is visible without any operation; only the exit is written. The exit gives the last value computed by the region, and 0 as long as the region has computed nothing.
- An input seen from an `upsampling` keeps its value: no zero is inserted.
- The cadence is a signal. A clock derived by a region carries its occurrence. Two clocks are equal when their parents, their cadence trees after normal form, and their occurrences are identical.
- Clocks are born at the propagation, which carries a current clock. Two rules change it: that of the region and that of the table.
- An operation carries a clock when that clock does not follow from its arguments.
- A table is a construction that receives circuits; its generator is always on a clock derived from the root clock, and captures only signals of the root clock.
- `interleaved(n, m, C)` is a primitive, with its two boundary operations `Unbraid` and `Braid`.
- A cadence that is not proved to be a non-negative integer fails certification, without fallback.
- The clock is an operand of the algebraic signature, as a fixed structure `Clock<T>`.

Pending:

- the rules of the horizon domain, proposed, to be validated against the implementation;
- the vectorization of regions, one loop per clock: done for `upsampling`, `downsampling`, the demand at block rate and the compacted form (an option); `interleaved` and a criterion for the compacted form remain;
- the primitive `switch`, defined by translation for now;
- the size of the code of the body of a `interleaved` when the frame grows, and a spectral example with overlapping frames.

Decided since: two recursions that read each other through the exit of a region (`Up`, `Braid`) are not merged into one group by the normal form, since they are on two clocks; `normalizeRecGroups` takes the exits as boundaries. Outside the regions, two nested recursions form one.
