# Guía didáctica — del inventariu d'Ubuntu a Fedora

Esta guía esplica **qué fai cada pasu** de `autoinstall_fedora.sh` y cómo usalu
con seguridad. Pensóse pa quien quier recuperar el so software en Fedora,
seya con GNOME, KDE Plasma, XFCE, sway o namás con una terminal.

## 1. Enantes d'empezar

Precises:

- Una máquina con **Fedora Linux** (cualquier *spin*, tamién en mou testu).
- `python3` y `sudo`. El mesmu script instala `python3` y `flatpak` si falten.
- Internet por que'l script pregunte a los repositorios qué esiste de verdá.

El script **nun borra nada nin desinstala nada**. Namás instala paquetes y
escribe informes.

## 2. D'ónde sale la llista d'aplicaciones

L'equipu d'orixe ye Ubuntu 26.04.1 LTS. Executamos:

```bash
bash tools/inventory_linux.sh inventory-linux.json
```

Ese ficheru guarda:

- 521 paquetes instalaos "a pidimentu" (`apt-mark showmanual`),
- 25 snaps,
- 54 Flatpaks,
- 248 entraes `.desktop` (los iconos del menú d'aplicaciones),
- 14 fórmules de Linuxbrew y 13 ferramientes pipx.

Les biblioteques del sistema (`libgtk`, `libssl`, ...) **nun se treslladen**:
Fedora trai les suyes y `dnf` resuelve les dependencies. Les 206 aplicaciones
d'usuariu tán en `app-catalog.json`.

## 3. Lleer el catálogu

```bash
./autoinstall_fedora.sh --list
```

Cada fila amuesa `ID`, categoría, aición, MB envalorios y xestor. Mira cuatro
casos:

| ID | Aición | Xestor | Por qué |
|---|---|---|---|
| `firefox` | `install` | `dnf:firefox` | Paquete oficial de Fedora. |
| `chrome` | `manual` | `-` | Google nun publica nos repos de Fedora; hai qu'añader el so repo. |
| `librewolf` | `install` | `flatpak:io.gitlab.librewolf-community` | Instálase dende Flathub. |
| `whisky` | `skip` | `-` | Namás pa macOS; en Fedora úsase Wine/Bottles. |

### Exerciciu

Busca `ffmpeg`. Verás que ye **opcional**: Fedora ponlo en RPM Fusion. Sin
`--include-optional` nun s'instala. Con `--enable-rpmfusion --include-optional`
habilítase'l repo y entra nel plan.

## 4. Probar sin instalar

```bash
./autoinstall_fedora.sh --dry-run --report practica
```

La salida tien cuatro bloques:

1. **Discu.** Amuesa'l discu físicu (`sdb`, 931,51 GB, modelu SanDisk SSD
   PLUS), la partición analizada (`/`, 914,78 GB), lo usao y lo llibre, y
   depués toles particiones col so tamañu y puntu de montaje.
2. **Espaciu útil.** Ye `llibre − reserva`. Con 287,99 GB llibres y 15 GB de
   reserva queden unos 272,99 GB pa instalar.
3. **Disponibilidá.** Cuenta cuántos paquetes hai en `dnf` y cuántos IDs en
   Flathub. Si executes el script fuera de Fedora, les entraes RPM apaecen como
   `sin-gestor`: ye normal, cambia de máquina.
4. **Plan.** Diz cuántes entraes s'instalarán, cuántes yá tán, cuántes nun caben
   y cuánto van ocupar.

Los informes `practica.json`, `practica.log` y `practica.tsv` queden nel
directoriu actual. Abre'l TSV con una fueya de cálculu pa filtrar por estáu.

### Estaos del plan

| Estáu | Significáu |
|---|---|
| `instalar` | Instalable y con espaciu abondo. |
| `ya-instalado` | Yá ta nel sistema (RPM o Flatpak). |
| `no-disponible` | El paquete/ID yá nun ta nos repos; llee `notes`. |
| `sin-espacio` | Omitíu porque nun cabía cola reserva escoyida. |
| `opcional` | Precisa `--include-optional`. |
| `manual` | Precisa un repo esternu o una descarga manual. |
| `omitido` | Nun s'aplica a Fedora o sustitúise por un equivalente. |
| `fuera-categoria` | Filtráu con `--category`. |

## 5. Instalar de verdá

```bash
./autoinstall_fedora.sh --yes --report instalacion
```

Sin `--yes` el script pregunta confirmación. Mientres la instalación:

- Los RPM instálense en llotes de 20 con `dnf install -y`.
- Si un llote falla, reinténtase paquete por paquete pa saber cuál falló.
- Los Flatpaks vienen de Flathub; el remote añádese namás si falta.
- Les entraes `manual` **nunca** s'executen automáticamente: son instrucciones.

Pa decidir tú qué s'instala:

```bash
./autoinstall_fedora.sh --category Sistema,Redes --dry-run
./autoinstall_fedora.sh --exclude steam,mactex,wine --yes
```

## 6. Comprobar l'espaciu enantes de migrar

La comprobación del discu responde: **¿qué puedo instalar nesta partición?**

```bash
df -h /
lsblk -o NAME,TYPE,SIZE,FSTYPE,MOUNTPOINT,MODEL
./autoinstall_fedora.sh --volume / --reserve-gb 25 --strict-space --dry-run
```

- `--volume` cambia la partición analizada (por exemplu `/mnt/datos`).
- `--reserve-gb` aumenta la reserva pal sistema.
- `--strict-space` aborta en llugar de omitir les entraes que nun caben.

El plan ordénase por tamañu (les opcionales al final) pa aprovechar l'espaciu
disponible ya instalar la mayor cantidá d'aplicaciones posible.

## 7. Espeyu y release

El códigu ta en GitHub y GitLab y sincronízase nos dos sentíos. Pa comprobalo:

```bash
git fetch origin main && git fetch gitlab main
test "$(git rev-parse origin/main)" = "$(git rev-parse gitlab/main)" && echo "ESPEYU OK"
```

Llee [`MIRROR.md`](MIRROR.md) pa ver les credenciales, la guarda de bucles y
les pruebes yá feches. El ZIP de la release xenerase con `git archive` y
publícase con `gh release create`.

## 8. Problemes comunes

| Síntoma | Solución |
|---|---|
| `dnf no detectado` | Tás fuera de Fedora; execútalu en Fedora. |
| Munchos `no-disponible` | La to versión de Fedora cambió los nomes; usa `--no-verify` o edita'l catálogu. |
| `Flathub no configurado` | Añade el remote o dexa que'l script lo faiga con `--yes`. |
| `sin-espacio` | Xube `--reserve-gb`, usa otru `--volume` o activa les opcionales namás si precises. |
| Un llote de `dnf` falla | Mira `BASE.log`: el script yá reintentó cada paquete. |

## Resumen

1. Inventariu → 2. Catálogu → 3. Discu → 4. Disponibilidá → 5. Plan con
espaciu → 6. Instalación por llotes → 7. Informes → 8. Espeyu y release.
