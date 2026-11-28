# Learning guide — from the Ubuntu inventory to Fedora

This guide explains **what every step** of `autoinstall_fedora.sh` does and how
to use it safely. It is written for someone who wants their software back on
Fedora regardless of whether they use GNOME, KDE Plasma, XFCE, sway or only a
terminal.

## 1. Before you start

You need:

- A **Fedora Linux** machine (any spin, including a text-only install).
- `python3` and `sudo`. The script installs `python3` and `flatpak` if missing.
- Internet access so the script can ask the repositories what really exists.

The script **never deletes or uninstalls anything**. It only installs packages
and writes reports.

## 2. Where the application list comes from

The source machine is Ubuntu 26.04.1 LTS. We ran:

```bash
bash tools/inventory_linux.sh inventory-linux.json
```

That file records:

- 521 packages installed on request (`apt-mark showmanual`),
- 25 snaps,
- 54 Flatpaks,
- 248 `.desktop` entries (the application menu icons),
- 14 Linuxbrew formulas and 13 pipx tools.

System libraries (`libgtk`, `libssl`, …) are **not migrated**: Fedora ships its
own and `dnf` resolves dependencies. The 206 user applications live in
`app-catalog.json`.

## 3. Reading the catalog

```bash
./autoinstall_fedora.sh --list
```

Each row shows `ID`, category, action, estimated MB and manager. Look at four
cases:

| ID | Action | Manager | Why |
|---|---|---|---|
| `firefox` | `install` | `dnf:firefox` | Official Fedora package. |
| `chrome` | `manual` | `-` | Google does not publish in Fedora repos; add its repo. |
| `librewolf` | `install` | `flatpak:io.gitlab.librewolf-community` | Installed from Flathub. |
| `whisky` | `skip` | `-` | macOS-only; use Wine/Bottles on Fedora. |

### Exercise

Search for `ffmpeg`. It is **optional**: Fedora keeps it in RPM Fusion. Without
`--include-optional` it is not installed. With
`--enable-rpmfusion --include-optional` the repo is enabled and it joins the plan.

## 4. Dry run first

```bash
./autoinstall_fedora.sh --dry-run --report practice
```

The output has four blocks:

1. **Disk.** Physical disk (`sdb`, 931.51 GB, SanDisk SSD PLUS), the analysed
   partition (`/`, 914.78 GB), used and free space, then every partition with
   its size and mount point.
2. **Usable space.** `free − reserve`. With 287.99 GB free and a 15 GB reserve,
   about 272.99 GB remain for installation.
3. **Availability.** How many packages exist in `dnf` and how many IDs on
   Flathub. If you run the script outside Fedora, RPM entries appear as
   `sin-gestor` — that is expected; run it on Fedora.
4. **Plan.** How many entries will be installed, how many are already there, how
   many do not fit and the estimated total size.

The reports `practice.json`, `practice.log` and `practice.tsv` are written to the
current directory. Open the TSV in a spreadsheet to filter by status.

### Plan statuses

| Status | Meaning |
|---|---|
| `instalar` | Installable and enough space. |
| `ya-instalado` | Already present (RPM or Flatpak). |
| `no-disponible` | Package/ID no longer in the repos; read `notes`. |
| `sin-espacio` | Skipped because it did not fit with this reserve. |
| `opcional` | Needs `--include-optional`. |
| `manual` | Needs an external repo or a manual download. |
| `omitido` | Not applicable to Fedora or replaced by an equivalent. |
| `fuera-categoria` | Filtered out with `--category`. |

## 5. Real installation

```bash
./autoinstall_fedora.sh --yes --report install
```

Without `--yes` the script asks for confirmation. During installation:

- RPMs are installed in batches of 20 with `dnf install -y`.
- If a batch fails, it retries package by package to isolate the failure.
- Flatpaks come from Flathub; the remote is added only if missing.
- `manual` entries are **never** executed automatically: they are instructions.

To choose what gets installed:

```bash
./autoinstall_fedora.sh --category System,Redes --dry-run
./autoinstall_fedora.sh --exclude steam,mactex,wine --yes
```

## 6. Checking disk space before migrating

The disk check answers: **what can I install on this partition?**

```bash
df -h /
lsblk -o NAME,TYPE,SIZE,FSTYPE,MOUNTPOINT,MODEL
./autoinstall_fedora.sh --volume / --reserve-gb 25 --strict-space --dry-run
```

- `--volume` changes the analysed partition (e.g. `/mnt/data`).
- `--reserve-gb` increases the reserve for the operating system.
- `--strict-space` aborts instead of skipping entries that do not fit.

The plan is sorted by size (optional entries last) so the available space is
used to install as many applications as possible.

## 7. Mirror and release

The code lives on GitHub and GitLab and syncs both ways. To check it:

```bash
git fetch origin main && git fetch gitlab main
test "$(git rev-parse origin/main)" = "$(git rev-parse gitlab/main)" && echo "MIRROR OK"
```

See [`MIRROR.md`](MIRROR.md) for credentials, the loop guard and the tests
already performed. The release ZIP is generated with `git archive` and published
with `gh release create`.

## 8. Troubleshooting

| Symptom | Fix |
|---|---|
| `dnf no detectado` | You are outside Fedora; run it on Fedora. |
| Many `no-disponible` | Your Fedora version renamed packages; use `--no-verify` or edit the catalog. |
| `Flathub no configurado` | Add the remote or let the script do it with `--yes`. |
| `sin-espacio` | Raise `--reserve-gb`, pick another `--volume`, or enable optional entries only if needed. |
| A `dnf` batch fails | Check `BASE.log`: the script already retried each package. |

## Summary

1. Inventory → 2. Catalog → 3. Disk → 4. Availability → 5. Space-aware plan →
6. Batched installation → 7. Reports → 8. Mirror and release.
