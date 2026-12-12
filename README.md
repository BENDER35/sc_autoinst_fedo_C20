# Mirror Status
- GitHub: https://github.com/BENDER35/sc_autoinst_fedo_C20
- GitLab: https://gitlab.com/BENDER_5000/sc_autoinst_fedo_C20

This project is mirrored between GitHub and GitLab for backup and accessibility.


Instala en **Fedora Linux** las aplicaciones que estaban presentes en este
equipo (Ubuntu 26.04.1 LTS), usando equivalentes nativos cuando el paquete
original no existe. **No depende del entorno de escritorio**: funciona igual en
GNOME, KDE Plasma, XFCE, LXQt, sway, i3 o desde una terminal sin interfaz
gráfica.

**Idiomas:** [Español](docs/GUIA-DIDACTICA-ES.md) · [English](docs/GUIDE-EN.md) · [Asturianu](docs/GUIDA-DIDACTICA-AST.md)

**Espejos:** [GitHub](https://github.com/BENDER35/sc_autoinst_fedo_C20) · [GitLab](https://gitlab.com/BENDER_5000/sc_autoinst_fedo_C20) · [Cómo funciona el espejo](docs/MIRROR.md)

---

## Qué hace

1. **Inventario real.** [`inventory-linux.json`](inventory-linux.json) contiene
   lo instalado en el equipo de origen: 521 paquetes APT a petición, 25 snaps,
   54 Flatpaks, 248 entradas `.desktop`, 14 fórmulas de Linuxbrew y 13 paquetes
   pipx.
2. **Catálogo de equivalencias.** [`app-catalog.json`](app-catalog.json) reduce
   ese inventario a 206 aplicaciones de usuario y las mapea a paquetes `dnf`,
   aplicaciones de Flathub o acciones manuales.
3. **Inspección de disco.** Lee `lsblk` y `df`, muestra el disco físico, su
   tamaño en GB, cada partición y el espacio libre de la partición elegida.
4. **Comprobación de instalabilidad.** Consulta `dnf list --available` y
   `flatpak remote-ls` para saber qué paquetes existen realmente, Los que no
   existen se marcan `no-disponible` con una nota con alternativas.
5. **Plan con espacio.** Aplica una reserva de 15 GB por defecto, suma el
   tamaño instalado estimado y descarta lo que no cabe (`sin-espacio`).
6. **Instalación por lotes.** Instala los RPM con `dnf` y las apps con
   `flatpak`. Si un lote falla, reintenta paquete por paquete para aislar el
   fallo. Nunca borra nada.
7. **Informes.** Escribe `BASE.json`, `BASE.log` y `BASE.tsv`.

## Requisitos

- Fedora Linux (cualquier *spin*; también funciona en modo texto).
- `python3` (se instala automáticamente con `dnf` si falta).
- Conexión a Internet para consultar los repositorios y Flathub.
- Permisos de `sudo` para instalar paquetes RPM.
- Flatpak se instala automáticamente salvo que se use `--no-flatpak`.

## Uso rápido

```bash
# Ver las 206 aplicaciones del catálogo
./autoinstall_fedora.sh --list

# Ver disco, particiones, disponibilidad y plan SIN instalar nada
./autoinstall_fedora.sh --dry-run --report prueba

# Instalar todo lo que quepa (deja 15 GB libres)
./autoinstall_fedora.sh --yes --report instalacion

# Solo navegación y comunicación, en simulación
./autoinstall_fedora.sh --category Navegacion,Comunicacion --dry-run

# Incluir los 6 elementos grandes (TeX Live, Steam, .NET, Wine, ffmpeg...)
./autoinstall_fedora.sh --include-optional --enable-rpmfusion --dry-run

# Verificar otra partición y abortar si algo no cabe
./autoinstall_fedora.sh --volume /mnt/datos --reserve-gb 30 --strict-space --dry-run
```

### Parámetros

| Parámetro | Descripción |
|---|---|
| `--catalog RUTA` | Catálogo JSON (por defecto `app-catalog.json`). |
| `--volume RUTA` | Partición a comprobar (por defecto `/`). |
| `--reserve-gb N` | GB que se dejan libres para el sistema (15 por defecto). |
| `--category A,B` | Filtrar categorías; se puede repetir. |
| `--exclude ID,ID` | Omitir IDs concretos; se puede repetir. |
| `--include-optional` | Incluir entradas grandes/opcionales. |
| `--dry-run` | Simular: muestra disco y plan, no instala. |
| `--list` | Listar el catálogo y salir. |
| `--yes` | Sin preguntas interactivas. |
| `--force` | Reinstalar lo ya detectado. |
| `--strict-space` | Abortar si alguna entrada no cabe. |
| `--no-flatpak` | No instalar ni usar Flatpak. |
| `--no-verify` | No consultar repositorios (útil sin red; asume disponible). |
| `--enable-rpmfusion` | Habilita RPM Fusion Free/Nonfree antes de instalar. |
| `--report BASE` | Escribe `BASE.json`, `BASE.log` y `BASE.tsv`. |
| `--max-batch N` | Paquetes por lote (20 por defecto). |

Código de salida: `0` correcto · `2` fallos de instalación o falta de espacio con
`--strict-space` · `3` requisito no cumplido.

## Formato del catálogo

```json
{
  "id": "vlc",
  "name": "VLC media player",
  "origin": "APT: vlc",
  "fedoraName": "VLC media player",
  "category": "Multimedia",
  "action": "install",
  "sizeMB": 250,
  "dnf": ["vlc"],
  "flatpak": null,
  "arch": "any",
  "optional": false,
  "notes": ""
}
```

- `action`: `install` (instalar), `native` (Fedora ya lo aporta), `manual`
  (necesita repo externo o intervención), `skip` (no aplica o se sustituye).
- `sizeMB`: espacio **instalado** estimado, no tamaño de la descarga.
- `dnf`: lista de paquetes RPM. `flatpak`: ID de Flathub (o `null`).
- `optional`: solo se procesa con `--include-optional`.

Para regenerar el inventario en otra máquina:

```bash
bash tools/inventory_linux.sh inventory-linux.json
python3 tools/verify_catalog.py            # comprobación estructural del catálogo
```

## Independencia del escritorio

El script **nunca instala un entorno de escritorio ni paquetes específicos de
GNOME/KDE/XFCE para decidir qué apps poner**. Las aplicaciones gráficas se
instalan desde `dnf` o Flatpak y funcionan con cualquier DE o compositor. La
variable `XDG_CURRENT_DESKTOP` solo se usa informativamente en las guías; el
script no la consulta. Las entries marcadas como `native` son herramientas del
sistema (particionado, compresión, SSH, etc.) que no arrastran un DE.

## Equivalencias destacadas

| Equipo de origen | Fedora | Observación |
|---|---|---|
| Snap: Firefox/Thunderbird/Telegram | `dnf firefox thunderbird telegram-desktop` | Paquetes oficiales de Fedora. |
| Flatpak: Lutris, Bottles, DOSBox-X | Flathub | Independiente del escritorio. |
| Wine / CrossOver / Whisky | `wine` (RPM Fusion) o Bottles | `wine` es opcional; requiere `--enable-rpmfusion`. |
| GParted / parted / fdisk | `dnf gparted parted gdisk` | Sin DE requerido. |
| Timeshift | `dnf snapper` | Instantáneas Btrfs. |
| MacTeX | `texlive-scheme-full` | Muy grande; opcional. |
| AutoFirma / FNMT | manual | Solo hay JAR oficial de la FNMT. |
| Docker Desktop | manual | Alternativa Fedora: Podman. |

## Limitaciones

- Los paquetes de repositorios de terceros (Google Chrome, Brave, Opera,
  Signal, TeamViewer, AnyDesk, WARP, PowerShell, Windscribe...) se marcan
  `manual` porque Fedora no los distribuye. El catálogo indica cómo añadirlos.
- Las herramientas Python que en el equipo se instalaron con `pipx` se marcan
  `manual` con el comando `pipx install ...` correspondiente.
- Los tamaños son estimaciones orientativas; el espacio real depende de
  versiones y dependencias.

## Espejo y release

El repositorio se sincroniza automáticamente en ambos sentidos entre GitHub y
GitLab mediante GitHub Actions + GitLab CI. Detalles y verificación en
[`docs/MIRROR.md`](docs/MIRROR.md). Las releases se publican en GitHub con un
ZIP del árbol fuente.

## Licencia

MIT. Consulta [`LICENSE`](LICENSE).

## Uso en Windows

- **WSL2 (recomendado):** `wsl --install`, después abre Ubuntu y ejecuta los scripts `.sh` como en Linux.
- **PowerShell nativo:** los scripts de espejo tienen versión `.ps1` en `scripts/`:

```powershell
$env:GITLAB_TOKEN = "tu-token-de-gitlab"
.\scripts\mirror-to-gitlab.ps1
$env:GH_TOKEN = "tu-token-de-github"
.\scripts\mirror-to-github.ps1
```

- Si el script principal solo existe en Bash, ejecútalo desde WSL o Git Bash.


## Uso en Android

- **Termux (recomendado):** instala Termux desde F-Droid y ejecuta `pkg update && pkg install git openssh`; después clona el repositorio con `git clone <url>`.
- **Scripts de espejo para Termux:** están en `scripts/` con el sufijo `.termux.sh`:

```bash
export GITLAB_TOKEN="tu-token-de-gitlab"
./scripts/mirror-to-gitlab.termux.sh
export GH_TOKEN="tu-token-de-github"
./scripts/mirror-to-github.termux.sh
```

- Los scripts `.sh` originales también funcionan en Termux. Si alguna herramienta requiere escritorio, usa `proot-distro install ubuntu`.


## Versión Windows (.NET)

El espejo también está implementado en C#/.NET 10 en `dotnet/MirrorNet`:

```powershell
cd dotnet\MirrorNet
dotnet publish -c Release -r win-x64 --self-contained false
$env:GITLAB_TOKEN = "tu-token-de-gitlab"
.\bin\Release\net10.0\win-x64\publish\MirrorNet.exe --to=gitlab
$env:GH_TOKEN = "tu-token-de-github"
.\bin\Release\net10.0\win-x64\publish\MirrorNet.exe --to=github
```

Los repositorios de destino ya vienen configurados en `mirror.json`; también puedes indicarlos con `--repo=owner/name.git`.

<!-- PLATAFORMAS:INICIO -->
## Plataformas: Windows · Android (APK) · Termux y espejo GitHub <-> GitLab

| Plataforma | Versión en este repo | Uso |
|---|---|---|
| Linux | Programa principal del repo (`autoinstall_fedora.sh`) | Ejecuta el programa como indica el README principal |
| Windows | `windows/sc-autoinst-fedo-c20.cmd` / `windows/sc-autoinst-fedo-c20.ps1` | `powershell -ExecutionPolicy Bypass -File windows\sc-autoinst-fedo-c20.ps1 --list` · `windows\sc-autoinst-fedo-c20.cmd` |
| Android (APK) | `android/sc-autoinst-fedo-c20.apk` (WebView + puente a Termux) | Instala el APK y pulsa «Ejecutar en Termux» (requiere Termux de F-Droid) |
| Termux | `termux/sc-autoinst-fedo-c20.sh` | `bash termux/sc-autoinst-fedo-c20.sh --install` · `bash termux/sc-autoinst-fedo-c20.sh --list` · `bash termux/sc-autoinst-fedo-c20.sh --run 1` |

- **Espejo bidireccional automático:** GitHub: https://github.com/BENDER35/sc_autoinst_fedo_C20 · GitLab: https://gitlab.com/BENDER_5000/sc_autoinst_fedo_C20
- GitLab → GitHub: *push mirror* nativo de GitLab (Settings → Repository → Mirroring) + respaldo `mirror-pull-gitlab.yml`.
- GitHub → GitLab: workflow `mirror-to-gitlab.yml` + `scripts/mirror.sh --to gitlab` (sin `--force`; si diverge, avisa).
- Verificar sin escribir: `bash scripts/mirror.sh --to gitlab --verify` y `bash scripts/mirror.sh --to github --verify`.
- Detalle completo y comandos de compilación: [`PLATAFORMAS.md`](PLATAFORMAS.md).
<!-- PLATAFORMAS:FIN -->
