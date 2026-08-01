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
