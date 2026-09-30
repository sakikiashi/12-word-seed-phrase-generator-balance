import json
import tempfile
import unittest
from pathlib import Path

from seedlab import core


class SeedlabCoreTests(unittest.TestCase):
    def test_deterministic_twelve_word_vector(self):
        entropy = bytes.fromhex("000102030405060708090a0b0c0d0e0f")
        phrase = core.entropy_to_mnemonic(entropy)
        self.assertEqual(len(phrase.split()), 12)
        self.assertEqual(core.mnemonic_to_entropy(phrase), entropy)
        self.assertEqual(phrase, core.entropy_to_mnemonic(entropy))

    def test_checksum_rejects_tampering(self):
        entropy = bytes.fromhex("101112131415161718191a1b1c1d1e1f")
        phrase = core.entropy_to_mnemonic(entropy)
        tokens = phrase.split()
        tokens[-1] = core.lab_wordlist()[0] if tokens[-1] != core.lab_wordlist()[0] else core.lab_wordlist()[1]
        broken = " ".join(tokens)
        result = core.validate_phrase(broken)
        self.assertFalse(result["valid"])
        with self.assertRaises(ValueError):
            core.mnemonic_to_entropy(broken)

    def test_supported_lengths_roundtrip(self):
        for words in core.VALID_WORD_COUNTS:
            size = core.ENTROPY_BYTES[words]
            entropy = bytes((index * 7) % 256 for index in range(size))
            phrase = core.entropy_to_mnemonic(entropy)
            self.assertEqual(len(phrase.split()), words)
            self.assertEqual(core.mnemonic_to_entropy(phrase), entropy)

    def test_seed_derivation_is_stable(self):
        phrase = core.entropy_to_mnemonic(bytes(16))
        first = core.derive_seed(phrase)
        second = core.derive_seed(phrase)
        self.assertEqual(len(first), 64)
        self.assertEqual(first, second)
        self.assertNotEqual(first, core.derive_seed(phrase, "alt"))

    def test_purpose_parser_and_derivation(self):
        self.assertEqual(core.parse_purposes("44,84"), ["44", "84"])
        with self.assertRaises(ValueError):
            core.parse_purposes("99")
        phrase = core.entropy_to_mnemonic(bytes(16))
        seed = core.derive_seed(phrase)
        rows = core.derive_fingerprints(seed, "84", account=2, count=3)
        self.assertEqual(len(rows), 3)
        self.assertEqual(rows[0]["fingerprint"], core.derive_fingerprints(seed, "84", 2, 3)[0]["fingerprint"])
        with self.assertRaises(ValueError):
            core.derive_fingerprints(seed, "84", count=0)

    def test_manifest_hides_mnemonic_until_requested(self):
        phrase = core.entropy_to_mnemonic(bytes(16))
        hidden = core.build_manifest(phrase, ["84"], 0, 2)
        self.assertNotIn("mnemonic", hidden)
        self.assertEqual(len(hidden["entries"]), 2)
        shown = core.build_manifest(phrase, ["84"], 0, 2, include_mnemonic=True, probe=True)
        self.assertEqual(shown["mnemonic"], phrase)
        self.assertTrue(all("probe" in row for row in shown["entries"]))

    def test_export_and_inspect_roundtrip(self):
        phrase = core.entropy_to_mnemonic(bytes(16))
        manifest = core.build_manifest(phrase, ["44"], 1, 1, include_mnemonic=True)
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "nested" / "manifest.json"
            core.write_manifest(manifest, target)
            loaded = json.loads(target.read_text(encoding="utf8"))
            self.assertEqual(loaded["account"], 1)
            summary = core.inspect_fixture(target)
            self.assertTrue(summary["has_mnemonic"])
            self.assertTrue(summary["validation"]["valid"])


if __name__ == "__main__":
    unittest.main()
