from __future__ import annotations

import ast
from dataclasses import dataclass

ALLOWED_MODULES: frozenset[str] = frozenset(
    {
        "bpy",
        "bmesh",
        "math",
        "mathutils",
        "random",
        "colorsys",
        "itertools",
        "functools",
        "collections",
        "dataclasses",
        "typing",
        "enum",
        "statistics",
        "meshkit",
    }
)

BLOCKED_CALLS: frozenset[str] = frozenset(
    {
        "eval",
        "exec",
        "compile",
        "open",
        "__import__",
        "input",
        "breakpoint",
        "globals",
        "locals",
        "vars",
        "dir",
        "getattr",
        "setattr",
        "delattr",
    }
)

BLOCKED_ATTRIBUTES: frozenset[str] = frozenset(
    {
        "__subclasses__",
        "__globals__",
        "__builtins__",
        "__code__",
        "__closure__",
        "__import__",
        "__loader__",
        "__spec__",
        "__dict__",
        "__class__",
        "__bases__",
        "__mro__",
        "system",
        "popen",
        "spawn",
    }
)


@dataclass
class SandboxResult:
    ok: bool
    violations: list[str]


def validate_script(code: str) -> SandboxResult:
    violations: list[str] = []

    try:
        tree = ast.parse(code)
    except SyntaxError as exc:
        return SandboxResult(
            ok=False,
            violations=[f"SyntaxError at line {exc.lineno}: {exc.msg}"],
        )

    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                root_mod = alias.name.split(".")[0]
                if root_mod not in ALLOWED_MODULES:
                    violations.append(
                        f"Line {node.lineno}: import '{alias.name}' is not allowed."
                    )
        elif isinstance(node, ast.ImportFrom):
            if node.module is None:
                violations.append(f"Line {node.lineno}: relative imports are not allowed.")
            else:
                root_mod = node.module.split(".")[0]
                if root_mod not in ALLOWED_MODULES:
                    violations.append(
                        f"Line {node.lineno}: import from '{node.module}' is not allowed."
                    )
        elif isinstance(node, ast.Call):
            if isinstance(node.func, ast.Name) and node.func.id in BLOCKED_CALLS:
                violations.append(
                    f"Line {node.lineno}: call to '{node.func.id}()' is blocked for safety."
                )
            elif isinstance(node.func, ast.Attribute) and node.func.attr in BLOCKED_CALLS:
                violations.append(
                    f"Line {node.lineno}: call to '.{node.func.attr}()' is blocked for safety."
                )
        elif isinstance(node, ast.Attribute):
            if node.attr in BLOCKED_ATTRIBUTES:
                violations.append(
                    f"Line {node.lineno}: attribute access '.{node.attr}' is blocked."
                )
            # Block bpy.ops.wm.save_as_mainfile / open_mainfile / script execution
            if (
                node.attr in {"save_as_mainfile", "open_mainfile", "read_factory_settings"}
                and isinstance(node.value, ast.Attribute)
                and node.value.attr == "wm"
            ):
                violations.append(
                    f"Line {node.lineno}: 'bpy.ops.wm.{node.attr}' is managed by Polydeck runner."
                )

    return SandboxResult(ok=len(violations) == 0, violations=violations)
