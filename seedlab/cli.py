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
        description="Offline BIP39 test-vector generator, derivation preview and manifest exporter.",
    )
    parser.add_argument("--version", action="version", version="seedlab " + __version__)
    parser.add_argument(
        "--mode",
        choices=("generate", "derive", "probe", "inspect", "verify"),
        default="generate",
        help="Execution stage, default generate",
    )
    parser.add_argument(
        "--words", type=int, choices=(12, 15, 18, 21, 24), default=12,
        help="Mnemonic length in words, default 12",
    )
    parser.add_argument(
        "--entropy-hex", dest="entropy_hex", default=None,
        help="32-128 hex chars used as deterministic input entropy",
    )
    parser.add_argument(
        "--purpose", default="84",
        help="Derivation purpose selector (44, 49, 84 or comma list), default 84",
    )
    parser.add_argument(
        "--account", type=int, default=0,
        help="Hardened account index, default 0",
    )
    parser.add_argument(
        "--count", type=int, default=5,
        help="Addresses per account in range 1..500, default 5",
    )
    parser.add_argument(
        "--probe", action="store_true",
        help="Enable offline balance placeholder lookup flag, default off",
    )
    parser.add_argument(
        "--export", default=None,
        help="Write JSON manifest to this path without exposing the mnemonic by default",
    )
    parser.add_argument(
        "--emit-mnemonic", dest="emit_mnemonic", action="store_true",
        help="Include mnemonic phrase in exported manifest, default off",
    )
    parser.add_argument(
        "--inspect", default=None,
        help="Read-only inspection of an existing fixture manifest",
    )
    return parser


def _entropy_from_args(args):
    if args.entropy_hex:
        raw = bytes.fromhex(args.entropy_hex)
        expected = core.ENTROPY_BYTES[args.words]
        if len(raw) != expected:
            raise ValueError("entropy length does not match selected word count")
        return raw
    return secrets.token_bytes(core.ENTROPY_BYTES[args.words])


def _phrase_from_args(args):
    if args.inspect:
        payload = json.loads(open(args.inspect, encoding="utf8").read())
        phrase = payload.get("mnemonic")
        if not isinstance(phrase, str) or not phrase.strip():
            raise ValueError("fixture does not contain a mnemonic phrase")
        return phrase
    return core.entropy_to_mnemonic(_entropy_from_args(args))


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.mode == "inspect":
        if not args.inspect:
            parser.error("--inspect <path> is required in inspect mode")
        summary = core.inspect_fixture(args.inspect)
        print(json.dumps(summary, indent=2, sort_keys=True))
        return 0
    if args.mode == "verify":
        if not args.inspect:
            parser.error("--inspect <path> is required in verify mode")
        summary = core.inspect_fixture(args.inspect)
        valid = bool(summary.get("validation", {}).get("valid"))
        print("verify:", "valid" if valid else "invalid")
        return 0 if valid else 1
    phrase = _phrase_from_args(args)
    purposes = core.parse_purposes(args.purpose)
    manifest = core.build_manifest(
        phrase,
        purposes,
        account=args.account,
        count=args.count,
        include_mnemonic=args.emit_mnemonic,
        probe=args.probe,
    )
    if args.export:
        target = core.write_manifest(manifest, args.export)
        print("manifest:", target)
    if args.mode in ("generate", "derive", "probe"):
        print("mode:", args.mode)
        print("words:", len(phrase.split()))
        print("entries:", len(manifest["entries"]))
        print("seed_digest:", manifest["seed_sha256_prefix"])
        if args.emit_mnemonic:
            print("mnemonic:", phrase)
        if args.probe:
            print("probe: offline-disabled")
    if args.mode == "verify":
        validation = core.validate_phrase(phrase)
        print(json.dumps(validation, sort_keys=True))
        return 0 if validation["valid"] else 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
