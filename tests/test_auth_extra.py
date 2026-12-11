import pytest

from requests.auth import AuthBase, HTTPBasicAuth, HTTPDigestAuth, HTTPProxyAuth
from requests.models import PreparedRequest, Response


class TestAuthBaseAndBasic:
    def test_auth_base_call_raises_not_implemented(self):
        auth = AuthBase()
        with pytest.raises(NotImplementedError):
            auth(PreparedRequest())

    def test_http_basic_auth_equality_and_inequality(self):
        a1 = HTTPBasicAuth("user", "pass")
        a2 = HTTPBasicAuth("user", "pass")
        a3 = HTTPBasicAuth("user", "other")

        assert a1 == a2
        assert not (a1 != a2)
        assert a1 != a3

    def test_http_proxy_auth_sets_proxy_authorization_header(self):
        req = PreparedRequest()
        req.prepare(method="GET", url="http://example.com")

        auth = HTTPProxyAuth("proxyuser", "proxypass")
        auth(req)

        assert "Proxy-Authorization" in req.headers
        assert req.headers["Proxy-Authorization"].startswith("Basic ")


class TestHTTPDigestAuthBranches:
    def _make_digest_auth(self, chal):
        auth = HTTPDigestAuth("Mufasa", "Circle Of Life")
        auth.init_per_thread_state()
        auth._thread_local.chal = chal
        return auth

    def test_digest_auth_equality_and_inequality(self):
        a1 = HTTPDigestAuth("user", "pass")
        a2 = HTTPDigestAuth("user", "pass")
        a3 = HTTPDigestAuth("other", "pass")

        assert a1 == a2
        assert not (a1 != a2)
        assert a1 != a3

    @pytest.mark.parametrize("algorithm", ["MD5-SESS", "SHA-256", "SHA-512"])
    def test_build_digest_header_supported_algorithms(self, algorithm):
        auth = self._make_digest_auth(
            {
                "realm": "testrealm@host.com",
                "nonce": "dcd98b7102dd2f0e8b11d0f600bfb0c093",
                "qop": "auth",
                "algorithm": algorithm,
                "opaque": "5ccc069c403ebaf9f0171e9517f40e41",
            }
        )

        header = auth.build_digest_header("GET", "http://example.com/dir/index.html?a=1")

        assert header is not None
        assert f'algorithm="{algorithm}"' in header
        assert 'opaque="5ccc069c403ebaf9f0171e9517f40e41"' in header
        assert 'qop="auth"' in header

    def test_build_digest_header_unsupported_algorithm_returns_none(self):
        auth = self._make_digest_auth(
            {
                "realm": "testrealm@host.com",
                "nonce": "abc123",
                "algorithm": "UNSUPPORTED-ALG",
            }
        )

        assert auth.build_digest_header("GET", "http://example.com/") is None

    def test_build_digest_header_without_qop_rfc2069(self):
        auth = self._make_digest_auth(
            {
                "realm": "testrealm@host.com",
                "nonce": "abc123",
            }
        )

        header = auth.build_digest_header("GET", "http://example.com/resource")

        assert header is not None
        assert "qop=" not in header
        assert "cnonce=" not in header

    def test_build_digest_header_unsupported_qop_returns_none(self):
        auth = self._make_digest_auth(
            {
                "realm": "testrealm@host.com",
                "nonce": "abc123",
                "qop": "auth-int",
            }
        )

        assert auth.build_digest_header("GET", "http://example.com/") is None

    def test_build_digest_header_increments_nonce_count_on_same_nonce(self):
        auth = self._make_digest_auth(
            {
                "realm": "testrealm@host.com",
                "nonce": "same-nonce-value",
                "qop": "auth",
            }
        )

        first_header = auth.build_digest_header("GET", "http://example.com/")
        second_header = auth.build_digest_header("GET", "http://example.com/")

        assert "nc=00000001" in first_header
        assert "nc=00000002" in second_header

    def test_handle_redirect_resets_401_counter(self):
        auth = HTTPDigestAuth("user", "pass")
        auth.init_per_thread_state()
        auth._thread_local.num_401_calls = 3

        resp = Response()
        resp.status_code = 302
        resp.headers["location"] = "http://example.com/next"

        auth.handle_redirect(resp)

        assert auth._thread_local.num_401_calls == 1