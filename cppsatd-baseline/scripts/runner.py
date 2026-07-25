"""FIFO queue runner. The card never idles (§6 rule 3).

Owner: Hamim. Week 0.

Polls queue/ for YAML configs, executes them oldest-first, appends the result to
runs/results.csv via src.registry, moves the config to queue/done/ (or queue/failed/).
Filename prefixes p0_ / p1_ / p2_ set priority ahead of arrival time.

Nobody books GPU hours on a calendar. You drop a config and walk away.
"""


def main():
    raise NotImplementedError


if __name__ == "__main__":
    main()
