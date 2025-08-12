import os
import time
import unittest
from urllib.parse import quote

import requests
from dotenv import load_dotenv


class TestYandexDiskCreateFolder(unittest.TestCase):
    """Tests for Yandex.Disk folder creation via REST API."""

    @classmethod
    def setUpClass(cls):
        load_dotenv()
        cls.base_url = "https://cloud-api.yandex.net/v1/disk/resources"
        cls.token = os.getenv("YANDEX_TOKEN")
        if not cls.token:
            raise unittest.SkipTest("YANDEX_TOKEN is not set in environment or .env; skipping API tests")
        cls.headers = {"Authorization": f"OAuth {cls.token}"}

    def setUp(self):
        self.folder_name = f"unittest_api_folder_{int(time.time() * 1000)}"

    def _delete_folder_if_exists(self, path: str) -> None:
        encoded_path = quote(path, safe="")
        response = requests.delete(f"{self.base_url}?path={encoded_path}", headers=self.headers)
        if response.status_code in (202, 204, 200, 404):
            return
        self.fail(f"Unexpected status on cleanup DELETE: {response.status_code} {response.text}")

    def _create_folder(self, path: str) -> requests.Response:
        encoded_path = quote(path, safe="")
        return requests.put(f"{self.base_url}?path={encoded_path}", headers=self.headers)

    def _get_resource(self, path: str) -> requests.Response:
        encoded_path = quote(path, safe="")
        return requests.get(f"{self.base_url}?path={encoded_path}", headers=self.headers)

    def test_create_folder_returns_201(self):
        self._delete_folder_if_exists(self.folder_name)
        response = self._create_folder(self.folder_name)
        self.assertEqual(response.status_code, 201, msg=response.text)

    def test_folder_appears_in_listing_after_creation(self):
        self._delete_folder_if_exists(self.folder_name)
        create_resp = self._create_folder(self.folder_name)
        self.assertEqual(create_resp.status_code, 201, msg=create_resp.text)
        get_resp = self._get_resource(self.folder_name)
        self.assertEqual(get_resp.status_code, 200, msg=get_resp.text)
        json_body = get_resp.json()
        self.assertEqual(json_body.get("type"), "dir")
        self.assertTrue(json_body.get("name") == self.folder_name or json_body.get("path", "").endswith(self.folder_name))

    def test_create_folder_when_already_exists_returns_409(self):
        self._delete_folder_if_exists(self.folder_name)
        first = self._create_folder(self.folder_name)
        self.assertIn(first.status_code, (201, 409))
        second = self._create_folder(self.folder_name)
        self.assertEqual(second.status_code, 409, msg=second.text)

    def test_create_folder_with_invalid_name_returns_400(self):
        invalid_name = "invalid/name"
        self._delete_folder_if_exists(invalid_name)
        response = self._create_folder(invalid_name)
        self.assertEqual(response.status_code, 400, msg=response.text)


if __name__ == "__main__":
    unittest.main(verbosity=2)
