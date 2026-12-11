import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from fastapi import HTTPException
from sanor import auth


class AuthTests(unittest.TestCase):
    def test_admin_can_create_and_revoke_key(self):
        with tempfile.TemporaryDirectory() as d, patch.dict("os.environ", {"SANOR_ADMIN_TOKEN":"test-secret"}), patch.object(auth, "KEYS_PATH", Path(d)/"keys.json"):
            result = auth.create_key(auth.KeyRequest(label="test"), "Bearer test-secret")
            self.assertTrue(auth.verify_api_key(result["api_key"]))
            key_id = auth.list_keys("Bearer test-secret")["items"][0]["id"]
            auth.revoke_key(key_id, "Bearer test-secret")
            self.assertFalse(auth.verify_api_key(result["api_key"]))

    def test_wrong_admin_token_rejected(self):
        with patch.dict("os.environ", {"SANOR_ADMIN_TOKEN":"correct"}):
            with self.assertRaises(HTTPException):
                auth.require_admin("Bearer wrong")


if __name__ == "__main__":
    unittest.main()
