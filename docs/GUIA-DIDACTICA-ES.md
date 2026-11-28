# Guía didáctica — del inventario de Ubuntu a Fedora

Esta guía explica **qué hace cada paso** de `autoinstall_fedora.sh` y cómo
usarlo sin risk. Está pensada para alguien que quiere reproducir su software en
Fedora sin importar si usa GNOME, KDE Plasma, XFCE o solo una terminal.

## 1. Antes de empezar

Necesitas:

- Una máquina con **Fedora Linux** (funciona en cualquier *spin* y en modo texto).
- `python3` y `sudo`. El propio script instala `python3` y `flatpak` si faltan.
- Internet para preguntar a los repositorios qué paquetes existen.

El script **no borra archivos ni desinstala nada**. Solo instala paquetes y
escribe informes.

## 2. De dónde sale la lista de aplicaciones

El equipo de origen es Ubuntu 26.04.1 LTS. Ejecutamos:

```bash
bash tools/inventory_linux.sh inventory-linux.json
```

Ese archivo guarda:

- 521 paquetes instalados "a petición" (`apt-mark showmanual`),
- 25 snaps,
- 54 Flatpaks,
- 248 entradas `.desktop` (los iconos del menú de aplicaciones),
- 14 fórmulas de Linuxbrew y 13 herramientas pipx.

Las bibliotecas del sistema (`libgtk`, `libssl`, etc.) **no se trasladan**:
Fedora trae las suyas y `dnf` resuelve las dependencias. De ahí se pasa a las
206 aplicaciones de usuario de `app-catalog.json`.

## 3. Leer el catálogo

```bash
./autoinstall_fedora.sh --list
```

Cada fila muestra `ID`, categoría, acción, MB estimados y gestor. Fíjate en tres
casos:

| ID | Acción | Gestor | Por qué |
|---|---|---|---|
| `firefox` | `install` | `dnf:firefox` | Existe en los repos de Fedora. |
| `chrome` | `manual` | `-` | Google no publica en los repos de Fedora; hay que añadir su repo. |
| `librewolf` | `install` | `flatpak:io.gitlab.librewolf-community` | Se instala desde Flathub. |
| `whisky` | `omitido` | `-` | Es exclusivo de macOS; en Fedora se usa Wine/Bottles. |

### Ejercicio

Busca `ffmpeg`. Verás que es **opcional**: Fedora lo pone en RPM Fusion. Sin
`--include-optional` no se instala. Con `--enable-rpmfusion --include-optional`
se habilita el repo y entra en el plan.

## 4. Probar sin instalar

```bash
./autoinstall_fedora.sh --dry-run --report practica
```

La salida tiene cuatro bloques:

1. **Disco.** Muestra el disco físico (`sdb`, 931,51 GB, modelo SanDisk SSD
   PLUS), la partición que se analiza (`/`, 914,78 GB), lo usado y lo libre.
   Después lista todas las particiones con su tamaño y punto de montaje.
2. **Espacio usable.** Es `libre − reserva`. Con 287,99 GB libres y 15 GB de
   reserva quedan unos 272,99 GB para instalar.
3. **Disponibilidad.** Cuenta cuántos paquetes existen en `dnf` y cuántos IDs
   en Flathub. Si ejecutas el script fuera de Fedora, los paquetes RPM aparecen
   como `sin-gestor`: es normal, cambia de máquina.
4. **Plan.** Dice cuántas entradas se instalarán, cuántas ya están, cuántas no
   caben y cuánto ocuparán.

Los informes `practica.json`, `practica.log` y `practica.tsv` quedan en el
directorio actual. Abre el TSV con una hoja de cálculo para filtrar por estado.

### Estados del plan

| Estado | Significado |
|---|---|
| `instalar` | Entrada instalable y con espacio suficiente. |
| `ya-instalado` | Ya está en el sistema (RPM o Flatpak). |
| `no-disponible` | El paquete/ID ya no está en los repos; lee `notes`. |
| `sin-espacio` | Se omitió porque no cabía con la reserva elegida. |
| `opcional` | Requiere `--include-optional`. |
| `manual` | Necesitas añadir un repo externo o hacer una descarga. |
| `omitido` | No aplica a Fedora o se sustituye por un equivalente. |
| `fuera-categoria` | Filtrado con `--category`. |

## 5. Instalar de verdad

```bash
./autoinstall_fedora.sh --yes --report instalacion
```

Sin `--yes` el script pregunta confirmación. Durante la instalación:

- Los RPM se instalan en lotes de 20 con `dnf install -y`.
- Si un lote falla, se reintenta paquete por paquete para saber cuál falló.
- Los Flatpaks se instalan desde Flathub; el remote se añade solo si falta.
- Las entradas `manual` **nunca** se ejecutan automáticamente: son instrucciones.

Si quieres decidir tú qué se instala:

```bash
./autoinstall_fedora.sh --category Sistema,Redes --dry-run
./autoinstall_fedora.sh --exclude steam,mactex,wine --yes
```

## 6. Comprobar el espacio antes de formatar o migrar

El objetivo de la comprobación de disco es responder: **¿qué puedo instalar en
esta partición?**

```bash
df -h /
lsblk -o NAME,TYPE,SIZE,FSTYPE,MOUNTPOINT,MODEL
./autoinstall_fedora.sh --volume / --reserve-gb 25 --strict-space --dry-run
```

- `--volume` cambia la partición analizada (por ejemplo `/mnt/datos`).
- `--reserve-gb` aumenta la reserva para el sistema.
- `--strict-space` aborta si cualquier aplicación no cabe, en lugar de omitirla.

El script ordena el plan por tamaño (y deja las opcionales al final) para
aprovechar el espacio disponible e instalar la mayor cantidad posible.

## 7. Espejo y release

El código está en GitHub y GitLab y se sincroniza en los dos sentidos. Para
comprobarlo:

```bash
git fetch origin main && git fetch gitlab main
test "$(git rev-parse origin/main)" = "$(git rev-parse gitlab/main)" && echo "ESPEJO OK"
```

Lee [`MIRROR.md`](MIRROR.md) para ver las credenciales, el guardián de bucles y
las pruebas realizadas. El ZIP de la release se genera con `git archive` y se
publica con `gh release create`.

## 8. Resolución de problemas

| Síntoma | Solución |
|---|---|
| `dnf no detectado` | Estás fuera de Fedora; ejecútalo en Fedora. |
| Muchos `no-disponible` | Tu versión de Fedora cambió los nombres; usa `--no-verify` o edita el catálogo. |
| `Flathub no configurado` | Añade el remote o deja que el script lo haga con `--yes`. |
| `sin-espacio` | Sube `--reserve-gb`, usa otro `--volume` o activa `--include-optional` solo si lo necesitas. |
| Un lote de `dnf` falla | Revisa `BASE.log`: el script ya reintentó paquete por paquete. |

## Resumen

1. Inventario → 2. Catálogo → 3. Disco → 4. Disponibilidad → 5. Plan con
espacio → 6. Instalación por lotes → 7. Informes → 8. Espejo y release.
