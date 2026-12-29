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
The first version of Cairn was designed like an actual scientific experiment, and most of the features included in the language could be turned off (ablation) to test different configurations.

- TODO: explain each ablation

The text to execution flow roughly goes through the following steps:

- an agent write the program text
- the text is parsed into an AST, and for each definition of the AST the normalized hash is calculated, which allow to verify only the parts of a program that actually changed
- the AST is then encoded in SMT-LIB2 format and submitted to Z3 for verification
- should anything fail, counterexamples are replayed in Z3 and a JSON diagnostic is emitted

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

