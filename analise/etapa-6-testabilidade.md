# Etapa 6 — Análise de Testabilidade e Refatoração

## 1. Trecho Escolhido

- **Arquivo:** `src/requests/auth.py`
- **Classe e método:** `HTTPDigestAuth.build_digest_header(self, method: str, url: str) -> str | None` (início na linha 157; trecho problemático nas linhas 232–237, com `time.ctime()` na linha 234 e `os.urandom(8)` na linha 235)

### Trecho problemático (Código Antes)
Dentro de `build_digest_header`, a geração do valor `cnonce` (client nonce) depende diretamente do relógio do sistema e do gerador de entropia do sistema operacional, chamados de forma fixa (*hardcoded*) no meio da lógica de negócio:

```python
# src/requests/auth.py — dentro de HTTPDigestAuth.build_digest_header()
s = str(self._thread_local.nonce_count).encode("utf-8")
s += nonce.encode("utf-8")
s += time.ctime().encode("utf-8")
s += os.urandom(8)

cnonce = hashlib.sha1(s).hexdigest()[:16]

```

---

## 2. Diagnóstico de Testabilidade

### O que dificulta o teste isolado

1. **Não determinismo (dependências ocultas):** o método invoca diretamente `time.ctime()` e `os.urandom(8)`. Como o resultado muda a cada segundo e a cada execução, não é possível escrever um teste unitário simples que valide o cabeçalho `Authorization: Digest ...` exato esperado pela RFC 2617/7616.
2. **Acoplamento a estado implícito (`threading.local`):** o método lê e altera atributos internos de `self._thread_local` (`chal`, `last_nonce`, `nonce_count`) que normalmente só são preenchidos após um fluxo completo de requisição/resposta HTTP `401 Unauthorized`.
3. **Necessidade de *monkeypatching* frágil:** para testar o cálculo do hash de forma determinística hoje, o teste precisa substituir funções globais dos módulos `time` e `os` em tempo de execução, acoplando o teste à implementação interna do método.

### Princípios de projeto envolvidos

* **Princípio da Inversão de Dependência (DIP):** a lógica de alto nível (montagem do cabeçalho HTTP Digest) depende diretamente de implementações concretas de baixo nível (`time.ctime` e `os.urandom`), em vez de depender de uma abstração injetada.
* **Princípio da Responsabilidade Única (SRP):** `build_digest_header` acumula a responsabilidade de gerar entropia/timestamp junto com a responsabilidade de formatar e calcular o cabeçalho criptográfico.

---

## 3. Proposta de Refatoração

A refatoração consiste em **extrair a geração do `cnonce**` para uma função padrão e **permitir a injeção de dependência** via construtor (`__init__`) com valor *default*. Assim, a API pública permanece 100% retrocompatível para usuários da biblioteca, mas o método passa a ser totalmente determinístico em testes unitários.

### Código Depois (Refatorado)

```python
def _default_cnonce_generator(nonce_count, nonce):
    s = str(nonce_count).encode("utf-8")
    s += nonce.encode("utf-8")
    s += time.ctime().encode("utf-8")
    s += os.urandom(8)
    return hashlib.sha1(s).hexdigest()[:16]


class HTTPDigestAuth(AuthBase):
    def __init__(self, username, password, cnonce_generator=_default_cnonce_generator):
        self.username = username
        self.password = password
        self._cnonce_generator = cnonce_generator
        self._thread_local = threading.local()

    def build_digest_header(self, method, url):
        # ... (trecho anterior inalterado: extração de realm, nonce, qop, algorithm) ...

        cnonce = self._cnonce_generator(self._thread_local.nonce_count, nonce)

        # ... (cálculo de respdig e montagem da string "Digest ..." inalterados) ...

```

### Benefícios da refatoração

* **Zero quebra de compatibilidade:** quem instancia `HTTPDigestAuth("user", "pass")` continua usando exatamente o mesmo comportamento seguro baseado em `time.ctime()` e `os.urandom(8)`.
* **Testes determinísticos e rápidos:** basta passar uma função *stub* (ex.: `lambda count, nonce: "0a4f113b"`) no construtor para validar o hash exato sem *monkeypatch* e sem levantar servidor HTTP (`httpbin`).

---

## 4. Esboço do Teste que Passa a Ser Possível

Com a refatoração, torna-se possível testar `build_digest_header` de forma 100% isolada, rápida e determinística (respeitando todos os princípios FIRST):

```python
from requests.auth import HTTPDigestAuth


def test_build_digest_header_deterministic():
    # Arrange: injeta um stub determinístico para o cnonce (sem monkeypatch em time/os)
    auth = HTTPDigestAuth(
        username="Mufasa",
        password="Circle Of Life",
        cnonce_generator=lambda nonce_count, nonce: "0a4f113b",
    )
    auth.init_per_thread_state()
    auth._thread_local.chal = {
        "realm": "testrealm@host.com",
        "nonce": "dcd98b7102dd2f0e8b11d0f600bfb0c093",
        "qop": "auth",
        "opaque": "5ccc069c403ebaf9f0171e9517f40e41",
    }

    # Act
    header = auth.build_digest_header("GET", "[http://www.nowhere.org/dir/index.html](http://www.nowhere.org/dir/index.html)")

    # Assert: agora é possível validar o cabeçalho exato (inclusive o campo response)
    assert 'username="Mufasa"' in header
    assert 'cnonce="0a4f113b"' in header
    assert 'nc=00000001' in header
    assert 'response="6629fae49393a05397450978507c4ef1"' in header

