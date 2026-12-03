from __future__ import annotations

import ast
import json
from pathlib import Path


def calcular_cc(node: ast.AST) -> int:
    complexidade = 1
    for filho in ast.walk(node):
        if isinstance(
            filho,
            (
                ast.If,
                ast.For,
                ast.AsyncFor,
                ast.While,
                ast.ExceptHandler,
                ast.With,
                ast.AsyncWith,
                ast.Assert,
                ast.IfExp,
                ast.comprehension,
            ),
        ):
            complexidade += 1
        elif isinstance(filho, ast.BoolOp):
            complexidade += len(filho.values) - 1
    return complexidade


def atributos_self(func_node: ast.FunctionDef | ast.AsyncFunctionDef) -> set[str]:
    attrs: set[str] = set()
    for filho in ast.walk(func_node):
        if (
            isinstance(filho, ast.Attribute)
            and isinstance(filho.value, ast.Name)
            and filho.value.id == "self"
        ):
            attrs.add(filho.attr)
    return attrs


def calcular_lcom(metodos_attrs: list[set[str]]) -> float:
    n = len(metodos_attrs)
    if n < 2:
        return 0.0
    total_pares = n * (n - 1) // 2
    pares_sem_intersecao = 0
    for i in range(n):
        for j in range(i + 1, n):
            if metodos_attrs[i].isdisjoint(metodos_attrs[j]):
                pares_sem_intersecao += 1
    return round(pares_sem_intersecao / total_pares, 3)


def analisar_arquivo(caminho: Path) -> dict:
    codigo = caminho.read_text(encoding="utf-8")
    arvore = ast.parse(codigo, filename=str(caminho))

    classes_dados: list[dict] = []
    funcoes_cc: list[dict] = []

    for no in arvore.body:
        if isinstance(no, (ast.FunctionDef, ast.AsyncFunctionDef)):
            funcoes_cc.append(
                {
                    "arquivo": str(caminho),
                    "unidade": no.name,
                    "cc": calcular_cc(no),
                }
            )
        elif isinstance(no, ast.ClassDef):
            metodos_attrs: list[set[str]] = []
            acoplamentos: set[str] = set()

            for base in no.bases:
                if isinstance(base, ast.Name) and base.id != no.name:
                    acoplamentos.add(base.id)
                elif isinstance(base, ast.Attribute):
                    acoplamentos.add(ast.unparse(base))

            for item in no.body:
                if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    funcoes_cc.append(
                        {
                            "arquivo": str(caminho),
                            "unidade": f"{no.name}.{item.name}",
                            "cc": calcular_cc(item),
                        }
                    )
                    if item.name != "__init__":
                        metodos_attrs.append(atributos_self(item))

                for sub in ast.walk(item):
                    if isinstance(sub, ast.Attribute) and isinstance(sub.value, ast.Name):
                        if sub.value.id not in {"self", "cls"}:
                            acoplamentos.add(sub.value.id)
                    elif isinstance(sub, ast.Name) and sub.id != no.name:
                        if sub.id and sub.id[0].isupper():
                            acoplamentos.add(sub.id)

            metodos_com_atributos = [m for m in metodos_attrs if len(m) > 0]
            classes_dados.append(
                {
                    "arquivo": str(caminho),
                    "classe": no.name,
                    "cbo": len(acoplamentos),
                    "lcom": calcular_lcom(metodos_com_atributos),
                    "total_metodos_sem_init": len(metodos_attrs),
                    "metodos_com_atributos": len(metodos_com_atributos),
                }
            )

    return {
        "arquivo": str(caminho),
        "classes": classes_dados,
        "funcoes_cc": funcoes_cc,
    }


def main() -> None:
    arquivos = sorted(Path("src/requests").glob("*.py"))
    analises = [analisar_arquivo(arq) for arq in arquivos]

    todas_cc = [item for a in analises for item in a["funcoes_cc"]]
    todas_classes = [cls for a in analises for cls in a["classes"]]

    top_cc = sorted(todas_cc, key=lambda x: x["cc"], reverse=True)[:15]
    top_cbo = sorted(todas_classes, key=lambda x: x["cbo"], reverse=True)[:15]
    top_lcom = sorted(todas_classes, key=lambda x: x["lcom"], reverse=True)[:15]

    print("=== TOP 15 MAIORES COMPLEXIDADES CICLOMATICAS (CC) ===")
    for item in top_cc:
        print(f"CC={item['cc']:2d} | {item['unidade']:35s} | {item['arquivo']}")

    print("\n=== TOP 15 MAIORES ACOPLAMENTOS (CBO) ===")
    for cls in top_cbo:
        print(
            f"CBO={cls['cbo']:2d} | LCOM={cls['lcom']:.3f} | "
            f"met_attr={cls['metodos_com_atributos']}/{cls['total_metodos_sem_init']} | "
            f"{cls['classe']:28s} | {cls['arquivo']}"
        )

    print("\n=== TOP 15 MAIORES FALTA DE COESAO (LCOM) ===")
    for cls in top_lcom:
        print(
            f"LCOM={cls['lcom']:.3f} | CBO={cls['cbo']:2d} | "
            f"met_attr={cls['metodos_com_atributos']}/{cls['total_metodos_sem_init']} | "
            f"{cls['classe']:28s} | {cls['arquivo']}"
        )

    saida_json = Path("analise/metricas-etapa-4.json")
    saida_json.write_text(
        json.dumps(
            {
                "resumo": {
                    "arquivos_analisados": len(arquivos),
                    "total_funcoes_e_metodos": len(todas_cc),
                    "total_classes": len(todas_classes),
                },
                "top_15_cc": top_cc,
                "top_15_cbo": top_cbo,
                "top_15_lcom": top_lcom,
            },
            indent=2,
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()