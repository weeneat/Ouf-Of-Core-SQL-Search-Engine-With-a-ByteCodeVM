# Project workflow

Read DESIGN.md and PROGRESS.md before changing code. Implement one coherent, tested milestone per request, aiming for roughly 70–80 handwritten lines per commit. Stop after that commit. Update the ledger with a reproduction command, observed result, next milestone and résumé wording grounded in evidence.

When the user says `explain`, cover all code so far, building on the previous walkthrough. Trace a concrete input line by line, explain design choices and alternatives, and ask a reasoning question. Save each walkthrough as a new numbered Markdown file in the local explanations/ directory. Preserve earlier entries.

When the user's entire message is `perf` (ignoring surrounding whitespace), analyze the current project code. Use Python's `dis` module to show the actual interpreter bytecode, identify the Python version, and connect instructions to the source. Explain runtime and memory costs in terms of the input size, including work done inside built-ins. Measure representative operations with reproducible inputs and repeated trials, report units and variability, and distinguish observations from inferred costs. Include the tests' bytecode and identify which timings cover engine operations. Save each report as a new numbered walkthrough in explanations/.
