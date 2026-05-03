#!/bin/bash

echo ""
echo -e "\033[1;36m───────────────────────────────────────────\033[0m"
echo -e "\033[1;36m  arflow/                                     \033[0m"
echo -e "\033[1;36m───────────────────────────────────────────\033[0m"
echo ""

echo -e "\033[1;34m==> Running: ruff format\033[0m"
uv run ruff format || true

echo -e "\033[1;34m==> Running: ruff check --fix\033[0m"
uv run ruff check --fix || true

echo -e "\033[1;34m==> Running: ty check\033[0m"
uv run ty check
