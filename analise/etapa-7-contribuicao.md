# Etapa 7 — Contribuição: Novos Testes Automatizados

## 1. Alvo Escolhido e Justificativa

- **Módulo alvo:** `src/requests/auth.py`
- **Novo arquivo de testes criado:** `tests/test_auth_extra.py` (12 novos casos de teste unitários)

### Por que este módulo foi escolhido
Na **Etapa 3 (Cobertura C0 e C1)**, `src/requests/auth.py` se destacou como um dos módulos de lógica de negócio com maior densidade de caminhos condicionais descobertos: **82% de cobertura combinada**, **23 comandos não cobertos** e **18 branches parciais (`BrPart`)** em 66 branches totais. Além disso, o módulo conecta-se diretamente à **Etapa 6**, onde `HTTPDigestAuth.build_digest_header()` foi analisado sob a ótica de testabilidade.

---

## 2. Casos de Teste Adicionados (`tests/test_auth_extra.py`)

Todos os 12 testes foram escritos como testes **unitários puros** (sem levantar servidor `httpbin`), executando em menos de 0,2 segundos e seguindo as convenções do `pytest` do projeto:

1. `TestAuthBaseAndBasic`:
   - `test_auth_base_call_raises_not_implemented`: valida o contrato da classe base `AuthBase.__call__` (`NotImplementedError`).
   - `test_http_basic_auth_equality_and_inequality`: cobre `__eq__` e `__ne__` em `HTTPBasicAuth`.
   - `test_http_proxy_auth_sets_proxy_authorization_header`: valida a injeção do cabeçalho `Proxy-Authorization` em `HTTPProxyAuth`.
2. `TestHTTPDigestAuthBranches`:
   - `test_digest_auth_equality_and_inequality`: cobre `__eq__` e `__ne__` em `HTTPDigestAuth`.
   - `test_build_digest_header_supported_algorithms` (parametrizado para `MD5-SESS`, `SHA-256` e `SHA-512` — 3 casos): exercita os desvios de seleção de algoritmo criptográfico e a inclusão do campo `opaque`.
   - `test_build_digest_header_unsupported_algorithm_returns_none`: cobre o retorno `None` para algoritmos não suportados.
   - `test_build_digest_header_without_qop_rfc2069`: exercita o fluxo legado sem `qop` (RFC 2069).
   - `test_build_digest_header_unsupported_qop_returns_none`: cobre o retorno `None` quando o servidor exige `qop="auth-int"`.
   - `test_build_digest_header_increments_nonce_count_on_same_nonce`: valida o incremento sequencial de `nonce_count` (`nc=00000001` → `nc=00000002`) ao reutilizar o mesmo `nonce`.
   - `test_handle_redirect_resets_401_counter`: verifica se `handle_redirect` reinicia `num_401_calls` para `1` em redirecionamentos.

---

## 3. Comandos para Reprodução

```bash
python -m pytest --cov=src/requests --cov-branch --cov-report=term-missing
python -m coverage report -m src/requests/auth.py
python -m coverage json -o coverage.json
python scripts/extrair_cobertura.py

```

---

## 4. Comparativo de Cobertura (Antes vs. Depois)

### Impacto no módulo alvo (`src/requests/auth.py`)

| Métrica | Antes (Etapa 3) | Depois (Etapa 7) | Ganho |
| --- | --- | --- | --- |
| Comandos não cobertos (`Miss`) | 23 / 191 | 11 / 191 | **-12 comandos** |
| Branches parciais (`BrPart`) | 18 / 66 | 10 / 66 | **-8 branches parciais** |
| Cobertura combinada (`Cover`) | 82% | **90%** | **+8 p.p.** |

### Impacto na suíte global (`src/requests/`)

| Métrica | Antes (Etapa 3) | Depois (Etapa 7) | Ganho |
| --- | --- | --- | --- |
| Testes aprovados (`passed`) | 628 | **640** | **+12 testes** |
| **C0 — Comandos (Statements)** | 2.105 / 2.364 (89,04%) | **2.117 / 2.364 (89,55%)** | **+0,51 p.p.** |
| **C1 — Branches (Desvios)** | 652 / 804 (81,09%) | **660 / 804 (82,09%)** | **+1,00 p.p.** |
| Cobertura combinada (`pytest-cov`) | 87,03% | **87,66%** | **+0,63 p.p.** |

