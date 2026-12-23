#!/usr/bin/env python3
"""Resume Alpha001-local. Allow the synthetic loader test's intentional relocation only."""
import fcntl, hashlib, os, shutil, subprocess, sys, tempfile
from pathlib import Path

BASE = '89b9588943fc502e19243fd844886d5f3db229bb'
FIX01 = '2c48ea14146839f431984e94f0085e014d59d9d49d505570956dd21005cf594a'
anchor = b" tstLdrObjR0_TEMPLATE = VBoxR0\n"
addition = b" # Fedora ld rejects the synthetic loader test's imported data relocation.\n tstLdrObjR0_LDFLAGS.linux.amd64 += -Wl,-z,notext\n"
def main():
    if os.geteuid()==0: sys.exit("Use your normal Fedora account.")
    hub=Path.home()/'DragonHub'
    root=hub/'DragonBox/Alpha001-local'
    src=root/'source'
    mk=src/'src/VBox/Runtime/testcase/Makefile.kmk'
    console=src/'src/VBox/Main/src-client/ConsoleImpl.cpp'
    if not (src/'env.sh').is_file() or not mk.is_file() or mk.resolve()!=mk:
        sys.exit("Expected the existing Alpha001-local build.")
    lock=(hub/'.dragonbox-alpha001.lock').open('a')
    fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    if hashlib.sha256(console.read_bytes()).hexdigest()!=FIX01:
        sys.exit("Fix01 not verified. No changes made.")
    original=mk.read_bytes()
    clean=original.replace(anchor+addition,anchor,1)
    blob=subprocess.check_output(['git','hash-object','--stdin'],input=clean).decode().strip()
    if blob!=BASE or clean.count(anchor)!=1:
        sys.exit("Unexpected testcase Makefile. Preserving local edits.")
    report=Path(tempfile.mkdtemp(prefix="Fix02-",dir=root))
    print("Report",report,flush=True)
    fixed=clean.replace(anchor,anchor+addition,1)
    if original!=fixed:
        shutil.copy2(mk,report/'Makefile.kmk.original')
        with tempfile.NamedTemporaryFile(dir=mk.parent,delete=False) as f:
            f.write(fixed)
        os.chmod(f.name,mk.stat().st_mode&0o777)
        os.replace(f.name,mk)
    print("Fix01 verified. Linker exception limited to Linux amd64 tstLdrObjR0.",flush=True)
    cmd="""
set -eo pipefail
export KBUILD_PATH="$PWD/kBuild/kBuild"
export PATH="$KBUILD_PATH/bin/linux.amd64:$PATH"
source ./env.sh
"$PWD/kBuild/kBuild/bin/linux.amd64/kmk" -j1 KBUILD_TYPE=release
test -s out/linux.amd64/release/obj/tstLdrObjR0/tstLdrObjR0.r0
test -x out/linux.amd64/release/bin/VBoxManage
test -x out/linux.amd64/release/bin/VirtualBox
"""
    with (report/'build.log').open('w') as log:
        with subprocess.Popen(['nice','-n','15','bash','-c',cmd],cwd=src,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,errors='replace') as p:
            for line in p.stdout:
                log.write(line)
                print(line,end='',flush=True)
            rc=p.wait()
    print("Build exit",rc,"Log",report/'build.log')
    if rc:sys.exit(rc)
    print("PASS build and artifact checks. Test execution and VM launch unverified.")
if __name__=='__main__':main()
