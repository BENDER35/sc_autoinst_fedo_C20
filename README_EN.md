# Autoinstalador Ubuntu → Fedora (`sc_autoinst_fedo_C20`)

[Español](README.md) · [English](README_EN.md) · [Bable/Asturianu](README_AST.md) · [Guía ES](GUIA_DIDACTICA.md) · [Guía EN](GUIA_DIDACTICA_EN.md) · [Guía AST](GUIA_DIDACTICA_AST.md)

> Documentation available in Spanish, English and Asturian (bable).

## Description

Instala en Fedora Linux las aplicaciones que estaban presentes en este equipo (Ubuntu 26.04.1 LTS), usando equivalentes nativos cuando el paquete original no existe. No depende del entorno de escritorio: funciona igual en GNOME, KDE Plasma, XFCE, LXQt, sway, i3 o desde una terminal sin interfaz

## Main files

- `autoinstall_fedora.sh`
- `tools/inventory_linux.sh`
- `tools/verify_catalog.py`


## Requirements

- Git and a Bash terminal (Linux, macOS or WSL).
- Python 3 or PowerShell depending on the script.
- Execute permission: `chmod +x *.sh`.

## Installation

```bash
git clone https://github.com/BENDER35/sc_autoinst_fedo_C20.git
cd sc_autoinst_fedo_C20
chmod +x *.sh scripts/*.sh 2>/dev/null || true
```

## Usage

```bash
./autoinstall_fedora.sh --list
./autoinstall_fedora.sh --dry-run --report prueba
./autoinstall_fedora.sh --yes --report instalacion
./autoinstall_fedora.sh --category Navegacion,Comunicacion --dry-run
./autoinstall_fedora.sh --include-optional --enable-rpmfusion --dry-run
./autoinstall_fedora.sh --volume /mnt/datos --reserve-gb 30 --strict-space --dry-run
```

Run `--help` to see the actual options.

## Automatic mirror

Bidirectional synchronization GitHub ↔ GitLab using GitHub Actions and GitLab CI. Tokens are stored as secrets (`GITLAB_TOKEN` on GitHub, `GH_TOKEN` on GitLab).

- GitHub: `BENDER35/sc_autoinst_fedo_C20`
- GitLab: `BENDER_5000/sc_autoinst_fedo_C20`

To force a manual sync, run `scripts/mirror-to-gitlab.sh` or `scripts/mirror-to-github.sh`.

## License

See the `LICENSE` file in the repository.

## Windows usage

- **WSL2 (recommended):** run `wsl --install`, open Ubuntu and use the `.sh` scripts as on Linux.
- **Native PowerShell:** the mirror scripts have `.ps1` versions in `scripts/`:

```powershell
$env:GITLAB_TOKEN = "your-gitlab-token"
.\scripts\mirror-to-gitlab.ps1
$env:GH_TOKEN = "your-github-token"
.\scripts\mirror-to-github.ps1
```

- If the main script is Bash-only, run it from WSL or Git Bash.


## Android usage

- **Termux (recommended):** install Termux from F-Droid, run `pkg update && pkg install git openssh`, then clone the repository with `git clone <url>`.
- **Termux mirror scripts:** available in `scripts/` with the `.termux.sh` suffix:

```bash
export GITLAB_TOKEN="your-gitlab-token"
./scripts/mirror-to-gitlab.termux.sh
export GH_TOKEN="your-github-token"
./scripts/mirror-to-github.termux.sh
```

- The original `.sh` scripts also work in Termux. If a tool needs a desktop environment, use `proot-distro install ubuntu`.


## Windows (.NET) version

The mirror is also implemented in C#/.NET 10 under `dotnet/MirrorNet`:

```powershell
cd dotnet\MirrorNet
dotnet publish -c Release -r win-x64 --self-contained false
$env:GITLAB_TOKEN = "your-gitlab-token"
.\bin\Release\net10.0\win-x64\publish\MirrorNet.exe --to=gitlab
$env:GH_TOKEN = "your-github-token"
.\bin\Release\net10.0\win-x64\publish\MirrorNet.exe --to=github
```

Target repositories are preconfigured in `mirror.json`; you can also pass `--repo=owner/name.git`.
