import json
import tempfile
import unittest
from pathlib import Path

from seedlab import core


class SeedlabCoreTests(unittest.TestCase):
    def test_deterministic_twelve_word_vector(self):
