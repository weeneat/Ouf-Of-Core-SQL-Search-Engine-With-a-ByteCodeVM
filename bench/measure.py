"""Time three matched single-threaded workloads on Linux."""
import platform
import random
from pathlib import Path
from statistics import median
from timeit import Timer


def measure(workload, *, current, practical=None, ideal, scope=None, setup="pass",
            number=10_000, batch=1, groups=1, trials=9):
    """Each statement performs batch operations; setup runs before each group."""
    statements = {"current": current, "practical": practical, "ideal": ideal}
    if practical is None:
        del statements["practical"]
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
    if practical is None:
        # Nearest-rank first quartile, the third fastest of nine full trials.
        med["practical"] = sorted(samples["current"])[(trials - 1) // 4]
        print(f"practical estimate (observed Q1): {med['practical']:.2f} ns/op")
    print(f"Practical / ideal throughput: {100 * med['ideal'] / med['practical']:.1f}%")
    print(f"Current / practical throughput: {100 * med['practical'] / med['current']:.1f}%")


if __name__ == "__main__":
    from argparse import ArgumentParser

    parser = ArgumentParser(description="Time trusted Python snippets like timeit.")
    parser.add_argument("workload")
    parser.add_argument("setup")
    parser.add_argument("current")
    parser.add_argument("ideal")
    parser.add_argument("-n", "--number", type=int, default=1000)
    parser.add_argument("-g", "--groups", type=int, default=1)
    args = parser.parse_args()
    if min(args.number, args.groups) < 1:
        parser.error("number and groups must be positive")
    measure(args.workload, setup=args.setup, current=args.current,
            ideal=args.ideal, number=args.number, groups=args.groups)
