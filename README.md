<img src="DragonBox.png" alt="DragonBox" width="144">

# DragonBox · Alpha007

DragonBox is an independently maintained desktop virtualisation project based on
[VirtualBox](https://github.com/VirtualBox/virtualbox) at `9bdaee977652`.
The first build targets Fedora 45 on x86_64. This is an experimental source
tree. Existing binary names, driver names and interfaces remain in place.

## Fedora status · Alpha007 Fix01

The Manager Home page, About text, VM creation messages and application icons now use DragonBox branding. The service and GUI USB permission messages use matching English text. The upstream manual is still linked. All work is experimental.

The recorded Fedora run stopped while linking the thread preemption test. The [incremental helper](tools/DragonBox-Alpha007-Fix01.py) retains the two earlier test workarounds and covers that failure. Its next retry is limited to the same relocation signature in the remaining thread test. These exceptions allow text relocations in individual test modules. They do not change global compiler policy. Full Fedora build, kernel driver operation and guest startup still need verification.

### Resume an existing configured checkout

Run these commands from the repository root as your regular user. The first command inspects the build. The second can update source files, rebuild with one job and install a user launcher after artifact checks. Back up any custom artwork first. The helper expects a configured x86-64 Fedora checkout and an existing ~/DragonHub directory.

```bash
python3 tools/DragonBox-Alpha007-Fix01.py --source "$PWD"
python3 tools/DragonBox-Alpha007-Fix01.py --source "$PWD" --build --launcher
```

The helper keeps the local testcase Makefile and prints its report location. It can apply the earlier ConsoleImpl.cpp fix to the recognised original file. It checks for Emberwing independently. Browser menu edits require the separate --emberwing-menu option.

## Initial configuration on Fedora

Use a fresh checkout to keep existing builds and artwork intact.

```bash
git clone --recurse-submodules https://github.com/HenricHuntsman/DragonBox.git
cd DragonBox
bash build-alpha001.sh
```

If the initial build fails on a listed test after configuration, use the incremental helper above.

The older optional fedora-alpha001.sh launcher checks for a local kBuild mirror in `~/DragonHub/Backups/DragonBox/kbuild.git`.
It can resize the original DragonBox logo from `~/Downloads/alpha011.png` with
Python Pillow. The optional `--publish-logo` flag commits only the selected
artwork and attempts a fast-forward push to this project's main branch
before compiling. Use it only from a fresh checkout with the intended artwork.
Run `bash build-alpha001.sh` for subsequent builds without preparing artwork.

The [Fedora workflow](.github/workflows/dragonbox-fedora.yml) lists the build
dependencies. For an existing clone, run `git submodule sync --recursive` and
`git submodule update --init --recursive` after updating the main branch.
The [kBuild repository](https://github.com/HenricHuntsman/kBuild) supplies the
pinned tools. The build uses one job and skips makeself packaging.

Each run writes a new `alpha001-log.*/build.log`. Check `configure.log` for
dependency failures. A successful build checks for VBoxManage and VirtualBox
in `out/linux.amd64/release/bin/`. It does not install drivers or start a VM.

## Project resources

Report DragonBox problems in [Issues](https://github.com/HenricHuntsman/DragonBox/issues).
Remove private information from logs before sharing. The
[upstream manual](https://www.virtualbox.org/manual/) describes the original
software. Upstream support does not cover this independent project.

## License

The correct copyright notice format for both documentation and software is

    Copyright (C) [year-]year Oracle and/or its affiliates.

    This file is part of VirtualBox base platform packages, as
    available from https://www.virtualbox.org.

    This program is free software; you can redistribute it and/or
    modify it under the terms of the GNU General Public License
    as published by the Free Software Foundation, in version 3 of the
    License.

    This program is distributed in the hope that it will be useful, but
    WITHOUT ANY WARRANTY; without even the implied warranty of
    MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the GNU
    General Public License for more details.

    You should have received a copy of the GNU General Public License
    along with this program; if not, see <https://www.gnu.org/licenses>.

You must include the year the content was first released (on any platform) and
the most recent year in which it was revised:

    Copyright (C) 2025 Oracle and/or its affiliates.

Released under the GNU General Public License v3.0 as shown at
[COPYING](./COPYING) which contains clarifications regarding allowed licenses
for other code using parts of the project which are covered by multiple
licenses.

