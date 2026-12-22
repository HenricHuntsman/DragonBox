#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-only
set -eo pipefail
cd "$(dirname "$0")"
[[ $(uname -m) == x86_64 ]] || { echo "Alpha001 requires x86_64"; exit 1; }
pin=$(git rev-parse HEAD:kBuild)
[[ $(git -C kBuild rev-parse HEAD) == "$pin" ]] || {
    echo "Initialize the pinned kBuild submodule first"; exit 1
}
export KBUILD_PATH="$PWD/kBuild/kBuild"
export PATH="$KBUILD_PATH/bin/linux.amd64:$PATH"
[[ -x "$KBUILD_PATH/bin/linux.amd64/kmk" ]] || { echo "Missing pinned kmk"; exit 1; }
log=$(mktemp -d "$PWD/alpha001-log.XXXXXXXX")
echo "Build report $log"
build_dragonbox() {
    git rev-parse HEAD
    echo "kBuild $pin"
    python3 configure.py --disable-makeself
    source ./env.sh
    "$KBUILD_PATH/bin/linux.amd64/kmk" -j1 KBUILD_TYPE=release
    test -x out/linux.amd64/release/bin/VBoxManage
    test -x out/linux.amd64/release/bin/VirtualBox
    echo "Alpha001 release build complete. VM startup remains untested."
}
build_dragonbox 2>&1 | tee "$log/build.log"
