#!/usr/bin/env python3
"""DragonBox Alpha001 Fix01. Local incremental build, no network or git writes."""
import fcntl, hashlib, os, subprocess, sys, tempfile
from pathlib import Path
BEFORE = "2a7187fa3cb922c7ae9177a8e9673d0cc7781cc0889b1b6dc1b5fed133a2c4aa"
AFTER = "2c48ea14146839f431984e94f0085e014d59d9d49d505570956dd21005cf594a"
def patch(data):
    rows = data.splitlines(keepends=True)
    for line in (4937,5056):
        i = line-1
        if (rows[i].strip() != b'unsigned uLUN;' or
            rows[i+1].strip() != b'hrc = Console::i_storageBusPortDeviceToLun(enmBus, lPort, lDev, uLUN);' or
            rows[i+2].strip() != b'AssertComRC(hrc);'):
            raise SystemExit("Unexpected lookup at line "+str(line))
        rows[i] = rows[i].replace(b'uLUN;', b'uLUN = 0;')
        rows[i+2] = rows[i+2].replace(b'AssertComRC(hrc);', b'if (FAILED(hrc))\n' + b' '*(len(rows[i])-len(rows[i].lstrip())+4) + b'return hrc;')
    return b''.join(rows)
def digest(data):
    return hashlib.sha256(data).hexdigest()
def main():
    if os.geteuid()==0: sys.exit("Use your normal Fedora account.")
    hub=Path.home()/"DragonHub"
    src=hub/"DragonBox/Alpha001-local/source"
    cpp=src/"src/VBox/Main/src-client/ConsoleImpl.cpp"
    if not cpp.is_file() or cpp.is_symlink() or not (src/"env.sh").is_file():
        sys.exit("Expected the existing configured Alpha001-local source.")
    lock=(hub/".dragonbox-alpha001.lock").open("a")
    fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    original=cpp.read_bytes()
    report=Path(tempfile.mkdtemp(prefix="Fix01-",dir=src.parent))
    print("Report",report,flush=True)
    if digest(original)==BEFORE:
        updated=patch(original)
        if digest(updated)!=AFTER: sys.exit("Patch mismatch")
        (report/"ConsoleImpl.cpp.original").write_bytes(original)
        with tempfile.NamedTemporaryFile(dir=cpp.parent,delete=False) as f:
            f.write(updated)
        os.chmod(f.name,cpp.stat().st_mode & 0o777)
        os.replace(f.name,cpp)
    elif digest(original)!=AFTER:
        sys.exit("Unrecognised local changes. Source preserved.")
    print("Verified both storage lookup guards. Resuming with one job.",flush=True)
    cmd = """
set -eo pipefail
export KBUILD_PATH="$PWD/kBuild/kBuild"
export PATH="$KBUILD_PATH/bin/linux.amd64:$PATH"
source ./env.sh
"$PWD/kBuild/kBuild/bin/linux.amd64/kmk" -j1 KBUILD_TYPE=release
test -x out/linux.amd64/release/bin/VBoxManage
test -x out/linux.amd64/release/bin/VirtualBox
"""
    with (report/"build.log").open("w") as log:
        with subprocess.Popen(["nice","-n","15","bash","-c",cmd],cwd=src,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,errors="replace") as p:
            for line in p.stdout:
                log.write(line)
                print(line,end="",flush=True)
            rc=p.wait()
    print("Build exit",rc,"Log",report/"build.log")
    if rc: sys.exit(rc)
    print("PASS release build and executable checks. VM launch untested.")
if __name__=="__main__":main()
