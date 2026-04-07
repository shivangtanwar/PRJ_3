# Solhint - Solidity Linter (Code Quality + Security Rules)
# Catches "compiles but vulnerable" patterns: default visibility, tx.origin, etc.
FROM node:20-slim

ARG SOLHINT_VERSION=5.0.5

RUN npm install -g \
    solhint@${SOLHINT_VERSION}

COPY .solhint.json /config/.solhint.json
COPY entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh

WORKDIR /contracts

ENTRYPOINT ["/entrypoint.sh"]
