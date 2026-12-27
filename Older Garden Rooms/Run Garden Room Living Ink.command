#!/bin/zsh
set -u
cd "${0:A:h}/.." || exit 1
print 'Starting the Garden Room with a Living Ink studio…'
python3 -B scripts/garden_living_ink.py "$@" || {
    print -u2 'The Garden Room could not open. See the message above.'
    if [[ -t 0 ]]; then
        read -r '?Press Return to close.'
    fi
    exit 1
}
