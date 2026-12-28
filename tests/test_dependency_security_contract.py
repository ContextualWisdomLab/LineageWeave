"""Security floors for dependencies with repository-wide scan findings."""

from pathlib import Path
import tomllib


def _locked_version(package_name: str) -> tuple[int, ...]:
    """Return a package version from the canonical uv lock as integers."""
    lock = tomllib.loads(Path("uv.lock").read_text(encoding="utf-8"))
    for package in lock["package"]:
        if package["name"] == package_name:
            return tuple(int(part) for part in package["version"].split("."))
    raise AssertionError(f"{package_name} is absent from uv.lock")


def test_vulnerable_auth_and_transport_versions_cannot_return() -> None:
    """Keep the PyJWT and urllib3 fixes enforced at their locked source."""
    assert _locked_version("pyjwt") >= (2, 15, 1)
    assert _locked_version("urllib3") >= (2, 8, 0)


def test_keycloak_image_keeps_security_patch_floor_and_digest() -> None:
    """Require the fixed local Keycloak release and a digest-pinned image."""
    import re

    dockerfile = Path("docker/keycloak/Dockerfile").read_text(encoding="utf-8")
    image = re.search(
        r"^FROM quay\.io/keycloak/keycloak:(\d+)\.(\d+)\.(\d+)@sha256:[0-9a-f]{64}$",
        dockerfile,
        re.MULTILINE,
    )
    assert image is not None
    assert tuple(int(part) for part in image.groups()) >= (26, 8, 4)


def test_keycloak_bootstrap_uses_current_env_names() -> None:
    """Map existing operator inputs to the current Keycloak bootstrap API."""
    compose = Path("docker-compose.yml").read_text(encoding="utf-8")
    assert "KC_BOOTSTRAP_ADMIN_USERNAME: ${KEYCLOAK_ADMIN:-admin}" in compose
    assert (
        "KC_BOOTSTRAP_ADMIN_PASSWORD: ${KEYCLOAK_ADMIN_PASSWORD:-admin_dev_only}"
        in compose
    )
