# Espejo bidireccional GitHub ↔ GitLab

Este repositorio vive en dos plataformas y se sincroniza automáticamente en
**ambos sentidos**:

| Plataforma | Repositorio | Rama |
|---|---|---|
| GitHub (origen) | `BENDER35/sc_autoinst_fedo_C20` | `main` |
| GitLab (espejo) | `BENDER_5000/sc_autoinst_fedo_C20` | `main` |

## Cómo funciona

1. Un push a `main` dispara dos trabajos:
   - GitHub Actions → `.github/workflows/mirror-to-gitlab.yml`
   - GitLab CI/CD → `.gitlab-ci.yml`
2. Ambos trabajos leen el último mensaje de commit. Si contiene
   `[skip mirror]`, terminan: es un commit generado por el propio espejo.
3. Si no hay marcador, consultan la rama `main` del otro lado. Si divergió,
   hacen `git merge` (nunca `--force`).
4. El lado de GitHub añade un commit vacío
   `chore: mirror from GitHub [skip mirror]` y lo empuja **a los dos lados**.
5. Los push resultantes disparan los trabajos otra vez, pero el marcador los
   detiene. Así no hay bucles y ambos repositorios acaban con el mismo hash.

> Si hay conflictos reales, el trabajo falla con un mensaje claro y no se pierde
> información: hay que resolver el conflicto a mano y volver a hacer push.

## Credenciales

| Secreto | Dónde | Uso |
|---|---|---|
| `GL_TOKEN` | GitHub Actions (secret del repositorio) | Token de GitLab con permiso de escritura; se usa por HTTPS. |
| `GH_TOKEN` | GitLab CI/CD (variable enmascarada y protegida) | Token de GitHub con ámbitos `repo` y `workflow`. |

La clave **nunca** se guarda en el repositorio.

### Renovar las credenciales

```bash
gh auth token | gh secret set GL_TOKEN -R BENDER35/sc_autoinst_fedo_C20

gh auth token | glab variable set GH_TOKEN -R BENDER_5000/sc_autoinst_fedo_C20 \
  --masked --protected
```

## Verificación manual

### GitHub → GitLab

```bash
echo "$(date -Is) prueba github -> gitlab" >> docs/MIRROR.md
git add docs/MIRROR.md
git commit -m "test: verificar mirror github -> gitlab"
git push origin main
gh run watch
git ls-remote https://gitlab.com/BENDER_5000/sc_autoinst_fedo_C20.git refs/heads/main
```

### GitLab → GitHub

```bash
echo "$(date -Is) prueba gitlab -> github" >> docs/MIRROR.md
git add docs/MIRROR.md
git commit -m "test: verificar mirror gitlab -> github"
git push gitlab main
glab ci status
git ls-remote https://github.com/BENDER35/sc_autoinst_fedo_C20.git refs/heads/main
```

### Comparar hashes

```bash
git fetch origin main && git fetch gitlab main
test "$(git rev-parse origin/main)" = "$(git rev-parse gitlab/main)" && echo "ESPEJO OK"
```

Ambos hashes deben ser idénticos.

## Estado de la verificación

- [x] Repositorios creados en GitHub y GitLab
- [x] Workflow de GitHub instalado
- [x] Pipeline de GitLab instalado
- [x] `GL_TOKEN` configurado como secreto de GitHub Actions
- [x] `GH_TOKEN` configurado como variable enmascarada y protegida de GitLab CI
- [x] Push de prueba GitHub → GitLab
- [x] Push de prueba GitLab → GitHub
- [x] Hashes finales iguales en `main`

### Resultado de las pruebas (28 de noviembre de 2026)

| Prueba | Commit | Trabajo | Resultado |
|---|---|---|---|
| GitHub → GitLab | `d83beef` — `test: verificar mirror github -> gitlab` | GitHub Actions `46110127178` | ✅ Commit replicado en GitLab; marker `4c40633` añadido a ambos lados. |
| GitLab → GitHub | `de797f7` — `test: verificar mirror gitlab -> github` | GitLab CI `3125862473` | ✅ Commit replicado en GitHub; GitHub Actions `46110213707` añadió el marker `105fb1c` a ambos lados. |

La primera ejecución del workflow (`46110015420`) falló porque se lanzó antes
de que el secreto `GL_TOKEN` existiera; se reintentó una vez creado el secreto
y terminó correctamente.

Comprobación al terminar las pruebas:

```console
$ git fetch origin main && git fetch gitlab main
$ echo "GitHub : $(git rev-parse origin/main)"
GitHub : 105fb1cd6280ad1cf1eb356402211e98564d6878
$ echo "GitLab : $(git rev-parse gitlab/main)"
GitLab : 105fb1cd6280ad1cf1eb356402211e98564d6878
```

**ESPEJO OK**: `origin/main` y `gitlab/main` apuntaban al mismo commit. Tras la
posterior actualización de esta documentación se repitió la comprobación y
ambos repositorios siguen apuntando al mismo hash. La orden para verificarlo en
cualquier momento es:

```bash
git fetch origin main && git fetch gitlab main
test "$(git rev-parse origin/main)" = "$(git rev-parse gitlab/main)" && echo "ESPEJO OK"
```

### Trazas de prueba

```text
2026-11-28T05:00:45+01:00 prueba github -> gitlab
2026-11-28T05:01:20+01:00 prueba gitlab -> github
```

## Recuperación

Si los repositorios divergen y el merge automático falla:

```bash
git fetch origin main && git fetch gitlab main
git checkout -b fix-mirror origin/main
git merge gitlab/main
# resolver conflictos, commit, push a ambos lados
git push origin fix-mirror:main
git push gitlab fix-mirror:main
```

No uses `--force` salvo que hayas confirmado que un lado está corrupto.
2026-11-28T06:00:41+01:00 prueba github -> gitlab
2026-11-28T06:01:09+01:00 prueba gitlab -> github
