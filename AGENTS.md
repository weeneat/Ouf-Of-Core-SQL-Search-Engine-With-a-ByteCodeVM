# Project workflow

Read DESIGN.md and PROGRESS.md before changing code. Implement one coherent, tested milestone per request, aiming for roughly 70–80 handwritten lines per commit. Stop after that commit. Update the ledger with a reproduction command, observed result, next milestone and résumé wording grounded in evidence.

Include the Git trailer `Co-authored-by: Codex <noreply@openai.com>` once on each commit that Codex helps create.

On each project request, check recent commits, current working-tree changes (including the user's edits), and new performance reports against the résumé bullets in PROGRESS.md. Recheck after doing work, including after a `perf` run. When evidence adds, strengthens, weakens, or invalidates a claim, revise the bullets and record the supporting commit, test, or benchmark conditions. Include relevant ledger edits in the same milestone commit. If the existing bullets still fit the evidence, keep them.

When the user says `explain`, cover all code so far, building on the previous walkthrough. Trace a concrete input line by line, explain design choices and alternatives, and ask a reasoning question. Save each walkthrough as a new numbered Markdown file in the local explanations/ directory. Preserve earlier entries.

When the user's entire message is `perf` (ignoring surrounding whitespace), analyze the current project code. Use Python's `dis` module to show the actual interpreter bytecode, identify the Python version, and connect instructions to the source. Explain runtime and memory costs in terms of the input size, including work done inside built-ins. Measure representative operations with reproducible inputs and repeated trials, report units and variability, and distinguish observations from inferred costs. Include the tests' bytecode and identify which timings cover engine operations. Save each report as a new numbered walkthrough in explanations/.

Every performance analysis must compare current performance, an ideal for the measured workload on this Linux machine, and a practical target for the Python engine. Identify the hardware, Python version, input size, concurrency, and relevant cache or I/O conditions. Derive the ideal from necessary work and a measured machine limit when possible. Label an optimistic reference as a proxy and explain any work it skips. Ground practical targets in repeated measurements of an implementation with equivalent behavior, or give an explicitly qualified estimate with its assumptions.

Use the same units and workload for each comparison. Quantify how much of ideal throughput is practical and how close the current code is to that target. For latency, these percentages are `100 × ideal_time / practical_time` and `100 × practical_time / current_time`. For throughput, use `100 × practical_rate / ideal_rate` and `100 × current_rate / practical_rate`. Give variability and explain what limits the comparison. If a number cannot be supported, identify the missing measurement.
