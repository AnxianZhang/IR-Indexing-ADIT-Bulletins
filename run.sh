#!/bin/bash

set -e

BLUE='\033[0;34m'
GREEN='\033[0;32m'
RED='\033[0;31m'
NC='\033[0m'

echo -e "${BLUE}=== Checking Prerequisites ===${NC}"

if ! command -v uv &> /dev/null; then
    echo -e "${BLUE}uv could not be found. Installing it now...${NC}"

    if [[ "$OSTYPE" == "linux-gnu"* ]] || [[ "$OSTYPE" == "darwin"* ]]; then
        if command -v curl &> /dev/null; then
            curl -LsSf https://astral.sh/uv/install.sh | sh
        elif command -v wget &> /dev/null; then
            wget -qO- https://astral.sh/uv/install.sh | sh
        else
            echo -e "${RED}Neither curl nor wget found. Please install one of them or install uv manually.${NC}"
            exit 1
        fi
    elif [[ "$OSTYPE" == "msys" ]] || [[ "$OSTYPE" == "cygwin" ]]; then
        powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
        export PATH="$APPDATA/astral/uv:$PATH"
    else
        echo -e "${RED}Unknown Operating System ($OSTYPE). Please install uv manually: https://docs.astral.sh/uv/${NC}"
        exit 1
    fi
    echo -e "${GREEN}uv installed successfully!${NC}"
else
    echo -e "${GREEN}uv is already installed.${NC}"
fi

echo -e "${BLUE}=== Syncing Dependencies ===${NC}"
uv sync
uv run python -m spacy download fr_core_news_sm --quiet

echo -e "${GREEN}=== Launching Application ===${NC}"
uv run python src/main.py
