#!/usr/bin/env python3
"""Verificación estructural del catálogo de aplicaciones para Fedora.

Uso:
    python3 tools/verify_catalog.py [ruta/al/catalog.json]

No instala nada y no necesita Fedora: solo valida el JSON.
"""
from __future__ import annotations

import json
import sys

VALID_ACTIONS = {"install", "native", "manual", "skip"}
VALID_ARCH = {"any", "x86_64", "aarch64", "arm64"}


def main() -> int:
    path = sys.argv[1] if len(sys.argv) > 1 else "app-catalog.json"
    with open(path, encoding="utf-8") as fh:
        data = json.load(fh)
    errors: list[str] = []

    if data.get("schemaVersion") != 1:
        errors.append("schemaVersion debe ser 1")
    apps = data.get("apps")
    if not isinstance(apps, list) or not apps:
        errors.append("apps debe ser una lista no vacía")
        apps = []

    ids = [a.get("id") for a in apps]
    if len(ids) != len(set(ids)):
        errors.append("IDs duplicados en el catálogo")

    required = {"id", "name", "origin", "category", "action", "sizeMB",
                "dnf", "flatpak", "arch", "optional", "notes"}
    for a in apps:
        aid = a.get("id", "<sin id>")
        missing = required - set(a)
        if missing:
            errors.append(f"{aid}: faltan campos {sorted(missing)}")
        if a.get("action") not in VALID_ACTIONS:
            errors.append(f"{aid}: acción no válida {a.get('action')!r}")
        if a.get("arch") not in VALID_ARCH:
            errors.append(f"{aid}: arquitectura no válida {a.get('arch')!r}")
        if not isinstance(a.get("sizeMB"), (int, float)) or a["sizeMB"] < 0:
            errors.append(f"{aid}: sizeMB debe ser un número >= 0")
        if not isinstance(a.get("optional"), bool):
            errors.append(f"{aid}: optional debe ser booleano")
        if a.get("dnf") is None and a.get("flatpak") is None and a.get("action") == "install":
            errors.append(f"{aid}: action=install sin gestor (dnf/flatpak)")
        if a.get("dnf") is not None and (not isinstance(a["dnf"], list) or not a["dnf"]):
            errors.append(f"{aid}: dnf debe ser una lista de paquetes")
        if a.get("flatpak") is not None and not isinstance(a["flatpak"], str):
            errors.append(f"{aid}: flatpak debe ser un ID (string)")

    if errors:
        print("Catálogo NO válido:", file=sys.stderr)
        for e in errors[:50]:
            print(" -", e, file=sys.stderr)
        return 1

    installs = sum(1 for a in apps if a["action"] == "install")
    manual = sum(1 for a in apps if a["action"] == "manual")
    skipped = sum(1 for a in apps if a["action"] in {"skip", "native"})
    total_mb = sum(a["sizeMB"] for a in apps if a["action"] == "install")
    print(f"Catálogo OK: {len(apps)} aplicaciones "
          f"({installs} instalables, {manual} manuales, {skipped} omitidas/nativas)")
    print(f"Espacio instalado estimado: {total_mb} MB ({total_mb / 1024:.1f} GB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
