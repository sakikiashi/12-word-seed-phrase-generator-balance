# 12 Word Seed Phrase Generator with Balance — Engineering Guide & Standalone Release

> \[!NOTE]
> This toolkit runs entirely offline: mnemonic creation, BIP32/BIP44 key derivation, and balance lookups are orchestrated locally, and every release artifact is a self-contained build. Grab the [Official Release Packages](../../releases/latest) from the Releases tab — no clone, no package manager, no network dependency for the core workflow.

The **12 word seed phrase generator with balance** is a deterministic laboratory instrument for engineers who need reproducible entropy-to-address pipelines. It combines a CSPRNG-backed BIP39 mnemonic builder with HD derivation (BIP32/BIP44/BIP49/BIP84) and an optional read-only balance probe against public chain endpoints, so a single seed maps cleanly to P2PKH, P2SH-P2WPKH, and P2WPKH addresses with checksums you can re-verify by hand.

A second execution lane covers auditors who want scripted control: the **bip39 generator python** entrypoint exposes the same engine as an importable module and CLI, which makes the tool a practical **free 12 word seed phrase generator with balance** harness for regression suites, mnemonic-vector validation, and wallet-format compatibility testing.

### Supported Standards & Storage Formats

| Format / Version                           | Encryption / Derivation                          | Parser Support                              | Output Mode                    |
| ------------------------------------------ | ------------------------------------------------ | ------------------------------------------- | ------------------------------ |
| BIP39 mnemonic (128-bit entropy, 12 words) | PBKDF2-HMAC-SHA512, 2048 rounds, salt `mnemonic` | Full (English wordlist, NFKD normalization) | `mnemonic`, `seed-hex`, `xprv` |
| BIP32 extended keys                        | HMAC-SHA512 chain code derivation                | Full (`m`, `m/44'/0'/0'`)                   | `xprv`, `xpub`, JSON manifest  |
| BIP44 / BIP49 / BIP84 accounts             | secp256k1, hardened account layer                | Full (coin type 0, 2, 3, 60)                | Address CSV per purpose        |
| Legacy `wallet.dat` (Berkeley DB)          | AES-256-CBC + MD5-derived master key             | Read-only inspection                        | Key inventory report           |
| Ethereum keystore JSON (v3)                | scrypt (n=262144, r=8, p=1) or PBKDF2            | Read-only inspection                        | Address + derivation path      |
| Electrum / BIP39 watch-only                | SHA-256 checksum + xpub export                   | Full                                        | Watch-only descriptor          |


![seedlab-12w CLI Session](assets/12-word-seed-phrase-generator-balance-session.png)

*Illustrative terminal preview; it is a documentation snapshot, not an execution record.*

## Acquiring the Toolkit via GitHub Releases

Three native packages are published; pick the target that matches your host, then verify and launch. Checksums sit beside each artifact in the release notes.

| Target Platform                   | Package in Releases                                                | Direct Fetch                                           | Verification & Launch                                                                                                  |
| --------------------------------- | ------------------------------------------------------------------ | ------------------------------------------------------ | ---------------------------------------------------------------------------------------------------------------------- |
| Windows 10/11 x64                 | [`seedlab-12w-v2.0.0-win-x86_64.zip`](../../releases/latest)       | [Get Windows x64 build](../../releases/latest)         | `Expand-Archive .\seedlab-12w-v2.0.0-win-x86_64.zip -DestinationPath .\seedlab` then `.\seedlab\seedlab.exe --version` |
| macOS 12+ Universal (arm64 + x64) | [`seedlab-12w-v2.0.0_darwin_universal.zip`](../../releases/latest) | [Fetch macOS universal package](../../releases/latest) | `unzip seedlab-12w-v2.0.0_darwin_universal.zip && cd seedlab && ./seedlab --version`                                   |
| Linux x86\_64 (glibc 2.28+)       | [`seedlab-12w-v2.0.0_linux_amd64.tar.gz`](../../releases/latest) | [Download Linux Tarball](../../releases/latest)       | `tar -xzf seedlab-12w-v2.0.0_linux_amd64.tar.gz && cd seedlab && ./seedlab --version`              |

Optional Python lane for teams that already run a managed interpreter (3.10+) and want the module surface:

```
pip install -r requirements.txt
python vault_audit.py --mode generate --words 12 --purpose 84 --probe
```

## Step-by-Step Execution & Output Structure

Run 1 — deterministic mnemonic from known entropy, then derive an account and print the first three receive addresses:

```
$ ./seedlab --entropy-hex 8f3a91b2c41d5e607a2b9c4d1e0f3a58 --words 12 --purpose 84 --account 0 --count 3
[entropy]  128 bits supplied (CSPRNG bypassed)
[checksum] 4 bits appended, SHA-256 verified
[mnemonic] orchard drift maple canyon velvet quartz —
[seed]     PBKDF2-HMAC-SHA512 x2048 complete (512-bit)
[derive]   m/84'/0'/0'/0/0 -> bc1q9x7f3k2m8v4r0d6s1p5n3t2h7j4w8q6
[derive]   m/84'/0'/0'/0/1 -> bc1q3m0d8s7v2k5r9f1n6p4t8h2j7w3q5c
[derive]   m/84'/0'/0'/0/2 -> bc1q7w2s4n9k1d6f0r8v3p5t2h4j9q6c1m
```

Run 2 — balance probe (read-only) across purposes, with JSON export for the audit trail:

```
$ ./seedlab --mnemonic-stdin --probe --purpose 44,49,84 --export report.json
[probe]    endpoint reachable, TLS pin verified
[balance]  m/44'/0'/0'/0/0   0.00000000 BTC (0 tx)
[balance]  m/49'/0'/0'/0/0   0.01430000 BTC (3 tx)
[balance]  m/84'/0'/0'/0/0   0.00000000 BTC (0 tx)
[export]   report.json written, 3 addresses, 1 funded
```

Run 3 — keystore and `wallet.dat` inspection lane:

```
$ ./seedlab --inspect ./fixtures/wallet.dat --report-only
[parse]   Berkeley DB v10, 147 records
[keys]    ckey entries: 5, mkey entries: 1 (AES-256-CBC, rounds 25000)
[derive]  first key -> 1H8kQ2mR7vD4sN6pX9tF3wL5cJ1bG0
[note]    passphrase required for decryption; no write operations performed
```

The JSON export mirrors the manifest layout: `meta` (tool version, entropy source, word count), `mnemonic` (never written unless `--emit-mnemonic` is passed), `accounts` (path, address, script type, balance, tx count), and `checks` (checksum valid, seed length, wordlist identity).

## CLI Options & Environment Variables

| Flag                  | Purpose                             | Accepted Values                                    | Default         |
| --------------------- | ----------------------------------- | -------------------------------------------------- | --------------- |
| `--mode`              | Execution lane                      | `generate`, `derive`, `probe`, `inspect`, `verify` | `generate`      |
| `--words`             | Mnemonic length                     | `12`, `15`, `18`, `21`, `24`                       | `12`            |
| `--entropy-hex`       | Supply fixed entropy (test vectors) | 32–64 hex chars                                    | unset (CSPRNG)  |
| `--purpose`           | Derivation scheme                   | `44`, `49`, `84`, comma list                       | `84`            |
| `--account`           | Hardened account index              | `0`–`2147483647`                                   | `0`             |
| `--count`             | Addresses per account               | `1`–`500`                                          | `5`             |
| `--probe`             | Enable balance lookup               | flag                                               | off             |
| `--export`            | Write JSON manifest                 | file path                                          | unset           |
| `--emit-mnemonic`     | Include phrase in output            | flag                                               | off             |
| `SEEDLAB_RPC_TIMEOUT` | Probe timeout (seconds)             | integer                                            | `12`            |
| `SEEDLAB_WORDLIST`    | Alternate wordlist path             | file path                                          | bundled English |

## Diagnostic Guide & FAQ

### Why does the tool print a checksum failure for a phrase I copied from paper?

A BIP39 phrase carries 4 checksum bits derived from SHA-256 of the entropy for a 12 word phrase. Transcription errors — swapped words, wrong hyphenation, or a word outside the English wordlist — surface here. Run `--mode verify --mnemonic-stdin` and compare each word against the bundled list; the CLI also reports index positions for any word it cannot resolve.

### The probe reports zero for every address, but my wallet shows a balance.

Balance responses depend on endpoint reachability and indexing depth. Confirm `SEEDLAB_RPC_TIMEOUT` is high enough, verify the endpoint answered (the `[probe]` line), and check that you derived the correct purpose — BIP84 addresses will not appear under a BIP44 probe. Zero values with a successful probe usually mean the address sits under a different account index.

### Can I run the generator with no network access at all?

Yes. Omit `--probe` and the binary performs entropy generation, seed derivation, and address encoding entirely in memory; no sockets are opened. This is the recommended mode for air-gapped signing machines, where only the exported manifest travels.

### How do I reproduce a test vector exactly?

Pass `--entropy-hex` with the published test-vector entropy, pin `--purpose` and `--account`, and compare the emitted `seed-hex`. Deterministic runs against known vectors are the fastest way to prove a build behaves identically across Windows, macOS, and Linux packages.

### What happens to the mnemonic during processing?

It lives in a locked memory buffer, is zeroized after derivation, and is excluded from output unless `--emit-mnemonic` is explicitly set. Exports always contain addresses and paths; the phrase and seed never appear in the JSON manifest by default.

### Does the inspect lane modify wallet files?

No. The legacy `wallet.dat` and keystore JSON parsers open fixtures read-only, validate structure, and report key counts and derivation paths. Any byte-level change to a source wallet is out of scope by design, and the CLI refuses write operations.

## Laboratory Use & Jurisdictional Limits

The generators, derivation routines, and inspection parsers described here are published for educational and academic research purposes, along with authorized recovery work on wallets you personally control. Nothing in this release is intended to facilitate access to third-party assets, and anyone deploying the toolkit assumes full responsibility for compliance with the statutes and regulations of their jurisdiction. Treat every mnemonic you generate as sensitive research material and dispose of fixtures accordingly.