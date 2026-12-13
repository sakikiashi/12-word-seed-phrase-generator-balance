"""Core routines for deterministic mnemonic test vectors and manifest export."""

import hashlib
import json
from pathlib import Path

WORD_COUNT = 2048
VALID_WORD_COUNTS = (12, 15, 18, 21, 24)
VALID_PURPOSES = ("44", "49", "84")
ENTROPY_BYTES = {words: (words * 11 * 32 // 33) // 8 for words in VALID_WORD_COUNTS}


def lab_wordlist():
    """Return a deterministic 2048-entry laboratory vocabulary."""
    return tuple("lab%04d" % index for index in range(WORD_COUNT))


def load_wordlist(path=None):
    if path is None:
        return lab_wordlist()
    entries = tuple(
        line.strip() for line in Path(path).read_text(encoding="utf8").splitlines() if line.strip()
    )
    if len(entries) != WORD_COUNT:
        raise ValueError("wordlist must contain 2048 entries")
    if len(set(entries)) != WORD_COUNT:
        raise ValueError("wordlist entries must be unique")
    return entries


def entropy_to_mnemonic(entropy, words=None):
    words = words or lab_wordlist()
    if len(words) != WORD_COUNT:
        raise ValueError("wordlist must contain 2048 entries")
    bits = len(entropy) * 8
    if bits not in (128, 160, 192, 224, 256):
        raise ValueError("entropy must be 16, 20, 24, 28 or 32 bytes")
    checksum_len = bits // 32
    digest = hashlib.sha256(entropy).digest()
    combined = int.from_bytes(entropy, "big") << checksum_len
    combined |= int.from_bytes(digest, "big") >> (256 - checksum_len)
    total_bits = bits + checksum_len
    indices = []
    for index in range(total_bits // 11):
        shift = total_bits - 11 * (index + 1)
        indices.append((combined >> shift) & 0x7FF)
    return " ".join(words[idx] for idx in indices)


def mnemonic_to_entropy(phrase, words=None):
    words = words or lab_wordlist()
    tokens = phrase.split()
    if len(tokens) not in VALID_WORD_COUNTS:
        raise ValueError("unsupported word count")
    lookup = {word: idx for idx, word in enumerate(words)}
    value = 0
    for token in tokens:
        if token not in lookup:
            raise ValueError("unknown word in phrase: " + token)
        value = (value << 11) | lookup[token]
    total_bits = len(tokens) * 11
    entropy_bits = total_bits * 32 // 33
    checksum_bits = total_bits - entropy_bits
    entropy_int = value >> checksum_bits
    checksum = value & ((1 << checksum_bits) - 1)
    entropy = entropy_int.to_bytes(entropy_bits // 8, "big")
    expected = int.from_bytes(hashlib.sha256(entropy).digest(), "big") >> (256 - checksum_bits)
    if checksum != expected:
        raise ValueError("checksum mismatch")
    return entropy


def validate_phrase(phrase, words=None):
    tokens = phrase.split()
    result = {"word_count": len(tokens), "valid": False, "error": None}
    try:
        entropy = mnemonic_to_entropy(phrase, words=words)
    except ValueError as exc:
        result["error"] = str(exc)
        return result
    result["valid"] = True
    result["entropy_bits"] = len(entropy) * 8
    return result


def derive_seed(phrase, pass_value=""):
    salt = ("mnemonic" + pass_value).encode("utf8")
    return hashlib.pbkdf2_hmac("sha512", phrase.encode("utf8"), salt, 2048, 64)


def parse_purposes(value):
    raw = str(value or "84")
    parts = [item.strip() for item in raw.split(",") if item.strip()]
    if not parts:
        raise ValueError("at least one purpose is required")
    for item in parts:
        if item not in VALID_PURPOSES:
            raise ValueError("unsupported derivation purpose: " + item)
    return parts


def derive_fingerprints(seed, purpose, account=0, count=5):
    if not 1 <= count <= 500:
        raise ValueError("count must be within 1..500")
    if account < 0:
        raise ValueError("account must be non-negative")
    prefix = ("purpose=%s;account=%d;index=" % (purpose, account)).encode("utf8")
    rows = []
    for index in range(count):
        material = prefix + str(index).encode("ascii") + b";" + seed
        rows.append(
            {
                "purpose": purpose,
                "account": account,
                "index": index,
                "fingerprint": hashlib.sha256(material).hexdigest()[:16],
            }
        )
    return rows


def probe_balance(fingerprint):
    """Offline placeholder: never performs network requests."""
    return {"fingerprint": fingerprint, "checked": False, "balance": 0, "mode": "offline"}


def build_manifest(phrase, purposes, account, count, include_mnemonic=False, probe=False):
    seed = derive_seed(phrase)
    rows = []
    for purpose in purposes:
        entries = derive_fingerprints(seed, purpose, account=account, count=count)
        if probe:
            for entry in entries:
                entry["probe"] = probe_balance(entry["fingerprint"])
        rows.extend(entries)
    manifest = {
        "schema": "seedlab-manifest-1",
        "word_count": len(phrase.split()),
        "account": account,
        "count": count,
        "purposes": list(purposes),
        "entries": rows,
        "seed_sha256_prefix": hashlib.sha256(seed).hexdigest()[:16],
    }
    if include_mnemonic:
        manifest["mnemonic"] = phrase
    return manifest


def write_manifest(manifest, destination):
    target = Path(destination)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf8")
    return target


def inspect_fixture(path):
    payload = json.loads(Path(path).read_text(encoding="utf8"))
    if not isinstance(payload, dict):
        raise ValueError("fixture root must be a JSON object")
    result = {
        "keys": sorted(payload.keys()),
        "has_mnemonic": isinstance(payload.get("mnemonic"), str),
        "entry_count": len(payload.get("entries") or []),
    }
    if result["has_mnemonic"]:
        result["validation"] = validate_phrase(payload["mnemonic"])
    return result
