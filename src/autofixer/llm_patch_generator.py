"""Prototype LLM-assisted patch generation helpers."""
from typing import Dict, Optional


def generate_patch_with_llm(finding: Dict, before_content: str, instructions: Optional[str] = None) -> str:
    # Placeholder that mimics an LLM patch; replace with real API call.
    # Use simple deterministic heuristics for this prototype.
    rule = finding.get("rule", "")
    if rule == "unused-import":
        import_name = finding.get("metadata", {}).get("import_name", "")
        if not import_name:
            return "# missing import_name metadata for llm patch\n"
        lines = before_content.splitlines(keepends=True)
        new_lines = [ln for ln in lines if import_name not in ln or not ln.strip().startswith(("import", "from"))]
        return "".join(new_lines)

    if rule == "bare-except":
        lines = before_content.splitlines(keepends=True)
        new_lines = []
        for line in lines:
            stripped = line.lstrip()
            if stripped.startswith("except:"):
                indent = line[: len(line) - len(stripped)]
                new_lines.append(f"{indent}except Exception:\n")
            else:
                new_lines.append(line)
        return "".join(new_lines)

    # Generic fallback: return unchanged content
    return before_content


def get_llm_patch_for_file(finding: Dict, file_path: str) -> Optional[str]:
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            content = f.read()
    except OSError:
        return None
    return generate_patch_with_llm(finding, content)
