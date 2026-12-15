# Podman and Docker test environments

These local-only images provide separate Python 3.14 test environments for pip/venv, uv, Poetry, and Conda. They are intended to validate this package's install and test instructions without installing several environment managers on the host. The uv target installs pinned runtime and test dependencies from `pylock.toml`; the other targets validate installation from project metadata. Images are built from the project checkout and are not published.

The [`Containerfile`](Containerfile) is engine-neutral, so Podman and Docker build and run the same images. A root `.dockerignore` keeps the build context small (tracked files ≈816 KB instead of the working tree with `.venv`/`.git`); Podman honors the same file.

From the repository root, build one or more targets.

With Podman:

```shell
podman build -f containers/Containerfile --target pip -t grimblewyre-firetv-test:pip .
podman build -f containers/Containerfile --target uv -t grimblewyre-firetv-test:uv .
podman build -f containers/Containerfile --target poetry -t grimblewyre-firetv-test:poetry .
podman build -f containers/Containerfile --target conda -t grimblewyre-firetv-test:conda .
```

With Docker:

```shell
docker build -f containers/Containerfile --target pip -t grimblewyre-firetv-test:pip .
docker build -f containers/Containerfile --target uv -t grimblewyre-firetv-test:uv .
docker build -f containers/Containerfile --target poetry -t grimblewyre-firetv-test:poetry .
docker build -f containers/Containerfile --target conda -t grimblewyre-firetv-test:conda .
```

Each image run copies the project into a temporary directory in the container, creates an isolated environment, installs the package with its test extra, and runs the test suite (a session fixture starts the mock Fire TV automatically). The bind mount is read-only, so package-manager files do not modify the checkout. Every image runs its commands as a non-root user — `tester` (uid 1000) for the pip/venv, uv, and Poetry images and `mambauser` for the Conda image — so the mounted checkout only needs to be world-readable (a normal git checkout is).

With Podman:

```shell
podman run --rm --volume "$PWD:/workspace:ro,Z" grimblewyre-firetv-test:uv
```

With Docker:

```shell
docker run --rm --volume "$PWD:/workspace:ro" grimblewyre-firetv-test:uv
```

Replace the image tag with `:pip`, `:poetry`, or `:conda` to use another manager. The `Z` mount option is useful on SELinux systems; omit it on systems that do not use SELinux. Each target is independent, so only build the image you want to test.

### Docker-specific notes

Docker accepts the same `-f containers/Containerfile`, `--target`, and read-only bind mount, but its workflow differs in a few ways:

- **Daemon and permissions.** Docker requires a running daemon. Depending on the installation, either prefix commands with `sudo docker` or add your user to the `docker` group and start a new session. Verify access with `docker info`. Podman can run rootless without either step.
- **Non-default file name.** `-f containers/Containerfile` is required because the build file is not named `Dockerfile`; without it Docker looks for `./Dockerfile`.
- **BuildKit vs. the legacy builder.** BuildKit (the default builder) builds only the requested target and the stages it depends on. The legacy builder (`DOCKER_BUILDKIT=0 docker build ...`) builds all preceding stages, so `--target conda` also builds `pip`, `uv`, and `poetry`.
- **SELinux relabel option.** The `,Z` suffix is accepted by both engines. Podman applies it on SELinux systems; Docker accepts it but only relabels on SELinux hosts. Omit it on hosts that do not use SELinux.
- **Docker Desktop bind mounts.** Bind mounts attach to the Docker daemon's host (a VM on macOS/Windows), so share the repository path under **Settings → Resources → File Sharing**; otherwise the mount is empty or fails.
- **Windows shells.** In PowerShell use `${PWD}:/workspace:ro`; in `cmd.exe` use `%CD%:/workspace:ro`. POSIX `$PWD` is not meaningful in those shells.
- **Read-only mount + non-root user.** Images run non-root (`tester` uid 1000 / `mambauser`) against a read-only mount. The entrypoint copies the project into the container's `/tmp`, so neither engine modifies the checkout.

The Conda target uses the `mambaorg/micromamba:2.10.0-ubuntu24.04` base image and installs Python 3.14 and pip into its base environment. That install and the container runtime both use the base image's non-root default user `mambauser`; root is used only to place the `/usr/local/bin` entrypoint during the build. Each run creates a separate project environment. The other targets are based on `python:3.14-slim`; the uv and Poetry images install only their respective manager, and all three run as the non-root `tester` user.

## Pinning the uv / Poetry tool images

The uv and Poetry build stages install their manager from a hash-pinned, wheel-only requirements file (`containers/requirements-uv.txt` and `containers/requirements-poetry.txt`), so the image build verifies an exact artifact and never runs a third-party setup script (SonarQube S8541 / S8544). The `.in` files hold only the top-level pin; the `.txt` files are the compiled hash lockfiles. To bump a tool, edit the `.in` file and regenerate:

```shell
uv pip compile --generate-hashes --universal --python-version 3.14 --no-header \
    containers/requirements-uv.in -o containers/requirements-uv.txt
uv pip compile --generate-hashes --universal --python-version 3.14 --no-header \
    containers/requirements-poetry.in -o containers/requirements-poetry.txt
```
