# Banlumo GZ0611V1 integration resources

The [Banlumo GZ0611V1](https://www.banlumo.com/#product-gz0611v1) is a five-finger dexterous hand with 6 active degrees of freedom and 11 joints. This repository provides C/C++ and ROS 2 integration resources.

[English brochure](https://www.banlumo.com/assets/gz0611v1-brochure-en.pdf) · [中文彩页](https://www.banlumo.com/assets/gz0611v1-brochure-zh.pdf)

For OEM or ODM projects, contact Banlumo to discuss the minimum initial order quantity and custom development requirements.

**Development source preview — not a standalone, tested SDK.**

## Contact Banlumo

For product selection and technical coordination: **hello@banlumo.com** · https://www.banlumo.com/

GZ0611V1 is the current commercial designation. Confirm the exact configuration, left/right side, hardware revision, firmware and matching software with Banlumo. RH6 is the source package designation; it is not proof of compatibility with the GZ0611V1 commercial product. No hardware or production performance has been validated by Banlumo.

## Contents

ROS 2 controller/kinematics sources, command and feedback interfaces, launch files and model descriptions from explicitly Apache-licensed packages. Runtime package names and protocols are preserved.

## Important build limitations

The upstream CMake build expects separately supplied vendor shared libraries and headers. They are **not included** because their redistribution terms have not been established. CAD meshes and unrelated folders are also omitted. A full workspace build will require those prerequisites; model visuals may be unavailable. Do not describe this repository as plug-and-play or ready for hardware use.

Run offline structural checks without importing or launching controllers:

```bash
python3 tools/validate_source.py
```

Do not run a motion test until wiring, mounting, supply, command units, current/force limits, feedback and stopping arrangements have been confirmed for the exact unit. See [integration checklist](docs/INTEGRATION.md).

## ROS 1

Public ROS 1 resources exist, but their full license notices and configuration mapping require clarification. ROS 1 code is not mirrored in this release. Contact Banlumo to discuss a ROS 1 requirement; availability and tested compatibility are not promised.

## License and provenance

Imported packages explicitly declare Apache License 2.0 in package.xml. Only that declared package scope is used; no license is inferred for the entire upstream repository. See [LICENSE](LICENSE), [NOTICE](NOTICE) and [UPSTREAM.json](UPSTREAM.json). Banlumo changes are listed in [CHANGELOG.md](CHANGELOG.md). Third-party dependencies and separately obtained binaries retain their own licenses.
