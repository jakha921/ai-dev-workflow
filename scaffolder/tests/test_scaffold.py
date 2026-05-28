"""Tests for the scaffolding engine."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent))

from scaffold import (
    collect_template_files,
    derive_variables,
    list_templates,
    load_template_meta,
    output_path_for,
    render_template_file,
    resolve_variables_defaults,
    scaffold_project,
)

TEMPLATES_DIR = Path(__file__).parent.parent.parent / "templates"


# ---------------------------------------------------------------------------
# Unit tests
# ---------------------------------------------------------------------------


def test_derive_variables_slug():
    result = derive_variables({"project_name": "My Awesome SaaS"})
    assert result["project_slug"] == "my-awesome-saas"
    assert result["python_module"] == "my_awesome_saas"


def test_derive_variables_already_has_slug():
    result = derive_variables({"project_name": "Test", "project_slug": "custom-slug"})
    assert result["project_slug"] == "custom-slug"


def test_output_path_strips_j2():
    assert (
        output_path_for("backend/config/settings/base.py.j2", {})
        == "backend/config/settings/base.py"
    )


def test_output_path_substitutes_slug():
    ctx = {"project_slug": "my-app"}
    assert (
        output_path_for("src/{{project_slug}}/__init__.py", ctx)
        == "src/my-app/__init__.py"
    )


def test_output_path_j2_and_slug():
    ctx = {"project_slug": "my-app"}
    assert output_path_for("src/{{project_slug}}/cli.py.j2", ctx) == "src/my-app/cli.py"


def test_list_templates():
    templates = list_templates()
    assert "django-react-saas" in templates
    assert "api-only" in templates
    assert "landing-page" in templates
    assert "cli-tool" in templates
    assert "_base" not in templates


def test_load_template_meta_django_saas():
    meta = load_template_meta("django-react-saas")
    assert meta["name"] == "django-react-saas"
    assert "variables" in meta
    assert "project_name" in meta["variables"]
    assert meta.get("extends") == "_base"


def test_load_template_meta_not_found():
    with pytest.raises(Exception, match="not found"):
        load_template_meta("nonexistent-template")


def test_resolve_variables_defaults():
    meta = {
        "variables": {
            "project_name": {
                "prompt": "Name",
                "type": "string",
                "default": "Test Project",
            },
            "backend_port": {"prompt": "Port", "type": "integer", "default": 8000},
            "use_celery": {"prompt": "Celery?", "type": "boolean", "default": False},
        }
    }
    result = resolve_variables_defaults(meta, {})
    assert result["project_name"] == "Test Project"
    assert result["backend_port"] == 8000
    assert result["use_celery"] is False
    assert result["project_slug"] == "test-project"
    assert result["python_module"] == "test_project"


def test_resolve_variables_defaults_with_overrides():
    meta = {
        "variables": {
            "project_name": {"prompt": "Name", "type": "string", "default": "Default"},
            "backend_port": {"prompt": "Port", "type": "integer", "default": 8000},
        }
    }
    result = resolve_variables_defaults(
        meta, {"project_name": "Override", "backend_port": "9000"}
    )
    assert result["project_name"] == "Override"
    assert (
        result["backend_port"] == "9000"
    )  # overrides are NOT cast — raw string from CLI


def test_collect_template_files_includes_base():
    files = collect_template_files("django-react-saas")
    rel_paths = set(files.keys())
    # Base files should be present
    assert ".gitignore.j2" in rel_paths or ".gitignore" in rel_paths


def test_collect_template_files_template_overrides_base(tmp_path):
    """Template-specific files override _base files at same relative path."""
    base_dir = tmp_path / "templates" / "_base"
    tmpl_dir = tmp_path / "templates" / "mytemplate"
    base_dir.mkdir(parents=True)
    tmpl_dir.mkdir(parents=True)

    (base_dir / "shared.txt").write_text("from base")
    (tmpl_dir / "shared.txt").write_text("from template")
    (base_dir / "base-only.txt").write_text("base only")
    (tmpl_dir / "template.json").write_text("{}")

    # Patch TEMPLATES_DIR inside scaffold module
    import scaffold as sc

    original = sc.TEMPLATES_DIR
    sc.TEMPLATES_DIR = tmp_path / "templates"
    try:
        files = sc.collect_template_files("mytemplate")
        assert files["shared.txt"] == tmpl_dir / "shared.txt"
        assert files["base-only.txt"] == base_dir / "base-only.txt"
    finally:
        sc.TEMPLATES_DIR = original


def test_render_j2_file(tmp_path):
    tmpl = tmp_path / "test.py.j2"
    tmpl.write_text("SECRET_KEY = '{{ secret_key }}'\nDEBUG = {{ debug }}")
    result = render_template_file(tmpl, {"secret_key": "abc123", "debug": "True"})
    assert result == "SECRET_KEY = 'abc123'\nDEBUG = True"


def test_render_non_j2_file_returned_as_is(tmp_path):
    f = tmp_path / "logo.png"
    f.write_bytes(b"\x89PNG")
    result = render_template_file(f, {})
    assert result  # non-empty


# ---------------------------------------------------------------------------
# Integration test — full scaffold cycle
# ---------------------------------------------------------------------------


def test_scaffold_django_saas_creates_structure(tmp_path):
    meta = load_template_meta("django-react-saas")
    context = resolve_variables_defaults(
        meta,
        {"project_name": "Test SaaS", "backend_port": "8000", "frontend_port": "3000"},
    )
    context["template_type"] = "django-react-saas"
    context["template_display_name"] = "Django + React SaaS"

    scaffold_project("django-react-saas", context, tmp_path)

    project_root = tmp_path / context["project_slug"]
    assert project_root.exists(), "Project root directory not created"
    assert (project_root / ".gitignore").exists(), ".gitignore not created"
    assert (project_root / "CLAUDE.md").exists(), "CLAUDE.md not created"


def test_scaffold_fails_if_dir_exists(tmp_path):
    meta = load_template_meta("django-react-saas")
    context = resolve_variables_defaults(meta, {"project_name": "Existing"})
    context["template_type"] = "django-react-saas"
    context["template_display_name"] = "Django + React SaaS"

    # Pre-create the directory
    (tmp_path / context["project_slug"]).mkdir()

    import click

    with pytest.raises(click.ClickException, match="уже существует"):
        scaffold_project("django-react-saas", context, tmp_path)
