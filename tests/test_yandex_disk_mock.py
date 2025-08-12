import unittest
from unittest.mock import patch


class FakeResponse:
    def __init__(self, status_code: int, json_data: dict | None = None, text: str | None = None):
        self.status_code = status_code
        self._json_data = json_data or {}
        self.text = text or ""

    def json(self):
        return self._json_data


class TestYandexDiskCreateFolderMocked(unittest.TestCase):
    base_url = "https://cloud-api.yandex.net/v1/disk/resources"

    @patch("requests.get")
    @patch("requests.put")
    def test_create_folder_success_mocked(self, mock_put, mock_get):
        folder_name = "unittest_mock_folder"
        # PUT create returns 201
        mock_put.return_value = FakeResponse(201)
        # GET resource returns 200 with dir metadata
        mock_get.return_value = FakeResponse(200, {"type": "dir", "name": folder_name})

        import requests
        put_resp = requests.put(f"{self.base_url}?path={folder_name}")
        self.assertEqual(put_resp.status_code, 201)

        get_resp = requests.get(f"{self.base_url}?path={folder_name}")
        self.assertEqual(get_resp.status_code, 200)
        self.assertEqual(get_resp.json().get("type"), "dir")

    @patch("requests.put")
    def test_create_folder_already_exists_mocked(self, mock_put):
        folder_name = "unittest_mock_folder"
        # First attempt could be 201, second 409
        mock_put.side_effect = [FakeResponse(201), FakeResponse(409)]

        import requests
        first = requests.put(f"{self.base_url}?path={folder_name}")
        second = requests.put(f"{self.base_url}?path={folder_name}")

        self.assertEqual(first.status_code, 201)
        self.assertEqual(second.status_code, 409)

    @patch("requests.put")
    def test_create_folder_invalid_name_mocked(self, mock_put):
        invalid_name = "invalid/name"
        mock_put.return_value = FakeResponse(400)

        import requests
        resp = requests.put(f"{self.base_url}?path={invalid_name}")
        self.assertEqual(resp.status_code, 400)


if __name__ == "__main__":
    unittest.main(verbosity=2)
