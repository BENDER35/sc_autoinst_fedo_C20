# Guía didáctica: Autoinstalador Ubuntu → Fedora (`sc_autoinst_fedo_C20`)

[Español](README.md) · [English](README_EN.md) · [Bable/Asturianu](README_AST.md) · [Guía ES](GUIA_DIDACTICA.md) · [Guía EN](GUIA_DIDACTICA_EN.md) · [Guía AST](GUIA_DIDACTICA_AST.md)

## Oxetivu

Aprender a usar `autoinstall_fedora.sh` pasu a pasu, entender cada opción y comprobar el resultáu.

## Antes d’empezar

Instala en Fedora Linux les aplicaciones que estaban presentes en esti equipo (Ubuntu 26.04.1 LTS), usando equivalentes nativos cuando l’ paquete original non existe. non depende del entorno de escritorio: funciona igual en GNOME, KDE Plasma, XFCE, LXQt, sway, i3 o desde una terminal sin interfaz

## Pasu 1. Preparar l’entornu

```bash
git clone https://github.com/BENDER35/sc_autoinst_fedo_C20.git
cd sc_autoinst_fedo_C20
chmod +x autoinstall_fedora.sh
```

## Pasu 2. Probar de forma segura

Executa primero l’ayuda o’l modo simulación (si esiste) y llee la salida:

```bash
./autoinstall_fedora.sh --help
```

## Pasu 3. Executar un casu real

```bash
./autoinstall_fedora.sh --list
./autoinstall_fedora.sh --dry-run --report prueba
./autoinstall_fedora.sh --yes --report instalacion
./autoinstall_fedora.sh --category Navegacion,Comunicacion --dry-run
./autoinstall_fedora.sh --include-optional --enable-rpmfusion --dry-run
./autoinstall_fedora.sh --volume /mnt/datos --reserve-gb 30 --strict-space --dry-run
```

## Pasu 4. Comprobar

- Mira los ficheros xeneraos y la salida de terminal.
- Usa `git status` pa confirmar que nun hai cambeos inesperaos.
- Si da fallu, vuelve executar con `--help` y revisa los requisitos.

## Exercicios

1. Executa el script con cada opción principal y anota les diferencies.
2. Cambia un parámetru y esplica cómo cambia’l resultáu.
3. Restaura l’estáu inicial con `git checkout -- .`.

## Problemes habituales

| Síntoma | Aición |
|---|---|
| `Permission denied` | `chmod +x autoinstall_fedora.sh` |
| Falta un módulu de Python | `python3 -m pip install <módulu>` |
| L’espeyu nun sincroniza | Comprueba los secretos `GITLAB_TOKEN` / `GH_TOKEN` |

## Glosariu

- **script**: ficheru con instrucciones pa automatizar una xera.
- **espeyu**: copia idéntica del repositoriu n’otra plataforma.
- **dry-run**: simulación que nun cambia nada.

Pa más contestu: Instala en Fedora Linux las aplicaciones que estaban presentes en este equipo (Ubuntu 26.04.1 LTS), usando equivalentes nativos cuando el paquete original no existe. No depende del entorno de escritorio: funciona igual en GNOME, KDE Plasma, XFCE, LXQt, sway, i3 o desde una terminal sin interfaz.

## Apéndiz: Windows

1. Instala WSL2 con `wsl --install` y trabaya dende la distro Ubuntu.
2. Pa sincronizar espeyos dende PowerShell, define `GITLAB_TOKEN` o `GH_TOKEN` y executa’l `.ps1` correspondiente en `scripts/`.
3. Comprueba’l resultáu con `git status` y `git ls-remote` en dambes plataformes.


## Apéndiz: Android

1. Instala Termux dende F-Droid (non de Google Play) y executa `pkg update && pkg install git openssh`.
2. Clona’l repositoriu: `git clone <url> && cd <repo>`.
3. Pa sincronizar espeyos dende’l móvil, define `GITLAB_TOKEN` o `GH_TOKEN` y executa `scripts/mirror-to-gitlab.termux.sh` o `scripts/mirror-to-github.termux.sh`.
4. Comprueba con `git status`, `git ls-remote` y viendo los cambios na otra plataforma.


## Apéndiz: versión de Windows (.NET)

1. Instala’l SDK de .NET 10 y abre PowerShell en `dotnet/MirrorNet`.
2. Compila con `dotnet publish -c Release -r win-x64 --self-contained false`.
3. Define `GITLAB_TOKEN` o `GH_TOKEN` y executa `MirrorNet.exe --to=gitlab` o `--to=github`.
4. El programa comprueba cada códigu de salida de `git` y avisa si da fallu daqué.
