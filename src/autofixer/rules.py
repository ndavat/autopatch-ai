"""Rule handlers for enterprise-grade autofixer.

Uses LibCST for robust, AST-aware transformations for Python files.
"""
import difflib
import os
from typing import Optional, List

import libcst as cst
from libcst import matchers as m


def _read_file(path: str) -> str:
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def _read_lines(path: str) -> List[str]:
    with open(path, "r", encoding="utf-8") as f:
        return f.readlines()


class UnusedImportTransformer(cst.CSTTransformer):
    def __init__(self, import_name: str):
        self.import_name = import_name

    def leave_Import(self, original_node: cst.Import, updated_node: cst.Import) -> cst.Import:
        new_names = [n for n in updated_node.names if n.name.value != self.import_name and (n.asname is None or n.asname.name.value != self.import_name)]
        if not new_names:
            return cst.RemoveFromParent()
        return updated_node.with_changes(names=new_names)

    def leave_ImportFrom(self, original_node: cst.ImportFrom, updated_node: cst.ImportFrom) -> cst.ImportFrom:
        if isinstance(updated_node.names, cst.ImportStar):
            return updated_node
        new_names = [n for n in updated_node.names if n.name.value != self.import_name and (n.asname is None or n.asname.name.value != self.import_name)]
        if not new_names:
            return cst.RemoveFromParent()
        return updated_node.with_changes(names=new_names)


class BareExceptTransformer(cst.CSTTransformer):
    def leave_ExceptHandler(self, original_node: cst.ExceptHandler, updated_node: cst.ExceptHandler) -> cst.ExceptHandler:
        if updated_node.type is None:
            return updated_node.with_changes(type=cst.Name("Exception"))
        return updated_node


def remove_unused_import(file_path: str, import_name: str) -> str:
    content = _read_file(file_path)
    tree = cst.parse_module(content)
    transformer = UnusedImportTransformer(import_name)
    modified_tree = tree.visit(transformer)
    new_content = modified_tree.code
    
    old_lines = content.splitlines(keepends=True)
    new_lines = new_content.splitlines(keepends=True)
    return "".join(difflib.unified_diff(old_lines, new_lines, fromfile=file_path, tofile=file_path))


def remove_unused_import_content(file_path: str, import_name: str) -> str:
    content = _read_file(file_path)
    tree = cst.parse_module(content)
    transformer = UnusedImportTransformer(import_name)
    modified_tree = tree.visit(transformer)
    return modified_tree.code


def replace_bare_except(file_path: str) -> str:
    content = _read_file(file_path)
    tree = cst.parse_module(content)
    transformer = BareExceptTransformer()
    modified_tree = tree.visit(transformer)
    new_content = modified_tree.code

    if content == new_content:
        return "# no bare except found\n"
    
    old_lines = content.splitlines(keepends=True)
    new_lines = new_content.splitlines(keepends=True)
    return "".join(difflib.unified_diff(old_lines, new_lines, fromfile=file_path, tofile=file_path))


def replace_bare_except_content(file_path: str) -> str:
    content = _read_file(file_path)
    tree = cst.parse_module(content)
    transformer = BareExceptTransformer()
    modified_tree = tree.visit(transformer)
    return modified_tree.code


def bump_requirement_version(req_file: str, package: str, new_version: str) -> str:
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
    # Placeholder for safer patch applier.
    return None
