# Etapa 2 — Pirâmide de Testes

## 1. Critério de Classificação e Reprodutibilidade

Para classificar todos os 633 casos de teste parametrizados da suíte na tag `v2.34.2` de forma automatizada e reproduzível, foi criado o script `scripts/classificar_piramide.py`, que utiliza o mecanismo de coleta do próprio `pytest` (`--collect-only`) para inspecionar as *fixtures* e o módulo de origem de cada teste:

- **Testes de Sistema (E2E):** testes que utilizam *fixtures* de servidor HTTP/HTTPS real local (`httpbin`, `httpbin_secure`, `httpbin_ca_bundle`, `nosan_server`, `san_server`), exercitando toda a pilha da biblioteca ponta a ponta através da rede local.
- **Testes de Integração:** testes localizados em `tests/test_lowlevel.py` que não utilizam o `httpbin`, mas integram o cliente HTTP, `urllib3` e sockets TCP reais através do servidor de baixo nível (`testserver`).
- **Testes de Unidade:** testes que validam funções utilitárias, estruturas de dados, preparação de URLs/cabeçalhos e regras isoladas sem levantar servidores de rede.

### Comando executado
```bash
python scripts/classificar_piramide.py

```

---

## 2. Distribuição Geral da Pirâmide

| Nível de Teste | Quantidade | Percentual |
| --- | --- | --- |
| **Unidade** | 416 | 65,72% |
| **Integração** | 12 | 1,90% |
| **Sistema** | 205 | 32,39% |
| **TOTAL** | **633** | **100,00%** |

---

## 3. Detalhamento por Ficheiro de Teste

| Ficheiro | Unidade | Integração | Sistema | Total |
| --- | --- | --- | --- | --- |
| `tests/test_adapters.py` | 1 | 0 | 0 | 1 |
| `tests/test_help.py` | 3 | 0 | 0 | 3 |
| `tests/test_hooks.py` | 3 | 0 | 0 | 3 |
| `tests/test_lowlevel.py` | 0 | 12 | 8 | 20 |
| `tests/test_packages.py` | 3 | 0 | 0 | 3 |
| `tests/test_requests.py` | 142 | 0 | 197 | 339 |
| `tests/test_structures.py` | 24 | 0 | 0 | 24 |
| `tests/test_testserver.py` | 11 | 0 | 0 | 11 |
| `tests/test_utils.py` | 229 | 0 | 0 | 229 |
| **TOTAL** | **416** | **12** | **205** | **633** |

---

## 4. Análise Crítica

* **Formato observado (Ampulheta / Pirâmide com topo largo):** embora a base de testes de unidade seja majoritária (**65,72%**), a camada de integração é muito estreita (**1,90%**) e a camada de sistema representa quase um terço da suíte (**32,39%**).
* **Por que isso ocorre no `requests`:**
* A maior parte dos testes unitários concentra-se em `test_utils.py` (229 testes) e na parte de preparação de requisições de `test_requests.py` (142 testes), onde há muita lógica pura de manipulação de URLs, *encoding*, proxies e cabeçalhos.
* Por ser uma biblioteca cliente HTTP/HTTPS, o comportamento central (redirecionamentos, cookies, autenticação, *streaming*, TLS/SSL) é difícil de validar com fidelidade apenas com *mocks*. Por isso, o projeto investe fortemente em testes de sistema contra uma instância local do `httpbin` (197 testes em `test_requests.py`), o que explica também o tempo total de execução da suíte (~2 minutos e 50 segundos).