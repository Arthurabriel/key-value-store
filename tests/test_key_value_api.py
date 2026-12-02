import unittest

import httpx

from key_value_store.app import create_app


class KeyValueApiTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.client = httpx.AsyncClient(
            transport=httpx.ASGITransport(app=create_app()), base_url="http://testserver"
        )
        self.addAsyncCleanup(self.client.aclose)

    async def test_health(self):
        response = await self.client.get("/health")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"status": "ok"})

    async def test_write_read_update_and_delete(self):
        url = "/kv/destino"
        self.assertEqual((await self.client.get(url)).status_code, 404)

        original = {"value": "Campina Grande"}
        response = await self.client.put(url, json=original)
        self.assertEqual(response.status_code, 200)
        self.assertEqual((await self.client.get(url)).json(), original)

        updated = {"value": {"cidade": "João Pessoa", "paradas": [1, False]}}
        response = await self.client.put(url, json=updated)
        self.assertEqual(response.status_code, 200)
        self.assertEqual((await self.client.get(url)).json(), updated)

        response = await self.client.delete(url)
        self.assertEqual(response.status_code, 204)
        self.assertEqual(response.content, b"")
        self.assertEqual((await self.client.get(url)).status_code, 404)
        self.assertEqual((await self.client.delete(url)).status_code, 204)

    async def test_null_is_stored_and_missing_value_is_rejected(self):
        url = "/kv/destino"
        self.assertEqual((await self.client.put(url, json={"value": None})).status_code, 200)
        self.assertEqual((await self.client.put(url, json={})).status_code, 422)
        response = await self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"value": None})

    async def test_non_finite_number_does_not_replace_a_value(self):
        url = "/kv/destino"
        await self.client.put(url, json={"value": "Campina Grande"})
        response = await self.client.put(
            url, content='{"value": [1e400]}', headers={"Content-Type": "application/json"}
        )
        self.assertEqual(response.status_code, 422)
        self.assertEqual((await self.client.get(url)).json(), {"value": "Campina Grande"})
