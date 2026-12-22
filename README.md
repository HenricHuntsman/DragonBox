# DragonBox Alpha001

DragonBox is an independently maintained desktop virtualisation project based on
[VirtualBox](https://github.com/VirtualBox/virtualbox) at `9bdaee977652`.
The first build targets Fedora 45 on x86_64. This is an experimental source
tree. Existing binary names, driver names and interfaces remain in place.

## Build on Fedora

Use a fresh checkout to keep existing builds and artwork intact.

```bash
git clone --recurse-submodules https://github.com/HenricHuntsman/DragonBox.git
cd DragonBox
bash build-alpha001.sh
```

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

