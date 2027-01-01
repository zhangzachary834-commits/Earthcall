#!/bin/zsh
set -eu
cd "$(dirname "$0")/.."
exec python3 scripts/garden_room.py --live-offers
