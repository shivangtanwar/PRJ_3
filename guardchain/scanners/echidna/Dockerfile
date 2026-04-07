# Echidna - Property-Based Fuzzing for Solidity
# Multi-solc support for benchmark contracts across compiler versions
FROM ghcr.io/crytic/echidna/echidna:v2.2.5 AS echidna-bin

FROM python:3.11-slim

COPY --from=echidna-bin /usr/local/bin/echidna /usr/local/bin/echidna

RUN apt-get update && apt-get install -y --no-install-recommends \
    && rm -rf /var/lib/apt/lists/*

RUN pip install --no-cache-dir solc-select

# Install multiple solc versions — covers benchmark contracts
RUN solc-select install 0.8.28 && \
    solc-select install 0.8.19 && \
    solc-select install 0.7.6  && \
    solc-select install 0.6.12 && \
    solc-select use 0.8.28

COPY entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh

WORKDIR /contracts

ENTRYPOINT ["/entrypoint.sh"]
