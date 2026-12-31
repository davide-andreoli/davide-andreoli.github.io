+++
title = "Agent-First Programming Languages: What I Learned by Building Cairn"
description = "A hands-on experiment in designing and building a programming language for AI coding agents, exploring its trade-offs against established languages such as Python and Dafny."
date = 2026-12-28
draft = true
[taxonomies]
tags = ["ai engineering"]
+++

On December 17, Anthropic made the repository for [Rattle](https://github.com/anthropics/rattle) public. Five days later, Anomaly.co, the company behind OpenCode released [Blood](https://github.com/anomalyco/blood).

These new projects both raise an interesting question: what should programming languages look like in a world where AI agents write an increasing share of the code?

I started building Cairn in early November, driven by a similar question. Rather than trying to build a replacement for existing general-purpose languages, I wanted to explore whether programming language design could be optimized for the way coding agents generate, inspect, validate, and repair code.

Cairn's main objective and its reason to be created was simply to be an experimentation tool, and in this article it will be treated as such. You won't find detailed explanations on how the language works or how to write a Cairn program, but I will mention the features that are important to the experiment.

N.B.: despite working in Data & AI, many of the things discussed below are outside my area of expertise, feel free to reach out if there are any imprecisions. Agents have been used both for the design and the coding phase.

## What agent-first actually means

Definizione operativa, perché ora ha senso (context window, loop di compilazione/errore, feedback strutturato), principi condivisi (es. grammatica ambigua ridotta, diagnostiche deterministiche, separazione tra intent e sintassi), validazione formale, etc

## What do existing languages get right, and where do they fall short?

## Building Cairn: from premise to v2

The first version of Cairn stems from a few simple ideas:

- the language should be clear and explicit, concepts should be expressed only in one way and no unintended behaviors should be allowed
- errors should be structured, informative and machine readable
- the language should make formal verification easier
- the syntax itself does not matter, but it should always be possible to produce a deterministic and human readable view from the code

With this in mind the design for v1 gradually took a more definite shape and Cairn became a strict functional programming language where each function must define its contract, covering preconditions, results and eventual recursion.

A function contract can support, amongst others, the following constructs:

- `requires P`: precondition, which is proven at every call site, and only assumed within the function body. For example, a function might require one of its argument to be > 0.
- `ensures Q`: postcondition, which is proven against the function body and assumed by callers. For example, a function might ensure that its return value is > 0.
- `decreases m1, m2, …`: termination measure, to be included when the function is recursive.
- `assert P`: local proof obligation inside the function. For example, one function can assert that a variable is > 0 at a certain point inside its body
- `assume P`: unproven assumption

The text to execution flow roughly goes through the following steps:

- an agent write the program text
- the text is parsed into an AST, and for each definition of the AST the normalized hash is calculated and cached, which allow to verify only the parts of a program that actually changed
- the AST is then encoded in SMT-LIB2 format and submitted to Z3 for verification
- should anything fail, counterexamples are replayed in the interpreter and a JSON diagnostic is emitted

The first version of Cairn was designed like an actual scientific experiment, and most of the features included in the language could be turned off (ablation) to test different configurations.
Specifically, the following ablations where provided:

- `--no-cex`: counterexamples are not provided
- `--errors`: errors are unstructured
- `--no-cache`: the AST is not cached
- `--strict`: no assume can be used
- `--lenient`: function contracts are optional

- TODO: verify the exact value for each ablation

Here is a sample greater common denominator program written in Cairn v1.

```
fn gcd(a: Int, b: Int) -> Int
  requires a >= 0 && b >= 0
  ensures result >= 0
  decreases b
{
  if b == 0 { a } else { gcd(b, a % b) }
}
```

The second version of Cairn kept most things from v1 but was designed to reduce the experimentation to only one variant and stress one aspect, that in v1 went a bit under the radar: human readability is not a goal, but token efficiency might be, which lead the design to maximize this aspect while sacrificing syntax calrity.

```
gcd(a, b) = (a, b) |> until (b == 0) step
  step(a, b) = (b, a % b)
  pre a >= 0 && b >= 0
  post r >= 0
  ~ b
```

## Evaluation & failure modes

Come è stato testato Cairn (task, metriche, etc), comparison con Python e Dafny (a stesso modello è stato chiesto di generare lo stesso programma in Cairn, Python, Dafny, il programma è stato testato su hidden tests, si itera con gli errori del linguaggio fino a che non si sistema o non si raggiunge un budget di tokens).

## Conclusion & takeaways

Cosa tenere, cosa non rifare, e quando ha senso progettare un DSL/linguaggio per agenti vs. migliorare harness e tooling attorno a linguaggi esistenti.

---

## Who writes the proof?

On 17 December Anthropic published Rattle: a Rust-like systems language in which functions carry `requires`/`ensures` contracts, and the model that writes the code also writes the proof that the code satisfies those contracts, in a new proof assistant called AnTT. Verification reaches all the way down to the x86 bytes of the executable. The README puts it in one sentence: formal verification is a critical technology for enabling the correct and secure development of software when LLMs write most code.

I agree with the premise. It is the same one I started from months ago with Cairn, a proof-of-concept *agent-first* programming language: designed not to be written by humans, but by AI agents, with two stated goals — cost fewer tokens than Python, and be safer, in the sense that what a program guarantees is checked by a machine, not hoped for by a test.

The idea that convinced me from the start is this: the code itself may well be incomprehensible to a human, as long as it produces a deterministic verification that a human can read. The agent writes, a checker that does not trust the agent accepts or rejects, and the human reads the specification and the verdict, not the ten thousand lines. Rattle says almost the same thing: you can trust a program without reading its proofs.

Where we diverge is a single question: who writes the proof?

### V1: a real language, and the numbers that closed it

The first version of Cairn got away from me. It started as a minimal, measurable PoC and became a near-complete language: articulated syntax, a mix of Rust and Dafny without much originality, mandatory contracts on every function, verification delegated to Z3. Around it, an enormous evaluation apparatus.

We measured it properly. Forty evaluation tasks, eight conditions — Cairn, Python, Dafny, and five ablations — five repetitions: 1,600 runs, with a pre-registered freeze. The results:

- Pass rate: Cairn 52%, Python 67%, Dafny 36%.
- Mean tokens per run: Cairn 93,261, Python 69,415.
- On the hardest tasks (tier T3): Cairn 22%, Python 58%.
- 69 syntax failures and 85 of 200 runs over the token budget, against Python's 13.
- And the worst number: on 18 of 40 tasks verification was *vacuous* — no postcondition obligations were generated for non-integer parameters, so the checker said "ok" without having checked anything substantive.

The lesson is not that verification is useless. The ablations show that the mechanism that worked was the agent → checker → fix loop with clear, structured JSON errors. What cost more than it returned was everything else: rigid canonical syntax, always-mandatory contracts, and Z3 occasionally answering `unknown` — a verdict an agent cannot act on.

I closed V1 with a public report and went back to the drawing board. Not "let's fix a few things", but "let's learn from what we built and, if necessary, rebuild all of it".

### V2: the library writes the proof

V2 bets on the opposite of V1 — and, incidentally, on the opposite of Rattle.

A Cairn V2 program is a pipeline of *verified combinators*: `xs |> bsearch target`, `xs |> takeWhile p`, and so on. Each combinator has one fixed lemma, proved once, offline, in Lean 4, by whoever maintains the library. The agent never writes proof text: it composes combinators and, if it wants, declares a `post` — the intent, for example "if the result is `Some i`, then `xs[i] == target`". The checker instantiates and composes the stage lemmas and verifies that the `post` follows from them and is not vacuous. Proof-checking, not proof-search: no Z3 in the core, no `unknown`, a deterministic and bounded verdict, a trace that reads stage by stage.

The price is clear: if a combinator or its lemma does not exist, the program is inexpressible, and the checker says so with a structured error. The hoped-for gain is equally clear: the cost of the proof is amortized in the library instead of being paid by the agent, in tokens and iterations, program by program.

On the ten real T3 tasks, the golden programs as implemented measure 293 tokens against Python's 363 — about 81%, with verification included in the count. It is not a wide win, and six of the nine wins were by 1–6 tokens. But it is the right direction compared with the 1,130 tokens the same tasks cost in V1.

The method changed too, because 1,600 runs took far too long: at most 3 repetitions, at most 1 ablation per experiment and only after the base matrix, a hard cap of 300 evaluation runs, and success criteria fixed before starting — zero vacuous verifications, zero `unknown` results, T3 token cost at most 85% of Python, T3 pass rate at least 50% and no more than 10 points below Python, median iterations no higher than Python's.

### The V2 results

[To fill in after the experiment, Fase 8. Planned structure:]

- [Pass rate Cairn vs Python vs Dafny, by tier, with the actual repetitions]
- [Mean and median tokens, overall and by tier; comparison with the H1 gate]
- [Median iterations to a passing submission; comparison with H3]
- [Vacuous verifications and `unknown` results: expected zero by construction, to confirm on the data]
- [The single ablation and what it showed]
- [Where Cairn still loses, and whether it is a limit of the library or of the design]

[Status at the time of this draft: Fase 3 merged on 18 December — core combinators, Lean proofs, proof-checker, and a working `cairn check`. Still to come: interpreter, the full T3 library, harness, and the experiment.]

### And Rattle?

Rattle and Cairn share the thesis and split on the bet.

Rattle bets that the model will write ever larger proofs: per-function contracts, proofs in AnTT written by the agent, a design meant to scale with model intelligence. It is a general-purpose systems language, with a verified backend down to the bytes, a formal model of x86 and Linux that boots and runs GCC, Python, and Doom, and compile-speed goals on top. The trusted base is enormous and declared honestly in the README: the frontend from syntax to intermediate representation is trusted, not proved; the binary itself is not verified; the proofs stop at a model whose agreement with the hardware is tested, not proved. It is a research preview, not maintained, not security audited — and trying it takes 32 GiB of RAM and a 4–6 hour build.

Cairn bets that the proof should not be written by the agent. It is a minimal PoC that measures one thing Rattle does not measure yet: what verification costs the agent, in tokens, pass rate, and iterations, compared with simply writing Python. Rattle answers the question "how far can verification reach?". Cairn tries to answer "what does it cost, and is it worth the price?".

They are not competitors: they are opposite points in the same space. If models become good enough at writing proofs in a proof assistant, Rattle is the main road and Cairn's combinators are a convenient subset. If instead token and iteration cost remains the constraint that decides what agents actually write, amortizing proofs in the library is the right move. The measurement that would decide between the two bets — same task, same model, Rattle against Python against Cairn, tokens and pass rate — does not exist today. It is exactly the kind of number V1 taught me to ask for before believing a design, including my own.

From Rattle, meanwhile, I am stealing three things: the agent skills shipped in the repo, ready to hand to a coding agent; the separation between code, specifications, and proofs; and the lesson of the first bugs found in its parser — a verified parser can still be wrong relative to intent, because the proof checks the agreement between two artifacts, not the truth of either. That holds for parsers as it does for contracts: verification moves trust, it does not eliminate it. The work is putting it where it costs least and reads best.

---

Sources on Rattle (17–19 December 2026):

- https://smarterthanus.ai/anthropic-rattle-language-verified-code-how-to-try/
- https://aifrontierpost.com/articles/anthropic-rattle-rust-like-verified-language-dec18/
- https://www.spinny.dev/en/blog/anthropic-rattle-verified-rust-language
- https://linhgo.com/rattle-anthropic-verified-language/

Cairn repo: https://github.com/davide-andreoli/cairn [currently private — make public before publishing, or drop the link]
