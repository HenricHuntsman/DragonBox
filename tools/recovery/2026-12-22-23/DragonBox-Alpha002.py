#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""DragonBox Alpha002. Inspect by default. --build resumes the existing Fedora release build."""
import argparse, fcntl, hashlib, os, shutil, subprocess, sys, tempfile
from pathlib import Path as P
BASE = '89b9588943fc502e19243fd844886d5f3db229bb'
FIX01 = '2c48ea14146839f431984e94f0085e014d59d9d49d505570956dd21005cf594a'
anchor = b" tstLdrObjR0_TEMPLATE = VBoxR0\n"
addition = b" # Fedora ld rejects the synthetic loader test's imported data relocation.\n tstLdrObjR0_LDFLAGS.linux.amd64 += -Wl,-z,notext\n"

PIN='796fb76dfbe4f806d37d30ac0ac1a05ef9f425ff'
OLD='2a7187fa3cb922c7ae9177a8e9673d0cc7781cc0889b1b6dc1b5fed133a2c4aa'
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

def require(ok,msg):
    if not ok: raise SystemExit(msg)

def git(root,*args):
    return subprocess.check_output(['git','-C',root,*args],text=True).strip()

def write(path,data):
    path.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent,delete=False) as f:
        f.write(data)
    os.chmod(f.name,path.stat().st_mode & 0o777 if path.exists() else 0o644)
    os.replace(f.name,path)

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--source',type=P,help='Choose a configured DragonBox source directory')
    ap.add_argument('--build',action='store_true')
    ap.add_argument('--launcher',action='store_true',help='Install a separate user application entry after build')
    args=ap.parse_args()
    require(not args.launcher or args.build,'Use --launcher together with --build')
    require(os.geteuid()!=0,'Run as your normal Fedora user')
    hub=P.home()/'DragonHub'
    roots=[args.source] if args.source else [hub/'DragonBox/Alpha001-local/source',hub/'DragonBox-Alpha001']
    ready=[p.resolve() for p in roots if (p/'env.sh').is_file()]
    for p in roots: print(p,'configured' if (p/'env.sh').is_file() else 'missing env.sh')
    require(ready,'No configured checkout. Finish Alpha001 configuration first.')
    root=ready[0]
    print('Selected',root,'(use --source to override)')
    lock=(hub/'.dragonbox-alpha001.lock').open('a') if args.build else None
    if lock: fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    kb=root/'kBuild'
    require(git(root,'rev-parse','--show-toplevel')==str(root),'Wrong checkout root')
    rev=git(root,'rev-parse','HEAD')
    pin=git(root,'rev-parse','HEAD:kBuild')
    print('DragonBox',rev,'kBuild',pin)
    require(pin==PIN==git(kb,'rev-parse','HEAD'),'Unexpected kBuild revision. No checkout changed.')
    require(not git(kb,'status','--porcelain','--untracked-files=no'),'Review kBuild edits first')
    require(os.access(kb/'kBuild/bin/linux.amd64/kmk',os.X_OK),'Missing executable kmk')
    config=(root/'Config.kmk').read_text()
    require('VBOX_PRODUCT      = DragonBox' in config,'DragonBox branding missing. Check your source selection.')
    cpp=root/'src/VBox/Main/src-client/ConsoleImpl.cpp'
    mk=root/'src/VBox/Runtime/testcase/Makefile.kmk'
    for p in (cpp,mk): require(p.resolve()==p,'Refusing symlink '+str(p))
    c,m=cpp.read_bytes(),mk.read_bytes()
    fixed=patch(c) if digest(c)==OLD else c
    require(digest(fixed)==FIX01,'Unrecognised ConsoleImpl.cpp. Local edits preserved.')
    clean=m.replace(anchor+addition,anchor,1)
    blob=subprocess.check_output(['git','hash-object','--stdin'],input=clean).decode().strip()
    require(blob==BASE and clean.count(anchor)==1,'Unrecognised testcase Makefile. Local edits preserved.')
    changes=[(cpp,c,fixed),(mk,m,clean.replace(anchor,anchor+addition,1))]
    for p,x,y in changes: print(p.name,'already fixed' if x==y else 'pending')
    if not args.build: return
    report=P(tempfile.mkdtemp(dir=hub,prefix='DragonBox-Alpha002-'))
    print('Report',report,flush=True)
    (report/'source.txt').write_text(f'{root}\n{rev}\nkBuild {pin}\n')
    for p,x,y in changes:
        if x!=y:
            require(p.read_bytes()==x,'Source changed during inspection')
            shutil.copy2(p,report/(p.name+'.before'))
            write(p,y)
    cmd='''set -eo pipefail
export KBUILD_PATH="$PWD/kBuild/kBuild"
export PATH="$KBUILD_PATH/bin/linux.amd64:$PATH"
source ./env.sh
exec "$KBUILD_PATH/bin/linux.amd64/kmk" -j1 KBUILD_TYPE=release'''
    with (report/'build.log').open('w') as log:
        result=subprocess.Popen(['nice','-n','15','bash','-c',cmd],cwd=root,stdout=log,stderr=subprocess.STDOUT,pass_fds=(lock.fileno(),))
        while True:
            try:
                result.wait(timeout=30)
                break
            except subprocess.TimeoutExpired:
                print('Building, log bytes',log.tell(),flush=True)
    print('Build exit',result.returncode,report/'build.log')
    if result.returncode:
        from collections import deque
        with (report/'build.log').open(errors='replace') as log: print(''.join(deque(log,30)))
        sys.exit(result.returncode)
    release=root/'out/linux.amd64/release'
    gui=release/'bin/VirtualBox'
    with (report/'artifacts.txt').open('w') as log:
        for p in [gui,release/'bin/VBoxManage',release/'obj/tstLdrObjR0/tstLdrObjR0.r0']:
            require(p.is_file() and p.stat().st_size and (p.suffix=='.r0' or os.access(p,os.X_OK)),'Missing or invalid '+str(p))
            print(digest(p.read_bytes()),p,file=log)
    print('Release artifacts checked. VM startup remains untested.')
    if args.launcher:
        icon=root/'src/VBox/Artwork/OSE/virtualbox-128px.png'
        require(icon.is_file() and icon.read_bytes().startswith(b'\x89PNG\r\n\x1a\n'),'Expected the existing Alpha001 artwork')
        require(not any(x in str(root) for x in '\n\r"$`\\%'),'Unsupported launcher path')
        dest=P(os.environ.get('XDG_DATA_HOME') or P.home()/'.local/share')/'applications/io.github.HenricHuntsman.DragonBox.desktop'
        entry=f"""[Desktop Entry]
Type=Application
Name=DragonBox
Comment=DragonBox local release build
Exec="{gui}"
Icon={icon}
Terminal=false
Categories=System;Emulator;
X-DragonBox-Managed=Alpha002
"""
        require(not dest.is_symlink() and (not dest.exists() or dest.read_text()==entry),'Existing custom launcher preserved')
        candidate=report/dest.name
        candidate.write_text(entry)
        if shutil.which('desktop-file-validate'):subprocess.run(['desktop-file-validate',candidate],check=True)
        write(dest,entry.encode())
        print('Application menu entry',dest)
if __name__=='__main__':
    try: main()
    except (OSError,subprocess.CalledProcessError) as exc:sys.exit(str(exc))
