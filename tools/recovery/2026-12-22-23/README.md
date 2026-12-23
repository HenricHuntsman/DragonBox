# DragonBox Alpha001–007 recovery — 22–23 December 2026 (AEDT)

Preserve the earlier Fedora build, patch and branding helpers plus original artwork as chronological development history. The current approved Alpha007 Fix01 helper at tools/DragonBox-Alpha007-Fix01.py is already identical to the saved artifact (Git blob 593c452927507bab825a72a9ba6448a806f139a6); it is not duplicated or replaced. No upstream source, current logo, config, or license changes are made by this archive.

Recorded progress:
- Alpha001 local configuration and initial build; Fix01 storage lookup guards, VBoxC.so linked; an R0 synthetic loader test encountered a dynamic relocation link error.
- Alpha003–006 iterated the narrowly scoped build fixes, UI/desktop artwork and launcher work. Alpha006 Fix02 attempted a later build.
- Alpha006 Fix02 and Alpha007 logs record build exit 2: tstRTR0ThreadPreemption failed to link because of read-only dynamic relocations; Python development dependency warning also appeared.
- Main commit 113d8a21d7bd214f97547e695170b76c80b22c49 adds manager/Fedora icons and Alpha007 Fix01. Final native build or boot is not established by the available log.

The archived Python files pass parser syntax checks. They are historical snapshots and may modify an explicitly selected source tree when invoked; review arguments and prerequisites and test on an isolated checkout before using them. No launcher was executed here, no prebuilt binary is published. Preserve existing upstream license and attribution. Rerun the targeted loader/thread testcase and full Fedora build, then validate management UI and a disposable guest.
