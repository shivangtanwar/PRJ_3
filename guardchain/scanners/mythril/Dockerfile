# Mythril - Symbolic Execution for Solidity
# Multi-solc support for benchmark contracts across compiler versions
FROM python:3.11-slim

ARG MYTHRIL_VERSION=0.24.8

RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    g++ \
    && rm -rf /var/lib/apt/lists/*

RUN pip install --no-cache-dir \
    mythril==${MYTHRIL_VERSION} \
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

# Default timeout: 180s (provisional, pending profiling freeze)
ENV MYTHRIL_TIMEOUT=180

ENTRYPOINT ["/entrypoint.sh"]
