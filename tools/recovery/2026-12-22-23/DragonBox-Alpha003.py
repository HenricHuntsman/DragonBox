#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""DragonBox Alpha003 branding. Inspect by default. --build resumes the existing Fedora release build."""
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

BRANDING=b'diff --git a/src/VBox/Frontends/VirtualBox/src/VBoxAboutDlg.cpp b/src/VBox/Frontends/VirtualBox/src/VBoxAboutDlg.cpp\nindex 1ee77c4..72d82b7 100644\n--- a/src/VBox/Frontends/VirtualBox/src/VBoxAboutDlg.cpp\n+++ b/src/VBox/Frontends/VirtualBox/src/VBoxAboutDlg.cpp\n@@ -103,11 +103,11 @@ void VBoxAboutDlg::paintEvent(QPaintEvent *)\n \n void VBoxAboutDlg::sltRetranslateUI()\n {\n-    setWindowTitle(tr("VirtualBox - About"));\n+    setWindowTitle(tr("DragonBox - About"));\n \n     if (m_pLabel)\n     {\n-        const QString strAboutText = tr("VirtualBox Graphical User Interface");\n+        const QString strAboutText = tr("DragonBox Graphical User Interface");\n #ifdef VBOX_BLEEDING_EDGE\n         const QString strVersionText = "EXPERIMENTAL build %1 - " + QString(VBOX_BLEEDING_EDGE);\n #else\ndiff --git a/src/VBox/Frontends/VirtualBox/src/globals/UIActionPool.cpp b/src/VBox/Frontends/VirtualBox/src/globals/UIActionPool.cpp\nindex 229b79a..348dd6d 100644\n--- a/src/VBox/Frontends/VirtualBox/src/globals/UIActionPool.cpp\n+++ b/src/VBox/Frontends/VirtualBox/src/globals/UIActionPool.cpp\n@@ -456,7 +456,7 @@ protected:\n     virtual void retranslateUi() RT_OVERRIDE\n     {\n #ifdef VBOX_WS_MAC\n-        setName(QApplication::translate("UIActionPool", "&VirtualBox"));\n+        setName(QApplication::translate("UIActionPool", "&DragonBox"));\n #else\n         setName(QApplication::translate("UIActionPool", "&File"));\n #endif\n@@ -1092,7 +1092,7 @@ protected:\n     /** Handles translation event. */\n     virtual void retranslateUi() RT_OVERRIDE\n     {\n-        setName(QApplication::translate("UIActionPool", "&About VirtualBox..."));\n+        setName(QApplication::translate("UIActionPool", "&About DragonBox..."));\n         setStatusTip(QApplication::translate("UIActionPool", "Display a window with product information"));\n     }\n };\ndiff --git a/src/VBox/Frontends/VirtualBox/src/globals/UIMessageCenter.cpp b/src/VBox/Frontends/VirtualBox/src/globals/UIMessageCenter.cpp\nindex ee3c2a1..02429a4 100644\n--- a/src/VBox/Frontends/VirtualBox/src/globals/UIMessageCenter.cpp\n+++ b/src/VBox/Frontends/VirtualBox/src/globals/UIMessageCenter.cpp\n@@ -141,10 +141,10 @@ void UIMessageCenter::prepare()\n      * Please make sure they corresponds to the strings coming from Main one-by-one symbol! */\n     tr("Could not load the Host USB Proxy Service (VERR_FILE_NOT_FOUND). "\n        "The service might not be installed on the host computer");\n-    tr("VirtualBox is not currently allowed to access USB devices.  "\n+    tr("DragonBox is not currently allowed to access USB devices.  "\n        "You can change this by adding your user to the \'vboxusers\' group.  "\n        "Please see the user guide for a more detailed explanation");\n-    tr("VirtualBox is not currently allowed to access USB devices.  "\n+    tr("DragonBox is not currently allowed to access USB devices.  "\n        "You can change this by allowing your user to access the \'usbfs\' folder and files.  "\n        "Please see the user guide for a more detailed explanation");\n     tr("The USB Proxy Service has not yet been ported to this host");\ndiff --git a/src/VBox/Frontends/VirtualBox/src/main.cpp b/src/VBox/Frontends/VirtualBox/src/main.cpp\nindex c378763..8aa621f 100644\n--- a/src/VBox/Frontends/VirtualBox/src/main.cpp\n+++ b/src/VBox/Frontends/VirtualBox/src/main.cpp\n@@ -567,7 +567,7 @@ extern "C" DECLEXPORT(int) TrustedMain(int argc, char **argv, char ** /*envp*/)\n         uint32_t const uNativeArch = RTSystemGetNativeArch();\n         if (uNativeArch != RT_ARCH_VAL && uNativeArch != 0)\n         {\n-            QString strMsg = QApplication::tr("This VirtualBox application was built for a different CPU architecture (<b>%1</b>) than the host (<b>%2</b>). Please reinstall.")\n+            QString strMsg = QApplication::tr("This DragonBox application was built for a different CPU architecture (<b>%1</b>) than the host (<b>%2</b>). Please reinstall.")\n                                               .arg(RTArchValToString(RT_ARCH_VAL))\n                                               .arg(RTArchValToString(uNativeArch));\n             QMessageBox::critical(0, QApplication::tr("Mismatching CPU Architecture"),\n@@ -759,7 +759,7 @@ int main(int argc, char **argv, char **envp)\n # endif\n \n         /* Prepare the error-message: */\n-        QString strTitle = QApplication::tr("VirtualBox - Runtime Error");\n+        QString strTitle = QApplication::tr("DragonBox - Runtime Error");\n         QString strText = "<html>";\n         switch (rc)\n         {\n@@ -915,7 +915,7 @@ extern "C" DECLEXPORT(void) TrustedError(const char *pszWhere, SUPINITOP enmWhat\n     strText += "</html>";\n \n     /* Create and show the error message-box: */\n-    QMessageBox::critical(0, QApplication::tr("VirtualBox - Error In %1").arg(pszWhere), strText);\n+    QMessageBox::critical(0, QApplication::tr("DragonBox - Error In %1").arg(pszWhere), strText);\n \n     qFatal("%s", strText.toUtf8().constData());\n }\ndiff --git a/src/VBox/Frontends/VirtualBox/src/wizards/newvm/UIWizardNewVMNameOSTypePage.cpp b/src/VBox/Frontends/VirtualBox/src/wizards/newvm/UIWizardNewVMNameOSTypePage.cpp\nindex 83748be..e1d3f4d 100644\n--- a/src/VBox/Frontends/VirtualBox/src/wizards/newvm/UIWizardNewVMNameOSTypePage.cpp\n+++ b/src/VBox/Frontends/VirtualBox/src/wizards/newvm/UIWizardNewVMNameOSTypePage.cpp\n@@ -616,7 +616,7 @@ void UIWizardNewVMNameOSTypePage::updateInfoLabel()\n     if (m_pNameAndSystemEditor->ISOImagePath().isEmpty())\n         strMessage = UIWizardNewVM::tr("No ISO image is selected, the guest OS will need to be installed manually.");\n     else if (pWizard->detectedOSTypeId().isEmpty())\n-        strMessage = UIWizardNewVM::tr("VirtualBox can\'t install an OS from the selected ISO. OS cannot be determined, the guest OS will need to be installed manually.");\n+        strMessage = UIWizardNewVM::tr("DragonBox can\'t install an OS from the selected ISO. OS cannot be determined, the guest OS will need to be installed manually.");\n     else if (!pWizard->detectedOSTypeId().isEmpty())\n     {\n         QString strType = gpGlobalSession->guestOSTypeManager().getDescription(pWizard->detectedOSTypeId());\n@@ -632,7 +632,7 @@ void UIWizardNewVMNameOSTypePage::updateInfoLabel()\n         else\n             strMessage = UIWizardNewVM::tr("Detected OS type: %1. %2")\n                                            .arg(strType)\n-                                           .arg(UIWizardNewVM::tr("VirtualBox will install the OS using an unattended installation when the VM is created. "\n+                                           .arg(UIWizardNewVM::tr("DragonBox will install the OS using an unattended installation when the VM is created. "\n                                                                   "Supply the required information in the following steps."));\n     }\n \n'

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--source',type=P,help='Choose a configured DragonBox source directory')
    ap.add_argument('--build',action='store_true')
    ap.add_argument('--launcher',action='store_true',help='Install a separate user application entry after build')
    ap.add_argument('--undo-branding',action='store_true',help='Reverse only the GUI patch and rebuild with --build')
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
    def apply(reverse,check):
        cmd=['git','apply','--whitespace=nowarn']
        if check: cmd.append('--check')
        if reverse: cmd.append('--reverse')
        return subprocess.run(cmd+['-'],input=BRANDING,cwd=root,capture_output=True)
    reverse=args.undo_branding
    test=apply(reverse,True)
    if test.returncode and apply(not reverse,True).returncode:
        sys.exit('GUI source diverged. No changes made. '+test.stderr.decode(errors='replace'))
    print('GUI branding', 'already in requested state' if test.returncode else ('rollback pending' if reverse else 'update pending'))
    if not args.build: return
    report=P(tempfile.mkdtemp(dir=hub,prefix='DragonBox-Alpha003-'))
    print('Report',report,flush=True)
    (report/'source.txt').write_text(f'{root}\n{rev}\nkBuild {pin}\n')
    (report/'branding.patch').write_bytes(BRANDING)
    if test.returncode==0:
        for line in BRANDING.decode().splitlines():
            if line.startswith('--- a/'):
                rel=line[6:]
                p=root/rel
                require(p.resolve()==p,'Unexpected link in GUI path')
                backup=report/'before'/rel
                backup.parent.mkdir(parents=True,exist_ok=True)
                shutil.copy2(p,backup)
        result=apply(reverse,False)
        require(result.returncode==0,result.stderr.decode(errors='replace'))
    require(apply(not reverse,True).returncode==0,'GUI verification failed')
    print('GUI source verified. Starting single-job build.',flush=True)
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
