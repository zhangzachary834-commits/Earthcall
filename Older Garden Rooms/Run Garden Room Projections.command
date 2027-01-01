#!/bin/zsh
set -u
cd "${0:A:h}/.." || exit 1
print 'Starting Garden Room v17…'
python3 -B scripts/garden_room.py --projections --play-prepared || {
    print -u2 'Garden Room could not open. See the message above.'
    if [[ -t 0 ]]; then
        read -r '?Press Return to close.'
    fi
    exit 1
}
