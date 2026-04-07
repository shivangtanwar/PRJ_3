# GuardChain

**Unified Smart Contract Security Analysis Pipeline with Empirical Tool Complementarity Evaluation**

> Combines Slither (static), Mythril (symbolic), and Echidna (fuzzing) with a rigorous evaluation framework to measure tool complementarity.

---

## Quick Start

```bash
cd guardchain

# 1. Create Python environment
make setup

# 2. Build Docker scanner images
make docker-build

# 3. Run a sample scan
make scan SAMPLE=evaluation/benchmark/samples/reentrancy.sol

# 4. Validate manifest
make validate-manifest
```

## Makefile Targets

| Target | Description |
|---|---|
| `make setup` | Create venv, install Python deps |
| `make docker-build` | Build Slither/Mythril/Echidna Docker images |
| `make scan SAMPLE=...` | Run Slither + Mythril on a contract |
| `make scan-slither SAMPLE=...` | Run Slither only |
| `make scan-mythril SAMPLE=...` | Run Mythril only |
| `make profile-mythril` | Profile Mythril runtime on sample contracts |
| `make validate-manifest` | Validate `evaluation/benchmark/manifest.json` |
| `make check-parsing` | Week 1 parsing feasibility check |
| `make env-lock` | Generate `environment.lock` with digests |
| `make clean` | Remove artifacts and venv |
| `make help` | Show all targets |

## Week 1 Checklist

- [ ] `guardchain/` structure created exactly as in plan
- [ ] `make setup` works (creates venv, installs deps)
- [ ] `make docker-build` builds all 3 scanner images
- [ ] `make scan SAMPLE=...` runs Slither/Mythril via Docker
- [ ] `make profile-mythril` outputs `artifacts/profiling/mythril_profile.csv`
- [ ] `make validate-manifest` fails on malformed entries
- [ ] `make check-parsing` confirms file_path + line_range extraction
- [ ] `make env-lock` generates `environment.lock` with Docker digests + tool versions

## Project Structure

```
guardchain/
├── scanners/                  # Docker containers for each tool
│   ├── docker-compose.yml
│   ├── slither/Dockerfile
│   ├── mythril/Dockerfile
│   └── echidna/Dockerfile
├── core/                      # Core analysis engine
│   ├── models.py              # Finding, ScanResult dataclasses
│   ├── taxonomy.py            # Slither detector → SWC mapping
│   ├── severity.py            # Unified severity mapping
│   └── matching.py            # Eval Spec v4 matching rules
├── parsers/                   # Tool output parsers
│   ├── slither_parser.py
│   ├── mythril_parser.py
│   └── echidna_parser.py
├── pipeline/                  # Orchestrator (Week 3)
├── reports/                   # Report generator (Week 3)
├── evaluation/                # Evaluation harness
│   ├── benchmark/
│   │   ├── manifest.json      # FROZEN dataset manifest
│   │   ├── samples/           # Parsing feasibility samples
│   │   ├── positive/          # SWC Registry + not-so-smart-contracts
│   │   ├── negative_tier1/    # OpenZeppelin
│   │   └── negative_tier2/    # Etherscan verified
│   ├── ground_truth/          # Manual annotations (Week 4)
│   ├── validate_manifest.py   # Manifest validator
│   └── profile_mythril.py     # Mythril runtime profiler
├── scripts/
│   ├── generate_env_lock.sh   # Environment reproducibility
│   └── check_parsing.sh       # Parsing feasibility check
├── docs/
│   └── evaluation_spec.md     # FROZEN evaluation protocol (v4)
├── Makefile
├── requirements.txt
└── README.md
```

## Evaluation Protocol

See [`docs/evaluation_spec.md`](docs/evaluation_spec.md) — **Frozen v4**. Do not modify after benchmark lock.

## Tool Versions (Pinned)

| Tool | Version | Image |
|---|---|---|
| Slither | 0.10.4 | `guardchain-scanners-slither` |
| Mythril | 0.24.8 | `guardchain-scanners-mythril` |
| Echidna | 2.2.5 | `guardchain-scanners-echidna` |
| Solidity | 0.8.28 (default) | Per contract in manifest |
| Python | 3.11 | Host + Docker |

---

*GuardChain — B.Tech Project III (PRJ3902)*
