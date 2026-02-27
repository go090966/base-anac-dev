import unittest
from unittest.mock import AsyncMock, patch

import httpx


class GatewayRoutingTests(unittest.IsolatedAsyncioTestCase):
    async def test_primary_groq_success(self) -> None:
        """Default: Groq primary. Verifica che la chiamata vada a Groq."""
        from server import create_app

        app = create_app()
        transport = httpx.ASGITransport(app=app)

        groq_called = []

        async def fake_post(url, *args, **kwargs):
            u = str(url)
            self.assertIn("/chat/completions", u)
            if "groq.com" in u or "api.groq" in u:
                groq_called.append(1)
            return httpx.Response(
                200,
                json={"id": "x", "object": "chat.completion", "choices": [{"message": {"role": "assistant", "content": "ok"}}]},
                request=httpx.Request("POST", str(url)),
            )

        with patch("server.AsyncClient") as MockClient:
            inst = MockClient.return_value
            inst.__aenter__ = AsyncMock(return_value=inst)
            inst.__aexit__ = AsyncMock(return_value=None)
            inst.post = AsyncMock(side_effect=fake_post)
            with patch.dict("os.environ", {"GROQ_API_KEY": "test-key"}):
                async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
                    r = await client.post(
                        "/v1/chat/completions",
                        json={"messages": [{"role": "user", "content": "ciao"}], "stream": False},
                    )
                    self.assertEqual(r.status_code, 200)
                    self.assertIn("choices", r.json())
                    self.assertGreater(len(groq_called), 0, "Groq deve essere chiamato (default primary)")

    async def test_groq_primary_no_ollama_fallback(self) -> None:
        """Con prefer_groq (default): solo Groq, nessun fallback a Ollama."""
        from server import create_app

        app = create_app()
        transport = httpx.ASGITransport(app=app)

        calls = {"ollama": 0, "groq": 0}

        async def fake_post(url, *args, **kwargs):
            u = str(url)
            if "ollama" in u or "11434" in u:
                calls["ollama"] += 1
                raise httpx.ReadTimeout("timeout")
            calls["groq"] += 1
            return httpx.Response(
                200,
                json={"id": "y", "object": "chat.completion", "choices": [{"message": {"role": "assistant", "content": "groq"}}]},
                request=httpx.Request("POST", str(url)),
            )

        with patch("server.AsyncClient") as MockClient:
            inst = MockClient.return_value
            inst.__aenter__ = AsyncMock(return_value=inst)
            inst.__aexit__ = AsyncMock(return_value=None)
            inst.post = AsyncMock(side_effect=fake_post)
            with patch.dict("os.environ", {"GROQ_API_KEY": "k"}):
                async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
                    r = await client.post(
                        "/v1/chat/completions",
                        json={"messages": [{"role": "user", "content": "ciao"}], "stream": False},
                    )
                    self.assertEqual(r.status_code, 200)
                    self.assertEqual(r.json()["choices"][0]["message"]["content"], "groq")
                    self.assertEqual(calls["ollama"], 0, "Ollama non deve essere chiamato (Groq primary)")
                    self.assertGreaterEqual(calls["groq"], 1)

    async def test_sensitive_forces_ollama_no_fallback(self) -> None:
        from server import create_app

        app = create_app()
        transport = httpx.ASGITransport(app=app)

        async def fake_post(url, *args, **kwargs):
            raise httpx.ReadTimeout("timeout")

        with patch("server.AsyncClient") as MockClient:
            inst = MockClient.return_value
            inst.__aenter__ = AsyncMock(return_value=inst)
            inst.__aexit__ = AsyncMock(return_value=None)
            inst.post = AsyncMock(side_effect=fake_post)
            with patch.dict("os.environ", {"GROQ_API_KEY": "k"}):
                async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
                    r = await client.post(
                        "/v1/chat/completions",
                        json={"messages": [{"role": "user", "content": "IBAN IT60X0542811101000000123456"}], "stream": False},
                    )
                    self.assertIn(r.status_code, {503, 504, 502})


if __name__ == "__main__":
    unittest.main()
