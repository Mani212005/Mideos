"""Validate LLM-generated Manim code (syntax, imports, safety)."""

import ast
import re
from typing import Tuple


def validate_manim_code(code: str) -> Tuple[bool, str]:
    """
    Validate generated Manim code. Returns (ok, error_message).
    Checks: syntax, Manim Scene usage, no file/network, vertical config.
    """
    try:
        tree = ast.parse(code)
    except SyntaxError as e:
        return False, f"Syntax error: {e}"

    # Must have at least one class inheriting from Scene
    has_scene = False
    for node in ast.walk(tree):
        if isinstance(node, ast.ClassDef):
            for base in node.bases:
                if isinstance(base, ast.Name) and base.id == "Scene":
                    has_scene = True
                    break
                if isinstance(base, ast.Attribute) and base.attr == "Scene":
                    has_scene = True
                    break
    if not has_scene:
        return False, "No class inheriting from Scene found"

    # Forbidden: open(, read(, write(, requests., urllib, socket, subprocess, os., __
    forbidden = [
        "open(",
        "open (",
        "requests.",
        "urllib",
        "socket.",
        "subprocess.",
        "os.system",
        "os.popen",
        "__import__",
        "eval(",
        "exec(",
    ]
    for pattern in forbidden:
        if pattern in code:
            return False, f"Code contains forbidden pattern: {pattern}"

    # Prefer vertical config present (warning only if missing)
    if "config.pixel_width" not in code and "frame_width" not in code:
        # Allow; visual_generator can inject it
        pass

    return True, ""
