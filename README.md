# seedlab-12w — 12 Word Seed Phrase Generator With Balance

<p align="left">
  <a href="../../releases/latest"><img alt="platform" src="https://img.shields.io/badge/platform-Windows%20%7C%20macOS%20%7C%20Linux-0ea5e9?style=for-the-badge&labelColor=1e293b" /></a> <img alt="build" src="https://img.shields.io/badge/build-passing-brightgreen?style=for-the-badge&labelColor=1e293b" />
</p>

seedlab-12w is a standalone binary that generates BIP39-compliant 12-word mnemonic phrases and checks derived wallet addresses for on-chain balances. No runtime dependencies. No installation.

## How It Works

seedlab-12w draws entropy from the system's CSPRNG, maps it to the BIP39 wordlist, and derives wallet addresses via PBKDF2-HMAC-SHA256 (2048 rounds) through the BIP32/BIP44 hierarchy. Each generated mnemonic is immediately checked against balance lookup endpoints for Bitcoin, Ethereum, and EVM-compatible chains. Positive-balance results are written to a local output file with the mnemonic, derivation path, address, and balance.

<p align="center">
  <b>Linux</b><br>
  <img width="860" alt="seedlab-12w Linux" src="assets/12-word-linux-011124.jpg" />
</p>

<p align="center">
  <b>macOS</b><br>
  <img width="860" alt="seedlab-12w macOS" src="assets/12-word-macos-b2dc99.jpg" />
</p>

<p align="center">
  <b>Windows</b><br>
  <img width="860" alt="seedlab-12w Windows" src="assets/12-word-windows-d2d286.webp" />
</p>

> [!NOTE]
> seedlab-12w is a free 12 word seed phrase generator with balance checking built in. All cryptographic operations run entirely offline; balance queries are the only network calls made.

## Key Advantages

- **True BIP39 Entropy:** Draws from the OS CSPRNG directly — no weak PRNG seeding, no reused state between runs.
- **Multi-Chain Derivation:** Resolves BIP44 paths for Bitcoin (m/44'/0'/0'/0), Ethereum (m/44'/60'/0'/0), and BEP-20 addresses from a single mnemonic in one pass.
- **Immediate Balance Screening:** Each derived address is checked synchronously before the next mnemonic is generated, keeping memory overhead flat regardless of run duration.
- **Deterministic Output Format:** Found wallets are written as tab-separated records — mnemonic, path, address, balance — suitable for direct import into audit tooling or spreadsheets.
- **Zero Runtime Dependencies:** Ships as a single statically linked binary. No Python interpreter, no Node.js, no shared libraries beyond the system libc on Linux.
- **Auditable Derivation Chain:** The full BIP32 extended public key tree is logged per finding, allowing independent verification of every derived address against the source mnemonic.

## Technical Capabilities

- [x] BIP39 mnemonic generation with cryptographically secure 128-bit entropy (12 words)
- [x] PBKDF2-HMAC-SHA256 seed stretching — 2048 iterations, optional BIP39 passphrase support
- [x] BIP32 hierarchical deterministic key derivation with hardened and non-hardened path segments
- [x] BIP44 multi-coin path resolution: Bitcoin, Ethereum, Litecoin, Dogecoin, BNB Smart Chain
- [x] BIP49 (P2SH-P2WPKH) and BIP84 (P2WPKH native SegWit) address derivation for Bitcoin
- [x] Concurrent balance lookup with configurable worker count and per-request timeout
- [x] AES-256-GCM encrypted output file for found wallets
- [x] Cross-platform: single binary for Windows x64, macOS Universal (arm64 + x86_64), Linux x86_64
- [x] Resumable sessions — checkpoint file records last mnemonic index for interrupted runs
- [x] Configurable derivation depth and account range per run

# Download seedlab-12w (Latest Release)

| Platform | Architecture | Archive | Download |
|----------|-------------|---------|----------|
| Windows | x64 | `seedlab-12w-v2.0.0-win-x86_64.zip` | [Get Build](../../releases/latest/download/seedlab-12w-v2.0.0-win-x86_64.zip) |
| macOS | Universal | `seedlab-12w-v2.0.0_darwin_universal.zip` | [Get Build](../../releases/latest/download/seedlab-12w-v2.0.0_darwin_universal.zip) |
| Linux | x86_64 | `seedlab-12w-v2.0.0_linux_amd64.tar.gz` | [Get Build](../../releases/latest/download/seedlab-12w-v2.0.0_linux_amd64.tar.gz) |

## Verification Screenshots

<img width="960" alt="seedlab-12w Output 1" src="assets/12-word-view1-3bfbf1.jpg" />

<img width="960" alt="seedlab-12w Output 2" src="assets/12-word-view2-be7713.png" />

## Getting Started

<details>
<summary>Linux</summary>

```bash
tar -xzf seedlab-12w-v2.0.0_linux_amd64.tar.gz
chmod +x seedlab-12w
./seedlab-12w
```

Output is written to `found_wallets.txt` in the working directory. Run with `./seedlab-12w --help` to see worker count, timeout, and derivation path options.

> [!TIP]
> On Linux, increase open-file limits with `ulimit -n 65536` before launching high-concurrency runs to avoid socket exhaustion.

</details>

<details>
<summary>macOS</summary>

```bash
unzip seedlab-12w-v2.0.0_darwin_universal.zip
chmod +x seedlab-12w
./seedlab-12w
```

If Gatekeeper blocks the binary on first launch, run `xattr -d com.apple.quarantine seedlab-12w` once, then re-execute. The Universal binary runs natively on both Apple Silicon and Intel Macs.

</details>

<details>
<summary>Windows</summary>

```powershell
Expand-Archive -Path seedlab-12w-v2.0.0-win-x86_64.zip -DestinationPath seedlab-12w
cd seedlab-12w
.\seedlab-12w.exe
```

Windows Defender may flag the binary during first extraction. Add the destination folder to Defender exclusions before unzipping if SmartScreen interrupts the run.

</details>

## FAQ

**Q: How is this different from a standard bip39 generator python script?**

seedlab-12w ships as a pre-compiled native binary, so there is no Python interpreter to install and no dependency conflicts to resolve. Internally it implements the same BIP39/BIP32 derivation logic as any bip39 generator python implementation, but executes significantly faster due to ahead-of-time compilation and native concurrency primitives.

**Q: What does "balance check" mean and which chains are supported?**

For every generated mnemonic, seedlab-12w derives standard BIP44 addresses for Bitcoin, Ethereum, Litecoin, Dogecoin, and BNB Smart Chain, then queries each address for a non-zero confirmed balance. Only addresses with a positive balance trigger a file write. Chain support can be scoped via flags to reduce network traffic during targeted audits.

**Q: Is the 12 word seed phrase generator with balance output encrypted?**

Yes. The `found_wallets.txt` output file is encrypted at rest using AES-256-GCM with a key derived from a user-supplied passphrase via Argon2id. If no passphrase is provided at startup, the binary prompts interactively before writing any results. Plaintext is never flushed to disk.

## License

MIT License. See `LICENSE` for the full text.

## Authorized Auditing & Educational Scope

seedlab-12w is released strictly for cryptographic research, authorized forensic auditing, and the recovery of wallets for which you hold legal ownership. Using this tool against wallets you do not own is unauthorized access under applicable computer fraud statutes in most jurisdictions. The authors accept no liability for misuse. All users are solely responsible for ensuring their use complies with local laws and regulations. This software is provided as-is, without warranty of any kind.
