#!/bin/zsh
cd "${0:A:h}/.." || exit 1
exec /bin/zsh "Older Garden Rooms/Run Garden Room Palette.command" --palette-layout scripts/garden_live_layout.json "$@"
