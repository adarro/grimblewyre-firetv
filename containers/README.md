# Podman test environments

These local-only images provide separate Python 3.12 test environments for pip/venv, uv, Poetry, and Conda. They are intended to validate this package's install and test instructions without installing several environment managers on the host. The uv target installs pinned runtime and test dependencies from `pylock.toml`; the other targets validate installation from project metadata. Images are built from the project checkout and are not published.

From the repository root, build one or more targets:

```shell
podman build -f containers/Containerfile --target pip -t grimblewyre-firetv-test:pip .
podman build -f containers/Containerfile --target uv -t grimblewyre-firetv-test:uv .
podman build -f containers/Containerfile --target poetry -t grimblewyre-firetv-test:poetry .
podman build -f containers/Containerfile --target conda -t grimblewyre-firetv-test:conda .
```

Each image run copies the project into a temporary directory in the container, creates an isolated environment, installs the package with its test extra, starts the mock Fire TV, and runs the test suite. The bind mount is read-only, so package-manager files do not modify the checkout. Every image runs its commands as a non-root user — `tester` (uid 1000) for the pip/venv, uv, and Poetry images and `mambauser` for the Conda image — so the mounted checkout only needs to be world-readable (a normal git checkout is).

```shell
podman run --rm --volume "$PWD:/workspace:ro,Z" grimblewyre-firetv-test:uv
```

Replace the image tag with `:pip`, `:poetry`, or `:conda` to use another manager. The `Z` mount option is useful on SELinux systems; omit it on systems that do not use SELinux. Each target is independent, so only build the image you want to test.

The Conda target uses the `mambaorg/micromamba:2.0.5` base image and installs Python 3.12 and pip into its base environment. That install and the container runtime both use the base image's non-root default user `mambauser`; root is used only to place the `/usr/local/bin` entrypoint during the build. Each run creates a separate project environment. The other targets are based on `python:3.12-slim`; the uv and Poetry images install only their respective manager, and all three run as the non-root `tester` user.

## Pinning the uv / Poetry tool images

The uv and Poetry build stages install their manager from a hash-pinned, wheel-only requirements file (`containers/requirements-uv.txt` and `containers/requirements-poetry.txt`), so the image build verifies an exact artifact and never runs a third-party setup script (SonarQube S8541 / S8544). The `.in` files hold only the top-level pin; the `.txt` files are the compiled hash lockfiles. To bump a tool, edit the `.in` file and regenerate:

```shell
uv pip compile --generate-hashes --universal --python-version 3.12 --no-header \
    containers/requirements-uv.in -o containers/requirements-uv.txt
uv pip compile --generate-hashes --universal --python-version 3.12 --no-header \
    containers/requirements-poetry.in -o containers/requirements-poetry.txt
```
