"""FIFO queue runner. The card never idles (§6 rule 3).

Owner: Hamim. Week 0.

Polls queue/ for YAML configs, executes them oldest-first (with p0_/p1_/p2_ filename
prefixes outranking arrival time), appends the result to runs/results.csv via
src.registry, and moves the config to queue/done/ (success) or queue/failed/ (error,
with the error message written alongside). A failing run is logged and skipped, never
raised past the loop -- that is exactly what must not stop the queue.

Nobody books GPU hours on a calendar. You drop a config and walk away.
"""

import shutil
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

import yaml  # noqa: E402

from src import registry  # noqa: E402

QUEUE_DIR = REPO_ROOT / "queue"
PRIORITY_PREFIXES = ("p0_", "p1_", "p2_")


def _priority_key(path):
    for rank, prefix in enumerate(PRIORITY_PREFIXES):
        if path.name.startswith(prefix):
            return (rank, path.stat().st_mtime)
    return (len(PRIORITY_PREFIXES), path.stat().st_mtime)


def _next_config(queue_dir):
    configs = [p for p in Path(queue_dir).glob("*.yaml") if p.is_file()]
    if not configs:
        return None
    return sorted(configs, key=_priority_key)[0]


def process_one(queue_dir, executor, *, results_path=None):
    """Run the next queued config. Returns {"status": "empty" | "ok" | "failed", ...}."""
    queue_dir = Path(queue_dir)
    config_path = _next_config(queue_dir)
    if config_path is None:
        return {"status": "empty"}

    done_dir = queue_dir / "done"
    failed_dir = queue_dir / "failed"
    done_dir.mkdir(exist_ok=True)
    failed_dir.mkdir(exist_ok=True)

    config = yaml.safe_load(config_path.read_text())

    try:
        record = executor(config)
        append_kwargs = {"results_path": results_path} if results_path is not None else {}
        registry.append(record, **append_kwargs)
    except Exception as exc:
        (failed_dir / (config_path.stem + ".error.txt")).write_text(str(exc))
        shutil.move(str(config_path), str(failed_dir / config_path.name))
        return {"status": "failed", "config": config_path.name, "error": str(exc)}

    shutil.move(str(config_path), str(done_dir / config_path.name))
    return {"status": "ok", "config": config_path.name, "record": record}


def main(queue_dir=QUEUE_DIR, executor=None, once=False, results_path=None):
    if executor is None:
        # Contract: src.train.run_from_config(config: dict) -> dict, returning every
        # registry.COLUMNS entry except timestamp/git_sha (registry.append fills those in).
        from src.train import run_from_config as executor

    while True:
        result = process_one(queue_dir, executor, results_path=results_path)
        if once or result["status"] == "empty":
            return result


if __name__ == "__main__":
    main()
