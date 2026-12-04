from collections import Counter, defaultdict
import pytest

SERVER_FIXTURES = {
    "httpbin",
    "httpbin_secure",
    "httpbin_ca_bundle",
    "nosan_server",
    "san_server",
}


class PyramidCollector:
    def __init__(self):
        self.totals = Counter()
        self.by_file = defaultdict(Counter)

    def pytest_collection_modifyitems(self, items):
        for item in items:
            fixtures = set(getattr(item, "fixturenames", []))
            filename = item.nodeid.split("::")[0]

            if fixtures & SERVER_FIXTURES:
                # Exercita a biblioteca ponta a ponta via HTTP/HTTPS contra servidor real local (httpbin/TLS)
                level = "Sistema"
            elif "test_lowlevel.py" in filename:
                # Integra cliente HTTP + urllib3 + socket TCP local (testserver)
                level = "Integracao"
            else:
                # Testa funções/classes isoladas sem subir servidor de rede
                level = "Unidade"

            self.totals[level] += 1
            self.by_file[filename][level] += 1


def main():
    collector = PyramidCollector()
    pytest.main(["--collect-only", "-q"], plugins=[collector])

    total = sum(collector.totals.values())
    print("\n=== RESUMO DA PIRAMIDE DE TESTES ===")
    for level in ("Unidade", "Integracao", "Sistema"):
        count = collector.totals[level]
        pct = (count / total * 100) if total else 0
        print(f"{level:12s}: {count:4d} ({pct:5.2f}%)")
    print(f"{'TOTAL':12s}: {total:4d} (100.00%)")

    print("\n=== DETALHAMENTO POR ARQUIVO ===")
    print(f"{'Arquivo':35s} | {'Unidade':>7s} | {'Integr.':>7s} | {'Sistema':>7s} | {'Total':>5s}")
    print("-" * 73)
    for filename in sorted(collector.by_file):
        c = collector.by_file[filename]
        f_total = sum(c.values())
        print(
            f"{filename:35s} | {c['Unidade']:7d} | {c['Integracao']:7d} | {c['Sistema']:7d} | {f_total:5d}"
        )


if __name__ == "__main__":
    main()