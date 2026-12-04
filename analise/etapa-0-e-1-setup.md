# Etapas 0 e 1 — Escolha do Projeto, Build e Execução da Suíte

## Etapa 0 — Escolha e Justificativa do Projeto

- **Projeto:** Requests (`psf/requests`)
- **Repositório oficial:** https://github.com/psf/requests
- **Licença:** Apache License 2.0 (identificada no arquivo `LICENSE` na raiz do repositório)
- **Versão fixada (Tag):** `v2.34.2`
- **Hash do commit:** `6e83187b8feb273ed4c6cdab5efd8d54901dfab3`

### Justificativa dos requisitos
- **Sistema real:** biblioteca HTTP padrão *de facto* do ecossistema Python, mantida pela Python Software Foundation (PSF) e usada em produção por milhões de projetos.
- **Suíte automatizada:** possui suíte consolidada em `pytest` na pasta `tests/`, cobrindo desde utilitários isolados até requisições HTTP/HTTPS com servidor local (`pytest-httpbin`).
- **O que entendemos por "tamanho adequado":** um projeto grande o suficiente para apresentar classes orientadas a objetos reais, acoplamento não trivial, desvios condicionais relevantes e diferentes níveis de teste, mas enxuto o bastante para compilar, executar toda a suíte e extrair métricas estáticas/dinâmicas em notebooks comuns dentro do prazo do trabalho. O `requests` atende exatamente a esse critério, concentrando seu código de produção em `src/requests/` com 19 módulos, 2.364 comandos executáveis e 804 branches.

---

## Etapa 1 — Build e Execução da Suíte de Testes

### Procedimento reproduzível
```bash
git clone https://github.com/Lorrany17/requests.git
cd requests
git checkout trabalho-es3
python -m venv .venv
# Ativação no Windows (PowerShell):
.\.venv\Scripts\Activate.ps1
pip install -e .
pip install -r requirements-dev.txt
pytest -v

```

### Resultados da execução

| Integrante | Sistema Operacional | Versão do Python | Resultado do `pytest -v` |
| --- | --- | --- | --- |
| Lorrany | Windows (win32) | Python 3.14.5 | 628 passed, 1 failed, 3 skipped, 1 xpassed (173.99s) |
| Francivaldo | Windows (win32) | 3.13.5 | 1 failed, 628 passed, 3 skipped, 1 xfailed, 18 warnings in 171.65s (0:02:51) |

### Observação sobre a falha no Windows

O único teste que falhou no ambiente Windows foi `tests/test_requests.py::TestPreparingURLs::test_different_connection_pool_for_tls_settings_verify_bundle_unexpired_cert` com o erro `OSError: Could not find a suitable TLS CA certificate bundle, invalid path: tests/certs/valid/ca/ca.crt`. Isso ocorre porque `tests/certs/valid/ca` é um link simbólico (symlink) Unix que o Git no Windows extrai por padrão como arquivo de texto simples (13 bytes), impedindo a resolução do caminho do certificado.