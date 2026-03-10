import unittest

from jose import jwt

from app.core.config import settings
from app.core.security import create_access_token, hash_password, verify_password


class SecurityTests(unittest.TestCase):
    def test_hash_and_verify(self) -> None:
        password = "123"
        hashed = hash_password(password)

        self.assertTrue(verify_password(password, hashed))
        self.assertFalse(verify_password("wrong", hashed))

    def test_create_access_token(self) -> None:
        token = create_access_token({"sub": "alice", "role": "user"})
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])

        self.assertEqual(payload.get("sub"), "alice")


if __name__ == "__main__":
    unittest.main()
