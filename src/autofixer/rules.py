"""Rule handlers for prototype autofixer.

Handlers are conservative and return unified diff strings describing the change.
"""
import difflib
import os
from typing import Optional


def _read_lines(path: str):
    with open(path, "r", encoding="utf-8") as f:
        return f.readlines()


def _write_lines(path: str, lines):
    with open(path, "w", encoding="utf-8") as f:
        f.writelines(lines)


def remove_unused_import(file_path: str, import_name: str) -> str:
    lines = _read_lines(file_path)
    new_lines = [ln for ln in lines if import_name not in ln or not ln.strip().startswith(("import", "from"))]
    return "".join(difflib.unified_diff(lines, new_lines, fromfile=file_path, tofile=file_path))


def remove_unused_import_content(file_path: str, import_name: str) -> str:
    lines = _read_lines(file_path)
    new_lines = [ln for ln in lines if import_name not in ln or not ln.strip().startswith(("import", "from"))]
    return "".join(new_lines)


def replace_bare_except(file_path: str) -> str:
    lines = _read_lines(file_path)
    changed = False
    new_lines = []
    for ln in lines:
        stripped = ln.lstrip()
        if stripped.startswith("except:"):
            indent = ln[: len(ln) - len(stripped)]
            new_lines.append(f"{indent}except Exception:\n")
            changed = True
        else:
            new_lines.append(ln)

    if not changed:
        return "# no bare except found\n"
    return "".join(difflib.unified_diff(lines, new_lines, fromfile=file_path, tofile=file_path))


def replace_bare_except_content(file_path: str) -> str:
    lines = _read_lines(file_path)
    new_lines = []
    for ln in lines:
        stripped = ln.lstrip()
        if stripped.startswith("except:"):
            indent = ln[: len(ln) - len(stripped)]
            new_lines.append(f"{indent}except Exception:\n")
        else:
            new_lines.append(ln)
    return "".join(new_lines)


def bump_requirement_version(req_file: str, package: str, new_version: str) -> str:
    lines = _read_lines(req_file)
    changed = False
    new_lines = []
    for ln in lines:
        if ln.strip().startswith(package + "=") or ln.strip().startswith(package + "==") or ln.strip().startswith(package + ">="):
            # naive replace keeping package name
            new_lines.append(f"{package}=={new_version}\n")
            changed = True
        else:
            new_lines.append(ln)

    if not changed:
        # append if not present
        new_lines.append(f"{package}=={new_version}\n")

    return "".join(difflib.unified_diff(lines, new_lines, fromfile=req_file, tofile=req_file))


def bump_requirement_version_content(req_file: str, package: str, new_version: str) -> str:
    lines = _read_lines(req_file)
    changed = False
    new_lines = []
    for ln in lines:
        if ln.strip().startswith(package + "=") or ln.strip().startswith(package + "==") or ln.strip().startswith(package + ">="):
            new_lines.append(f"{package}=={new_version}\n")
            changed = True
        else:
            new_lines.append(ln)

    if not changed:
        new_lines.append(f"{package}=={new_version}\n")

    return "".join(new_lines)


def bump_docker_base_image(dockerfile: str, image_name: str, new_tag: str) -> str:
    lines = _read_lines(dockerfile)
    changed = False
    new_lines = []
    for ln in lines:
        if ln.strip().startswith("FROM") and image_name in ln:
            parts = ln.strip().split()
            # assume 'FROM image:tag as name' or 'FROM image:tag'
            image_part = parts[1]
            if ":" in image_part:
                base = image_part.split(":")[0]
            else:
                base = image_part
            new_lines.append(ln.replace(image_part, f"{base}:{new_tag}"))
            changed = True
        else:
            new_lines.append(ln)

    if not changed:
        return "# base image not found\n"
    return "".join(difflib.unified_diff(lines, new_lines, fromfile=dockerfile, tofile=dockerfile))


def bump_docker_base_image_content(dockerfile: str, image_name: str, new_tag: str) -> str:
    lines = _read_lines(dockerfile)
    new_lines = []
    for ln in lines:
        if ln.strip().startswith("FROM") and image_name in ln:
            parts = ln.strip().split()
            image_part = parts[1]
            if ":" in image_part:
                base = image_part.split(":")[0]
            else:
                base = image_part
            new_lines.append(ln.replace(image_part, f"{base}:{new_tag}"))
        else:
            new_lines.append(ln)
    return "".join(new_lines)


def apply_patch_to_file(file_path: str, diff_text: str) -> Optional[str]:
    # For prototype: write the new content by applying the unified diff in-memory.
    # To keep prototype simple, if diff is the unified diff from difflib, recreate new content by
    # executing the same transformation logic in the handler instead of parsing patch here.
    # This function is a placeholder for a safer patch applier.
    return None
