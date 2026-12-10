# Etapa 5 — Leitura Qualitativa da Suíte de Testes

## 1. Amostra Selecionada e Reprodutibilidade

Para avaliar a qualidade interna dos testes do `psf/requests` (`v2.34.2`), foi criado o script `scripts/analisar_qualitativa.py`, que analisa a árvore sintática (AST) de uma amostra balanceada de **18 métodos de teste** distribuídos por 5 ficheiros (`test_utils.py`, `test_structures.py`, `test_hooks.py`, `test_lowlevel.py` e `test_requests.py`).

### Comando executado
```bash
python scripts/analisar_qualitativa.py

```

---

## 2. Tabela de Asserções, *Fixtures* e Dublês (18 Métodos)

| # | Ficheiro | Método de Teste | Linha | `assert` | `raises` | *Fixtures* / Dublês Identificados | Classificação (Meszaros) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | `tests/test_utils.py` | `test_get_auth_from_url` | 472 | 1 | 0 | `url, auth` (parametrizado) | Nenhum (teste puro) |
| 2 | `tests/test_utils.py` | `test_prepend_scheme_if_needed` | 713 | 1 | 0 | `value, expected` (parametrizado) | Nenhum (teste puro) |
| 3 | `tests/test_utils.py` | `test_should_bypass_proxies_win_registry_ba...` | 924 | 1 | 0 | `monkeypatch` (`setattr`, `setenv`) | **Stub** (substitui registo/ambiente) |
| 4 | `tests/test_utils.py` | `test_tarfile_member` | 115 | 1 | 0 | `tmpdir` | **Fake** (sistema de ficheiros temporário) |
| 5 | `tests/test_utils.py` | `test_invalid` | 197 | 0 | 1 | — | Nenhum (teste puro) |
| 6 | `tests/test_utils.py` | `test_invalid` | 308 | 1 | 0 | `value` (parametrizado) | Nenhum (teste puro) |
| 7 | `tests/test_structures.py` | `test_list` | 13 | 1 | 0 | — | Nenhum (teste puro) |
| 8 | `tests/test_structures.py` | `test_repr` | 34 | 1 | 0 | — | Nenhum (teste puro) |
| 9 | `tests/test_structures.py` | `test_getitem` | 73 | 1 | 0 | `key, value` (parametrizado) | Nenhum (teste puro) |
| 10 | `tests/test_hooks.py` | `test_hooks` | 17 | 1 | 0 | `hooks.dispatch_hook` | **Dummy / Stub** (função de callback) |
| 11 | `tests/test_hooks.py` | `test_default_hooks` | 21 | 1 | 0 | — | Nenhum (teste puro) |
| 12 | `tests/test_lowlevel.py` | `test_chunked_upload` | 24 | 2 | 0 | `Server.basic_response_server` | **Fake** (servidor TCP local) |
| 13 | `tests/test_lowlevel.py` | `test_conflicting_content_lengths` | 99 | 0 | 1 | `Server` | **Fake** (servidor TCP local) |
| 14 | `tests/test_lowlevel.py` | `test_use_proxy_from_environment` | 290 | 2 | 1 | `Server`, `httpbin` | **Fake** (servidor TCP + HTTP local) |
| 15 | `tests/test_requests.py` | `test_json_encodes_as_bytes` | 2615 | 1 | 0 | — | Nenhum (teste puro) |
| 16 | `tests/test_requests.py` | `test_HTTP_200_OK_PUT` | 535 | 1 | 0 | `httpbin` | **Fake** (servidor HTTP local) |
| 17 | `tests/test_requests.py` | `test_cookie_as_dict_keeps_len` | 1290 | 4 | 0 | — | Nenhum (teste puro) |
| 18 | `tests/test_requests.py` | `test_getattr_proxy_stream_follows_redirect` | 2076 | 1 | 0 | `httpbin` | **Fake** (servidor HTTP local) |

* **Totais da amostra:** 21 `assert` + 3 `pytest.raises` = **24 verificações** (média de **1,33 verificações por teste**).

---

## 3. Avaliação pelos Princípios FIRST

* **Fast (Rápidos):** **Parcialmente atendido.** Os testes unitários (`test_utils.py`, `test_structures.py`, `test_hooks.py`) executam em milissegundos. Contudo, os testes que dependem de `httpbin` e `Server` (`test_requests.py` e `test_lowlevel.py`) abrem sockets locais e trocam pacotes HTTP reais, elevando o tempo total da suíte para ~2 minutos e 50 segundos.
* **Independent (Independentes):** **Atendido.** Cada teste prepara o seu próprio estado, utiliza *fixtures* isoladas (`tmpdir`, `monkeypatch` com reposição automática) e fecha os servidores locais (`close_server.set()`) ao terminar.
* **Repeatable (Repetíveis):** **Predominantemente atendido.** O uso de `httpbin` local elimina a dependência de acesso externo à Internet. A única exceção detetada no projeto ocorre no Windows devido a um *symlink* de certificado TLS (documentado na Etapa 1).
* **Self-Validating (Auto-validáveis):** **Atendido.** Todos os 18 métodos possuem critérios objetivos de sucesso ou falha (`assert` ou `pytest.raises`), sem depender de inspeção manual de logs.
* **Timely (Oportunos):** **Atendido.** A suíte acompanha o código de produção em módulos espelhados (`utils.py` → `test_utils.py`, `structures.py` → `test_structures.py`, `hooks.py` → `test_hooks.py`), incluindo testes de regressão específicos para falhas históricas.

---

## 4. Classificação dos Dublês de Teste (Meszaros)

A suíte do `requests` evita propositadamente o uso excessivo de **Mocks** (verificação de interações internas), privilegiando **Fakes** realistas e **Stubs** pontuais:

* **Fakes (predominantes em integração e sistema):** o `pytest-httpbin` (`httpbin`) e o `Server` em `test_lowlevel.py` são implementações funcionais simplificadas de servidores HTTP/TCP locais, permitindo validar o protocolo real sem depender de servidores externos. O `tmpdir` atua igualmente como um *Fake* de sistema de ficheiros.
* **Stubs (pontuais):** o `monkeypatch` em `test_should_bypass_proxies_win_registry_...` substitui funções do sistema operativo e variáveis de ambiente para devolver valores controlados sem alterar o ambiente real da máquina.
* **Dummies:** funções de *callback* simples passadas em `test_hooks.py` apenas para satisfazer a assinatura de `dispatch_hook`.
* **Mocks:** praticamente ausentes na amostra, o que reduz o acoplamento dos testes à implementação interna (evitando testes frágeis).