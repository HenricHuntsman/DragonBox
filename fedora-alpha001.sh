#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-only
# Run inside a new DragonBox checkout. Only --publish-logo pushes files.
set -euo pipefail
cd "$(dirname "$0")"
case ${1:-} in
    ""|--publish-logo) ;;
    *) echo "Usage: bash fedora-alpha001.sh [--publish-logo]"; exit 2 ;;
esac
mirror="$HOME/DragonHub/Backups/DragonBox/kbuild.git"
url=https://github.com/HenricHuntsman/kBuild.git
pin=$(git rev-parse HEAD:kBuild)
if [[ ! -e kBuild/.git && -d $mirror ]] && git -C "$mirror" cat-file -e "$pin^{commit}"; then
    git clone --no-hardlinks --no-checkout "$mirror" kBuild
    git -C kBuild remote set-url origin "$url"
    git -C kBuild checkout --detach "$pin"
fi
git submodule sync -- kBuild
git submodule update --init -- kBuild
logo="$HOME/Downloads/alpha011.png"
if [[ -f $logo && $(stat -c %s "$logo") == 249756 ]] && python3 -c 'from PIL import Image' 2>/dev/null; then
    paths=(doc/manual/en_US/images/vboxlogo.png
        src/VBox/Installer/win/Stub/Binary/splash.png
        src/VBox/ValidationKit/testmanager/htdocs/images/VirtualBox_64px.png
        src/VBox/Artwork/OSE/virtualbox-*px.png
        src/VBox/Frontends/VirtualBox/images/OSE/{about,about_16px,about_x2,VirtualBox_64px}.png)
    tracked=()
    for path in "${paths[@]}"; do
        if git ls-files --error-unmatch -- "$path" >/dev/null 2>&1 && [[ -f $path && ! -L $path ]]; then
            tracked+=("$path")
        fi
    done
    (( ${#tracked[@]} > 0 ))
    git diff --quiet HEAD -- "${tracked[@]}" || { echo "Artwork already modified. Run bash build-alpha001.sh to rebuild."; exit 1; }
    python3 - "$logo" "${tracked[@]}" <<'PY'
import sys
from PIL import Image, ImageOps
with Image.open(sys.argv[1]) as image:
    if image.format != "PNG" or image.size != (1024, 768):
        raise SystemExit("Unexpected logo format or dimensions")
    logo = image.convert("RGBA")
for path in sys.argv[2:]:
    with Image.open(path) as old:
        size = old.size
    icon = ImageOps.pad(logo, size, method=Image.Resampling.LANCZOS, color=(0,0,0,0))
    icon.info.clear()
    icon.save(path, format="PNG")
    print(path, size)
PY
    if [[ ${1:-} == --publish-logo ]] && ! git diff --quiet HEAD -- "${tracked[@]}"; then
        dest=https://github.com/HenricHuntsman/DragonBox.git
        if [[ $(git remote get-url --push origin) == "$dest" ]] &&
           [[ $(git rev-parse HEAD) == $(git rev-parse origin/main) ]] &&
           git commit --only -m "Apply DragonBox artwork at native icon and splash dimensions" -- "${tracked[@]}" &&
           GIT_TERMINAL_PROMPT=0 git push origin HEAD:refs/heads/main; then
            echo "Logo published"
        else
            echo "Logo publication incomplete. Check Git identity and authentication. Continuing local build."
        fi
    fi
else
    echo "Artwork skipped. Expected Downloads/alpha011.png (249756 bytes) and python3-pillow."
fi
exec nice -n 10 bash build-alpha001.sh
