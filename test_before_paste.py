import unittest

from before_paste import redact


class RedactTests(unittest.TestCase):
    def test_replaces_email_phone_and_key(self):
        raw = (
            "Mail ada@example.com or call +1 415 555 0134. "
            "Key sk-abcDEF1234567890xyz_12 is live."
        )
        result = redact(raw)
        self.assertNotIn("ada@example.com", result.text)
        self.assertNotIn("415 555 0134", result.text)
        self.assertNotIn("sk-abcDEF1234567890xyz_12", result.text)
        self.assertEqual(result.counts["email"], 1)
        self.assertEqual(result.counts["phone"], 1)
        self.assertEqual(result.counts["key"], 1)
        self.assertEqual(result.line, "3 items removed")

    def test_leaves_ordinary_prose_alone(self):
        raw = "Ship the boring tool on Thursday."
        result = redact(raw)
        self.assertEqual(result.text, raw)
        self.assertEqual(result.removed, 0)

    def test_turkish_numbers_and_private_key(self):
        raw = (
            "Ara +90 532 111 22 33 veya 0532 444 55 66.\n"
            "-----BEGIN PRIVATE KEY-----\nsecret\n-----END PRIVATE KEY-----"
        )
        result = redact(raw)
        self.assertEqual(result.counts["phone"], 2)
        self.assertEqual(result.counts["key"], 1)
        self.assertNotIn("+90 532", result.text)
        self.assertNotIn("0532 444", result.text)
        self.assertNotIn("secret", result.text)

    def test_github_and_aws_keys(self):
        raw = "ghp_abcdefghijklmnopqrstuvwxyz012345 and AKIAIOSFODNN7EXAMPLE"
        result = redact(raw)
        self.assertEqual(result.counts["key"], 2)
        self.assertNotIn("ghp_", result.text)
        self.assertNotIn("AKIA", result.text)


if __name__ == "__main__":
    unittest.main()
