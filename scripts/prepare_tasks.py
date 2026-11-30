#!/usr/bin/env python3
"""Split input file into per-task markdown files.

Usage:
    python scripts/prepare_tasks.py <input_file> [output_dir]

Lines beginning with '# TASK-<номер_задачи> <название_задачи>' start a new task
section. Content of each section is saved as '<output_dir>/TASK-<номер_задачи>.md'.
"""

import re
import sys
from pathlib import Path

TASK_RE = re.compile(r"^#\s*(TASK-\d+)\.?\s+(.*)$")


def main() -> int:
    if len(sys.argv) < 2:
        print("Usage: python scripts/prepare_tasks.py <input_file> [output_dir]", file=sys.stderr)
        return 1

    input_file = Path(sys.argv[1])
    output_dir = Path(sys.argv[2]) if len(sys.argv) > 2 else Path("tmp")

    if not input_file.is_file():
        print(f"Input file not found: {input_file}", file=sys.stderr)
        return 1

    output_dir.mkdir(parents=True, exist_ok=True)

    sections = []  # list of (task_id, title, lines)
    current = None

    with input_file.open("r", encoding="utf-8") as f:
        for line in f:
            m = TASK_RE.match(line.strip())
            if m:
                if current is not None:
                    sections.append(current)
                current = (m.group(1), m.group(2).strip(), [])
            elif current is not None:
                current[2].append(line)
            else:
                # Content before the first TASK marker: ignore
                pass

    if current is not None:
        sections.append(current)

    if not sections:
        print("No TASK sections found in input file", file=sys.stderr)
        return 1

    for task_id, title, lines in sections:
        out_path = output_dir / f"{task_id}.md"
        header = f"# {task_id} {title}\n" if title else f"# {task_id}\n"
        body = "".join(lines).strip()
        content = header + ("\n" + body if body else "")
        out_path.write_text(content, encoding="utf-8")
        print(f"Saved: {out_path}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
