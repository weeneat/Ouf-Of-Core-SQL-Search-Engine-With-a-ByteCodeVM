"""Time three matched single-threaded workloads on Linux."""
import platform
import random
from pathlib import Path
from statistics import median
from timeit import Timer


def measure(workload, *, current, practical, ideal, scope, setup="pass",
            number=10_000, batch=1, groups=1, trials=9):
    """Each statement performs batch operations; setup runs before each group."""
    statements = {"current": current, "practical": practical, "ideal": ideal}
    timers = {key: Timer(stmt, setup, globals=scope) for key, stmt in statements.items()}
    samples = {key: [] for key in statements}
    cpuinfo = Path("/proc/cpuinfo").read_text().splitlines()
    cpu = next((s.split(":", 1)[1].strip() for s in cpuinfo if s.startswith("model name")),
               platform.machine())
    print(workload)
    print(cpu, platform.release(), platform.python_implementation(), platform.python_version())
    print(f"1 thread; {trials} trials; {groups} groups × {number} × {batch} ops per trial")
    for timer in timers.values():
        timer.timeit(number)
    rng = random.Random(513)
    for _ in range(trials):
        order = list(timers)
        rng.shuffle(order)
        for key in order:
            elapsed = sum(timers[key].timeit(number) for _ in range(groups))
            samples[key].append(elapsed * 1e9 / (groups * number * batch))
    med = {key: median(ns) for key, ns in samples.items()}
    for key, ns in samples.items():
        print(f"{key}: {med[key]:.2f} ns/op (range {min(ns):.2f}–{max(ns):.2f})")
    print(f"Practical / ideal throughput: {100 * med['ideal'] / med['practical']:.1f}%")
    print(f"Current / practical throughput: {100 * med['practical'] / med['current']:.1f}%")
