# Slither - Static Analysis for Solidity
# Multi-solc support for benchmark contracts across compiler versions
FROM python:3.11-slim

ARG SLITHER_VERSION=0.10.4

RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    && rm -rf /var/lib/apt/lists/*

RUN pip install --no-cache-dir \
    slither-analyzer==${SLITHER_VERSION} \
    solc-select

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
