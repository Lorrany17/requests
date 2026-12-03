# Etapa 4 — Métricas de Projeto (src/requests)

## Comando executado
python scripts/calcular_metricas.py > analise/saida-metricas-etapa-4.txt

## O que cada métrica significa (e como foi calculada)
* CC (Complexidade Ciclomática): mede quantos caminhos/decisões existem dentro de uma função ou método (if, for, while, try/except, with, expressões condicionais, comprehensions e condições extras com and/or). Começa em 1 e soma +1 para cada ramificação/condição encontrada na árvore sintática (ast) do código em src/requests/.
* CBO (Coupling Between Objects / Acoplamento): mede com quantas classes ou referências externas uma classe se relaciona (herança e uso de outras classes/módulos fora dela mesma). Quanto maior o CBO, maior o acoplamento daquela classe com outras partes do código.
* LCOM (Lack of Cohesion of Methods / Falta de Coesão): avalia se os métodos de uma classe (excluindo __init__) compartilham atributos de instância (self.<atributo>). Valores mais próximos de 0.000 indicam maior compartilhamento de atributos entre os métodos analisados, enquanto valores mais altos (próximos de 1.000) indicam mais pares de métodos sem atributos em comum. A coluna met_attr mostra quantos métodos da classe (sem __init__) acessam ao menos um atributo self.<atributo> em relação ao total de métodos analisados.

## Top 15 — Maiores complexidades ciclomáticas (CC)
* CC=23 | HTTPDigestAuth.build_digest_header | src/requests/auth.py
* CC=21 | RequestEncodingMixin._encode_files | src/requests/models.py
* CC=20 | HTTPAdapter.send | src/requests/adapters.py
* CC=20 | should_bypass_proxies | src/requests/utils.py
* CC=19 | PreparedRequest.prepare_body | src/requests/models.py
* CC=18 | PreparedRequest.prepare_url | src/requests/models.py
* CC=16 | super_len | src/requests/utils.py
* CC=16 | get_netrc_auth | src/requests/utils.py
* CC=15 | SessionRedirectMixin.resolve_redirects | src/requests/sessions.py
* CC=14 | HTTPAdapter.cert_verify | src/requests/adapters.py
* CC=14 | Response.iter_content | src/requests/models.py
* CC=12 | Session.send | src/requests/sessions.py
* CC=11 | RequestEncodingMixin._encode_params | src/requests/models.py
* CC=11 | guess_json_utf | src/requests/utils.py
* CC=10 | check_compatibility | src/requests/__init__.py

## Top 15 — Maiores acoplamentos (CBO)
* CBO=49 | LCOM=0.583 | met_attr=9/14 | HTTPAdapter | src/requests/adapters.py
* CBO=37 | LCOM=0.836 | met_attr=19/25 | Response | src/requests/models.py
* CBO=37 | LCOM=0.775 | met_attr=16/18 | Session | src/requests/sessions.py
* CBO=30 | LCOM=0.636 | met_attr=11/12 | PreparedRequest | src/requests/models.py
* CBO=27 | LCOM=0.667 | met_attr=3/7 | SessionRedirectMixin | src/requests/sessions.py
* CBO=24 | LCOM=0.267 | met_attr=6/7 | HTTPDigestAuth | src/requests/auth.py
* CBO=19 | LCOM=0.955 | met_attr=12/25 | RequestsCookieJar | src/requests/cookies.py
* CBO=12 | LCOM=0.000 | met_attr=1/7 | RequestEncodingMixin | src/requests/models.py
* CBO=8 | LCOM=0.000 | met_attr=2/2 | Request | src/requests/models.py
* CBO=8 | LCOM=0.417 | met_attr=9/9 | CaseInsensitiveDict | src/requests/structures.py
* CBO=7 | LCOM=0.000 | met_attr=0/0 | RequestException | src/requests/exceptions.py
* CBO=4 | LCOM=0.000 | met_attr=0/2 | BaseAdapter | src/requests/adapters.py
* CBO=4 | LCOM=0.000 | met_attr=2/3 | HTTPBasicAuth | src/requests/auth.py
* CBO=4 | LCOM=0.000 | met_attr=2/2 | RequestHooksMixin | src/requests/models.py
* CBO=3 | LCOM=0.000 | met_attr=1/1 | HTTPProxyAuth | src/requests/auth.py

## Top 15 — Maiores valores de falta de coesão (LCOM)
* LCOM=0.955 | CBO=19 | met_attr=12/25 | RequestsCookieJar | src/requests/cookies.py
* LCOM=0.836 | CBO=37 | met_attr=19/25 | Response | src/requests/models.py
* LCOM=0.782 | CBO=3 | met_attr=11/13 | MockRequest | src/requests/cookies.py
* LCOM=0.775 | CBO=37 | met_attr=16/18 | Session | src/requests/sessions.py
* LCOM=0.667 | CBO=27 | met_attr=3/7 | SessionRedirectMixin | src/requests/sessions.py
* LCOM=0.636 | CBO=30 | met_attr=11/12 | PreparedRequest | src/requests/models.py
* LCOM=0.583 | CBO=49 | met_attr=9/14 | HTTPAdapter | src/requests/adapters.py
* LCOM=0.500 | CBO=2 | met_attr=4/6 | LookupDict | src/requests/structures.py
* LCOM=0.417 | CBO=8 | met_attr=9/9 | CaseInsensitiveDict | src/requests/structures.py
* LCOM=0.267 | CBO=24 | met_attr=6/7 | HTTPDigestAuth | src/requests/auth.py
* LCOM=0.000 | CBO=0 | met_attr=0/1 | SupportsRead | src/requests/_types.py
* LCOM=0.000 | CBO=1 | met_attr=0/1 | SupportsItems | src/requests/_types.py
* LCOM=0.000 | CBO=4 | met_attr=0/2 | BaseAdapter | src/requests/adapters.py
* LCOM=0.000 | CBO=2 | met_attr=0/1 | AuthBase | src/requests/auth.py
* LCOM=0.000 | CBO=4 | met_attr=2/3 | HTTPBasicAuth | src/requests/auth.py

## Interpretação dos resultados
* Complexidade alta nos pontos críticos de HTTP: métodos como HTTPDigestAuth.build_digest_header (CC=23), RequestEncodingMixin._encode_files (CC=21), HTTPAdapter.send (CC=20) e should_bypass_proxies (CC=20) concentram muitas condições por tratarem de autenticação digest, montagem de arquivos/multipart, envio de requisições e regras de proxy.
* Alto acoplamento nas classes centrais: HTTPAdapter (CBO=49), Response (CBO=37), Session (CBO=37) e PreparedRequest (CBO=30) apresentam alto acoplamento por integrarem várias etapas do ciclo de requisições e respostas HTTP.
* LCOM elevado em classes com múltiplas operações: RequestsCookieJar (LCOM=0.955), Response (LCOM=0.836), MockRequest (LCOM=0.782) e Session (LCOM=0.775) possuem vários métodos que acessam conjuntos distintos de atributos internos, elevando o LCOM calculado.
