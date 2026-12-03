#!/usr/bin/env python3
"""Send project files and a task to an OpenAI-compatible LLM; apply its JSON file changes."""

import argparse
import difflib
import json
import os
import sys
import tempfile
import time
from pathlib import Path
from urllib.request import Request, urlopen

SYSTEM_PROMPT = """Execute the provided task using the supplied files.

Return only valid JSON:

{
  "edits": [
    {"path": "file path", "oldText": "exact original text", "newText": "replacement text"}
  ],
  "newFiles": [
    {"path": "file path", "content": "file content"}
  ],
  "replaceFiles": [
    {"path": "file path", "content": "complete replacement file content"}
  ]
}

Each oldText must match exactly once.
Use replaceFiles to replace an entire existing file without repeating its original content.
Both edits and replaceFiles are restricted to allowed_edit_files.
Do not use edits and replaceFiles for the same file.
Unused operation arrays may be empty or omitted.
Only edit or create explicitly allowed files.
Use project-relative paths.
Do not wrap JSON in Markdown code fences.
Do not output text outside the JSON object.
"""


def project_path(root, name):
    if not isinstance(name, str) or not name or Path(name).is_absolute():
        raise ValueError(f"Expected a relative file path: {name!r}")
    relative = Path(name)
    if ".." in relative.parts or relative == Path("."):
        raise ValueError(f"Invalid project path: {name!r}")
    path = root / relative
    # Do not allow symlinks in project paths, including missing targets.
    for component in (path, *path.parents):
        if component == root:
            break
        if component.is_symlink():
            raise ValueError(f"Symlink not allowed: {component}")
    return path


def read_text(path):
    # Preserve line endings for exact oldText matching.
    return path.read_bytes().decode("utf-8")


def write_text(path, value):
    path.write_bytes(value.encode("utf-8"))


def string_list(config, key):
    values = config.get(key, [])
    if not isinstance(values, list) or not all(isinstance(v, str) for v in values):
        raise ValueError(f"{key} must be an array of strings")
    return values


def partial_files(config, root):
    """Map original input paths to files containing reduced source views."""
    values = config.get("partial_files", {})
    if not isinstance(values, dict):
        raise ValueError("partial_files must be an object mapping original paths to view paths")
    inputs = {project_path(root, name) for name in string_list(config, "input_files")}
    result = {}
    for name, view_name in values.items():
        original = project_path(root, name)
        view = project_path(root, view_name)
        if original not in inputs:
            raise ValueError(f"Partial file must be listed in input_files: {name}")
        if original in result:
            raise ValueError(f"Duplicate partial file: {name}")
        if original == view:
            raise ValueError(f"Partial view must be separate from original: {name}")
        if not original.is_file() or not view.is_file():
            raise ValueError(f"Original and partial view must exist: {name}, {view_name}")
        result[original] = view
    return result


def build_request(config, root, prompt):
    sections = [f"<task>\n{prompt}\n</task>"]
    views = partial_files(config, root)
    for name in string_list(config, "input_files"):
        path = project_path(root, name)
        if path in views:
            sections.append(
                f'<file path="{path.relative_to(root).as_posix()}" partial="true">\n'
                f'{read_text(views[path])}\n</file>'
            )
        else:
            sections.append(
                f'<file path="{path.relative_to(root).as_posix()}">\n{read_text(path)}\n</file>'
            )
    if views:
        sections.append(
            "Files marked partial=true are incomplete views of existing files. "
            "Omitted code already exists; do not implement or remove it. "
            "Use only edits for these files, never replaceFiles. "
            "Use exact original text from the visible, unchanged source fragments. "
            "Do not edit synthetic stubs or explanatory comments. "
            "Use the original path shown in the file tag."
        )
    sections.append(
        "<allowed_edit_files>\n"
        + "\n".join(string_list(config, "edit_files"))
        + "\n</allowed_edit_files>"
    )
    sections.append(
        "<allowed_new_files>\n"
        + "\n".join(string_list(config, "new_files"))
        + "\n</allowed_new_files>"
    )
    parameters = dict(config.get("parameters", {}))
    if parameters.get("stream", False):
        raise ValueError("Streaming is not supported; set stream to false")
    return {
        **parameters,
        "model": config["model"],
        "stream": False,
        "messages": [
            {"role": "system", "content": config.get("system_prompt", SYSTEM_PROMPT)},
            {"role": "user", "content": "\n\n".join(sections)},
        ],
    }


def call_model(config, request):
    headers = {"Content-Type": "application/json"}
    key_env = config.get("api_key_env")
    if key_env:
        headers["Authorization"] = "Bearer " + os.environ[key_env]
    req = Request(
        config["url"],
        data=json.dumps(request, ensure_ascii=False).encode("utf-8"),
        headers=headers,
        method="POST",
    )
    with urlopen(req, timeout=config.get("timeout_seconds", 3600)) as response:
        return response.read()


def plan_changes(config, root, content, snapshots=None):
    result = json.loads(content)
    if not isinstance(result, dict) or not (
        {"edits", "newFiles", "replaceFiles"} & result.keys()
    ):
        raise ValueError("Expected JSON object with edits, newFiles and/or replaceFiles")
    edits = result.get("edits", [])
    new_files = result.get("newFiles", [])
    replacements = result.get("replaceFiles", [])
    if not all(isinstance(items, list) for items in (edits, new_files, replacements)):
        raise ValueError("edits, newFiles and replaceFiles must be arrays")
    allowed_edits = {
        project_path(root, name) for name in string_list(config, "edit_files")
    }
    allowed_new = {
        project_path(root, name) for name in string_list(config, "new_files")
    }
    views = partial_files(config, root)
    visible = {path: read_text(view) for path, view in views.items()}
    originals, modified = {}, {}
    for index, edit in enumerate(edits, 1):
        path = project_path(root, edit["path"])
        if path not in allowed_edits:
            raise ValueError(f"Edit {index}: path not allowed: {path}")
        if path not in originals:
            originals[path] = read_text(path)
            if snapshots is not None and originals[path] != snapshots[path]:
                raise ValueError(f"File changed during generation: {path}")
            modified[path] = originals[path]
        old, new = edit["oldText"], edit["newText"]
        if not isinstance(old, str) or not old or not isinstance(new, str):
            raise ValueError(f"Edit {index}: invalid oldText/newText")
        count = modified[path].count(old)
        if count != 1:
            raise ValueError(f"Edit {index}: {path}: expected one match, found {count}")
        if path in visible:
            if visible[path].count(old) != 1:
                raise ValueError(f"Edit {index}: oldText must match exactly once in partial view: {path}")
            visible[path] = visible[path].replace(old, new, 1)
        modified[path] = modified[path].replace(old, new, 1)
    for index, entry in enumerate(replacements, 1):
        path = project_path(root, entry["path"])
        if path not in allowed_edits:
            raise ValueError(f"Replacement {index}: path not allowed: {path}")
        if path in views:
            raise ValueError(f"Replacement {index}: full replacement forbidden for partial file: {path}")
        if path in modified:
            raise ValueError(f"Replacement {index}: conflicting or duplicated operation: {path}")
        if not path.is_file():
            raise ValueError(f"Replacement {index}: existing file required: {path}")
        if not isinstance(entry["content"], str):
            raise ValueError(f"Replacement {index}: invalid content: {path}")
        original = read_text(path)
        if snapshots is not None and original != snapshots[path]:
            raise ValueError(f"File changed during generation: {path}")
        originals[path] = original
        modified[path] = entry["content"]
    for entry in new_files:
        path = project_path(root, entry["path"])
        if path not in allowed_new:
            raise ValueError(f"New file not allowed: {path}")
        if path.exists() or path in modified:
            raise ValueError(f"New file already exists or is duplicated: {path}")
        if not isinstance(entry["content"], str):
            raise ValueError(f"Invalid content: {path}")
        originals[path] = None
        modified[path] = entry["content"]
    return {
        path: (originals[path], value)
        for path, value in modified.items()
        if originals[path] != value
    }


def make_diff(root, changes):
    chunks = []
    for path, (old, new) in changes.items():
        name = path.relative_to(root).as_posix()
        lines = difflib.unified_diff(
            (old or "").splitlines(keepends=True),
            new.splitlines(keepends=True),
            fromfile="/dev/null" if old is None else "a/" + name,
            tofile="b/" + name,
        )
        for line in lines:
            chunks.append(
                line
                if line.endswith("\n")
                else line + "\n\\ No newline at end of file\n"
            )
    return "".join(chunks)


def apply_changes(changes):
    # Prepare all file contents first; replace each file atomically.
    # This is not a multi-file filesystem transaction.
    staged = {}
    try:
        for path, (old, new) in changes.items():
            if path.exists() if old is None else read_text(path) != old:
                raise ValueError(f"File changed before saving: {path}")
            path.parent.mkdir(parents=True, exist_ok=True)
            with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as tmp:
                staged[path] = Path(tmp.name)
                tmp.write(new.encode("utf-8"))
            os.chmod(
                staged[path],
                (path.stat().st_mode & 0o777) if old is not None else 0o644,
            )
        for path, tmp in staged.items():
            if changes[path][0] is None:
                # link fails rather than overwriting an unexpected existing file.
                os.link(tmp, path)
                tmp.unlink()
            else:
                os.replace(tmp, path)
            print(f"Saved: {path}")
    finally:
        for tmp in staged.values():
            tmp.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("config", type=Path, help="JSON configuration file")
    parser.add_argument(
        "--prompt", type=Path, help="Task file (overrides config prompt_file)"
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Save response and diff without changing project files",
    )
    args = parser.parse_args()
    config = json.loads(read_text(args.config))
    root = Path(config.get("project_root", ".")).expanduser().resolve()
    if not root.is_dir():
        raise ValueError(f"Project root does not exist: {root}")
    if args.prompt is not None:
        prompt = read_text(args.prompt)
    elif "prompt_file" in config:
        prompt = read_text(args.config.resolve().parent / config["prompt_file"])
    elif "prompt" in config:
        prompt = config["prompt"]
    else:
        raise ValueError("Set prompt, prompt_file or --prompt")
    snapshots = {
        project_path(root, name): read_text(project_path(root, name))
        for name in string_list(config, "edit_files")
    }
    for name in string_list(config, "new_files"):
        if project_path(root, name).exists():
            raise ValueError(f"Allowed new file already exists: {name}")
    request = build_request(config, root, prompt)
    log_root = Path(config.get("log_dir", "/tmp/local-agent")).expanduser()
    log_root.mkdir(parents=True, exist_ok=True)
    run_dir = Path(tempfile.mkdtemp(prefix="run-", dir=log_root))
    write_text(
        run_dir / "request.json", json.dumps(request, ensure_ascii=False, indent=2)
    )
    print(f"Logs: {run_dir}", flush=True)
    print(f"Requesting {config['model']}...", flush=True)
    started = time.monotonic()
    raw = call_model(config, request)
    (run_dir / "response.json").write_bytes(raw)
    response = json.loads(raw)
    choice = response["choices"][0]
    content = choice["message"]["content"]
    if not isinstance(content, str):
        raise ValueError("Response content is not text")
    write_text(run_dir / "result.json", content)
    print(f"Elapsed: {time.monotonic() - started:.1f} s")
    print("Usage:", json.dumps(response.get("usage", {})))
    if choice.get("finish_reason") != "stop":
        raise ValueError(f"Incomplete response: {choice.get('finish_reason')}")
    changes = plan_changes(config, root, content, snapshots)
    write_text(run_dir / "changes.diff", make_diff(root, changes))
    if args.dry_run:
        print(f"Dry run: {len(changes)} file(s) would change")
    else:
        apply_changes(changes)
        print(f"Done: {len(changes)} file(s) changed")
    print(f"Diff: {run_dir / 'changes.diff'}")


if __name__ == "__main__":
    try:
        main()
    except (Exception, KeyboardInterrupt) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        sys.exit(1)
