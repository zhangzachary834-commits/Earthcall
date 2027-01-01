#!/bin/zsh
set -u
cd "${0:A:h}/.." || exit 1
print 'Starting the radiant Garden Room…'
python3 -B scripts/garden_radiance.py "$@" || {
    print -u2 'The radiant Garden Room could not open. See the message above.'
    if [[ -t 0 ]]; then
        read -r '?Press Return to close.'
    fi
    exit 1
}
