#!/bin/zsh
cd "${0:A:h}"
exec python3 -B studio.py --demo --translate-all --themes --spoken
