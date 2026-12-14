# Podman test environments

These local-only images provide separate Python 3.12 test environments for pip/venv, uv, Poetry, and Conda. They are intended to validate this package's install and test instructions without installing several environment managers on the host. The uv target installs pinned runtime and test dependencies from `pylock.toml`; the other targets validate installation from project metadata. Images are built from the project checkout and are not published.

From the repository root, build one or more targets:

```shell
podman build -f containers/Containerfile --target pip -t grimblewyre-firetv-test:pip .
podman build -f containers/Containerfile --target uv -t grimblewyre-firetv-test:uv .
podman build -f containers/Containerfile --target poetry -t grimblewyre-firetv-test:poetry .
podman build -f containers/Containerfile --target conda -t grimblewyre-firetv-test:conda .
```

Each image run copies the project into a temporary directory in the container, creates an isolated environment, installs the package with its test extra, starts the mock Fire TV, and runs the test suite. The bind mount is read-only, so package-manager files do not modify the checkout.

```shell
podman run --rm --volume "$PWD:/workspace:ro,Z" grimblewyre-firetv-test:uv
```

Replace the image tag with `:pip`, `:poetry`, or `:conda` to use another manager. The `Z` mount option is useful on SELinux systems; omit it on systems that do not use SELinux. Each target is independent, so only build the image you want to test.

The Conda target uses the `mambaorg/micromamba:2.0.5` base image, then installs Python 3.12 and pip in its base environment. It creates a separate project environment for each run. The other targets are based on `python:3.12-slim`; the uv and Poetry images install only their respective manager.
