"""Turns the timings from .github/workflows/faster-sync.yml into a table."""
import sys

NAMES = {"test": "Test network", "main": "Main network, first part"}
runs = {}
for line in open(sys.argv[1]):
    network, version, took, best, height = line.split()
    runs.setdefault(network, []).append((version, int(took), best, int(height.split("=")[1])))

print("| Blocks | Version | Run 1 | Run 2 | Per block |\n|---|---|---|---|---|")
for network, rows in runs.items():
    ends = {row[2:] for row in rows}
    assert len(ends) == 1, f"the versions ended at different blocks: {ends}"
    blocks = rows[0][3]
    average = {}
    for version in ("now", "changed"):
        times = [row[1] for row in rows if row[0] == version]
        average[version] = sum(times) / len(times)
        name = f"{NAMES[network]}, {blocks:,}" if version == "now" else ""
        print(f"| {name} | {version} | {times[0] / 1000:.0f} s | {times[1] / 1000:.0f} s | {average[version] / blocks:.3f} ms |")
    saved = average["now"] - average["changed"]
    print(f"| | **saved** | | | **{saved / blocks:.3f} ms ({100 * saved / average['now']:.0f}%)** |")
