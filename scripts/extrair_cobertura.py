import json

with open("coverage.json", encoding="utf-8") as f:
    data = json.load(f)

t = data["totals"]
c0 = t["covered_lines"] / t["num_statements"] * 100
c1 = t["covered_branches"] / t["num_branches"] * 100

print(f"C0 (Comandos): {t['covered_lines']}/{t['num_statements']} = {c0:.2f}%")
print(f"C1 (Branches): {t['covered_branches']}/{t['num_branches']} = {c1:.2f}%")
print(f"Cobertura combinada (pytest-cov): {t['percent_covered']:.2f}%")