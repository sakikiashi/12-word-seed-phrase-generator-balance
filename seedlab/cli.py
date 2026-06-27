"""Command line interface for the seedlab offline test-vector toolkit."""

import argparse
import hashlib
import json
import secrets
import sys

from . import __version__, core


def build_parser():
    parser = argparse.ArgumentParser(
        prog="seedlab",
