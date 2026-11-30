# Etapa 3 — Cobertura de Testes (C0 e C1)

## 1. Versão e Ambiente de Execução
- **Projeto:** `psf/requests`
- **Tag fixada:** `v2.34.2`
- **Ambiente:** Windows (win32), Python 3.14.5, `pytest` + `pytest-cov`
- **Resultado da suíte na execução:** 628 passed, 1 failed (falha de symlink de certificado TLS no Windows em `tests/certs/valid/ca/ca.crt`), 3 skipped, 1 xpassed.

---

## 2. Como os números foram obtidos (Reprodutibilidade)

1. Execução da suíte com medição de cobertura de comandos (C0) e branches (C1) sobre o código de produção (`src/requests`):
```bash
pytest --cov=src/requests --cov-branch --cov-report=term-missing --cov-report=html