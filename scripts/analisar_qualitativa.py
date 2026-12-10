import ast
from pathlib import Path

# Amostra balanceada de 18 testes (unidade, integracao e sistema)
TARGETS = [
    ("tests/test_utils.py", 6),
    ("tests/test_structures.py", 3),
    ("tests/test_hooks.py", 2),
    ("tests/test_lowlevel.py", 3),
    ("tests/test_requests.py", 4),
]

DOUBLE_KEYWORDS = ("mock", "patch", "monkeypatch", "httpbin", "server", "stub", "fake", "dummy")


def analyze_func(node):
    asserts = sum(1 for n in ast.walk(node) if isinstance(n, ast.Assert))
    raises = 0
    doubles = set()

    args = [a.arg for a in node.args.args if a.arg != "self"]
    for a in args:
        if any(k in a.lower() for k in DOUBLE_KEYWORDS):
            doubles.add(a)

    for n in ast.walk(node):
        if isinstance(n, ast.Call):
            src = ast.unparse(n.func)
            if "raises" in src:
                raises += 1
            for k in DOUBLE_KEYWORDS:
                if k in src.lower():
                    doubles.add(src)

    return {
        "name": node.name,
        "line": node.lineno,
        "asserts": asserts,
        "raises": raises,
        "args": args,
        "doubles": sorted(doubles),
    }


def main():
    print(f"{'Arquivo':26s} | {'Teste':42s} | {'Lin':>4s} | {'Asserts':>7s} | {'Raises':>6s} | {'Fixtures/Dubles'}")
    print("-" * 125)
    total = 0
    for filepath, limit in TARGETS:
        tree = ast.parse(Path(filepath).read_text(encoding="utf-8"))
        funcs = [
            n for n in ast.walk(tree)
            if isinstance(n, ast.FunctionDef) and n.name.startswith("test_")
        ]
        # Pega uma amostra distribuida ao longo do arquivo
        step = max(1, len(funcs) // limit)
        selected = funcs[::step][:limit]
        for fn in selected:
            info = analyze_func(fn)
            total += 1
            extras = ", ".join(info["doubles"] or info["args"]) or "-"
            print(
                f"{filepath:26s} | {info['name'][:42]:42s} | {info['line']:4d} | "
                f"{info['asserts']:7d} | {info['raises']:6d} | {extras}"
            )
    print(f"\nTotal analisado: {total} metodos de teste")


if __name__ == "__main__":
    main()