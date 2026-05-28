"""Project scaffolding CLI — generates projects from Jinja2 templates."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path
from typing import Any

import click
from jinja2 import Environment, FileSystemLoader, StrictUndefined
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Confirm, Prompt
from rich.table import Table
from slugify import slugify

TEMPLATES_DIR = Path(__file__).parent.parent / "templates"
BASE_TEMPLATE = "_base"

console = Console()


# ---------------------------------------------------------------------------
# Template loading and merging
# ---------------------------------------------------------------------------


def load_template_meta(template_name: str) -> dict[str, Any]:
    """Load and validate template.json for the given template."""
    meta_path = TEMPLATES_DIR / template_name / "template.json"
    if not meta_path.exists():
        raise click.ClickException(
            f"Template '{template_name}' not found at {meta_path}"
        )
    with open(meta_path) as f:
        return json.load(f)


def list_templates() -> list[str]:
    """Return all available template names (excluding _base)."""
    return [
        d.name
        for d in sorted(TEMPLATES_DIR.iterdir())
        if d.is_dir() and not d.name.startswith("_")
    ]


def collect_template_files(template_name: str) -> dict[str, Path]:
    """
    Collect all files for a template, merging _base with the specific template.
    Template files override _base files at the same relative path.
    Returns: {relative_path_str: absolute_source_path}
    """
    files: dict[str, Path] = {}

    base_dir = TEMPLATES_DIR / BASE_TEMPLATE
    if base_dir.exists():
        for src in base_dir.rglob("*"):
            if src.is_file():
                rel = str(src.relative_to(base_dir))
                files[rel] = src

    template_dir = TEMPLATES_DIR / template_name
    for src in template_dir.rglob("*"):
        if src.is_file() and src.name != "template.json":
            rel = str(src.relative_to(template_dir))
            files[rel] = src  # Override base

    return files


# ---------------------------------------------------------------------------
# Variable resolution
# ---------------------------------------------------------------------------


def derive_variables(raw: dict[str, Any]) -> dict[str, Any]:
    """Compute derived variables (e.g. slug from name)."""
    result = dict(raw)
    if "project_name" in result and "project_slug" not in result:
        result["project_slug"] = slugify(result["project_name"])
    if "project_slug" in result:
        result["python_module"] = result["project_slug"].replace("-", "_")
    return result


def resolve_variables_interactive(
    meta: dict[str, Any], overrides: dict[str, str]
) -> dict[str, Any]:
    """Prompt user for each variable defined in template.json."""
    variables = meta.get("variables", {})
    result: dict[str, Any] = {}

    for key, spec in variables.items():
        if key in overrides:
            result[key] = _cast_value(overrides[key], spec.get("type", "string"))
            continue

        if spec.get("derive_from"):
            continue  # Derived after collection

        prompt_text = spec.get("prompt", key)
        var_type = spec.get("type", "string")
        default = spec.get("default")
        choices = spec.get("choices")

        if var_type == "boolean":
            result[key] = Confirm.ask(prompt_text, default=bool(default))
        elif choices:
            choice_str = "/".join(choices)
            val = Prompt.ask(
                f"{prompt_text} [{choice_str}]", default=str(default or choices[0])
            )
            while val not in choices:
                console.print(f"[red]Выбери один из: {choice_str}[/red]")
                val = Prompt.ask(
                    f"{prompt_text} [{choice_str}]", default=str(default or choices[0])
                )
            result[key] = val
        else:
            result[key] = Prompt.ask(
                prompt_text, default=str(default) if default is not None else ""
            )

    return derive_variables(result)


def resolve_variables_defaults(
    meta: dict[str, Any], overrides: dict[str, str]
) -> dict[str, Any]:
    """Use default values for all variables (non-interactive)."""
    variables = meta.get("variables", {})
    result: dict[str, Any] = {}

    for key, spec in variables.items():
        if key in overrides:
            result[key] = overrides[key]  # raw string — caller decides casting
        elif not spec.get("derive_from"):
            default = spec.get("default", "")
            result[key] = default if default is not None else ""

    return derive_variables(result)


def _cast_value(value: str, var_type: str) -> Any:
    if var_type == "boolean":
        return value.lower() in ("true", "1", "yes")
    if var_type == "integer":
        return int(value)
    return value


# ---------------------------------------------------------------------------
# Rendering
# ---------------------------------------------------------------------------


def render_template_file(src: Path, context: dict[str, Any]) -> str:
    """Render a Jinja2 .j2 file, or return raw content for non-.j2 files."""
    if src.suffix != ".j2":
        return src.read_text(encoding="utf-8", errors="replace")

    env = Environment(
        loader=FileSystemLoader(str(src.parent)),
        undefined=StrictUndefined,
        keep_trailing_newline=True,
    )
    template = env.get_template(src.name)
    return template.render(**context)


def output_path_for(rel: str, context: dict[str, Any]) -> str:
    """Strip .j2 extension and substitute {{project_slug}} in path."""
    path = rel
    if path.endswith(".j2"):
        path = path[:-3]
    # Substitute path-level variables like {{project_slug}}
    for key, value in context.items():
        path = path.replace(f"{{{{{key}}}}}", str(value))
    return path


def scaffold_project(
    template_name: str,
    context: dict[str, Any],
    output_dir: Path,
) -> None:
    """Render all template files into output_dir."""
    files = collect_template_files(template_name)
    project_slug = context.get("project_slug", "project")
    dest_root = output_dir / project_slug

    if dest_root.exists():
        raise click.ClickException(
            f"Директория уже существует: {dest_root}\nВыбери другое имя или удали её."
        )

    dest_root.mkdir(parents=True)
    console.print(f"\n[bold green]Создаю проект в {dest_root}[/bold green]\n")

    rendered = 0
    for rel, src in files.items():
        out_rel = output_path_for(rel, context)
        dest = dest_root / out_rel
        dest.parent.mkdir(parents=True, exist_ok=True)

        try:
            content = render_template_file(src, context)
            dest.write_text(content, encoding="utf-8")
            console.print(f"  [dim]✓[/dim] {out_rel}")
            rendered += 1
        except Exception as exc:
            console.print(f"  [red]✗[/red] {out_rel} — {exc}")

    console.print(f"\n[green]Создано {rendered} файлов[/green]")


def run_post_create(meta: dict[str, Any], dest_root: Path) -> None:
    """Run post_create commands from template.json in the project directory."""
    commands = meta.get("post_create", [])
    if not commands:
        return

    console.print("\n[bold]Выполняю post-create команды...[/bold]")
    for cmd in commands:
        console.print(f"  $ {cmd}")
        result = subprocess.run(
            cmd, shell=True, cwd=dest_root, capture_output=True, text=True
        )
        if result.returncode != 0:
            console.print(
                f"  [yellow]Предупреждение:[/yellow] команда завершилась с кодом {result.returncode}"
            )
            if result.stderr:
                console.print(f"  [dim]{result.stderr.strip()}[/dim]")
        else:
            console.print("  [green]✓[/green]")


def print_next_steps(
    context: dict[str, Any], dest_root: Path, meta: dict[str, Any]
) -> None:
    """Print next steps after scaffolding."""
    slug = context.get("project_slug", "project")
    template_name = meta.get("name", "")

    steps = [
        f"cd {dest_root}",
        "claude",
    ]

    console.print(
        Panel(
            "\n".join(
                [
                    f"[bold green]Проект '{context.get('project_name', slug)}' создан![/bold green]",
                    "",
                    "[bold]Следующие шаги:[/bold]",
                    *[f"  {i + 1}. [cyan]{s}[/cyan]" for i, s in enumerate(steps)],
                    "",
                    "[bold]Затем в Claude Code:[/bold]",
                    "  • [cyan]/brainstorm[/cyan] — описать идею",
                    "  • [cyan]/dev[/cyan] — реализовать фичу (pipeline)",
                    "  • [cyan]/team фича[/cyan] — multi-agent разработка",
                ]
            ),
            title="[bold]Готово[/bold]",
            border_style="green",
        )
    )


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------


@click.command()
@click.option("--template", "-t", help="Имя шаблона (django-react-saas, api-only, ...)")
@click.option("--name", "-n", help="Название проекта")
@click.option(
    "--output", "-o", default=".", show_default=True, help="Директория вывода"
)
@click.option(
    "--defaults", is_flag=True, help="Использовать дефолтные значения без вопросов"
)
@click.option("--var", "-v", multiple=True, help="Переопределить переменную: key=value")
@click.option("--no-post-create", is_flag=True, help="Пропустить post_create команды")
def cli(
    template: str | None,
    name: str | None,
    output: str,
    defaults: bool,
    var: tuple[str, ...],
    no_post_create: bool,
) -> None:
    """Создать новый проект из шаблона."""
    console.print(
        Panel(
            "[bold cyan]AI Dev Workflow — Project Scaffolder[/bold cyan]",
            border_style="cyan",
        )
    )

    available = list_templates()
    if not available:
        raise click.ClickException(f"Нет шаблонов в {TEMPLATES_DIR}")

    # Choose template
    if not template:
        table = Table(show_header=True, header_style="bold")
        table.add_column("#", style="dim", width=3)
        table.add_column("Шаблон")
        table.add_column("Описание")
        for i, t in enumerate(available, 1):
            try:
                meta = load_template_meta(t)
                desc = meta.get("description", "")
            except Exception:
                desc = ""
            table.add_row(str(i), t, desc)
        console.print(table)

        choice = Prompt.ask("Выбери шаблон (номер или название)", default="1")
        try:
            idx = int(choice) - 1
            template = available[idx]
        except (ValueError, IndexError):
            if choice in available:
                template = choice
            else:
                raise click.ClickException(f"Неверный выбор: {choice}")

    meta = load_template_meta(template)
    console.print(f"\n[bold]Шаблон:[/bold] {meta.get('display_name', template)}")
    if meta.get("description"):
        console.print(f"[dim]{meta['description']}[/dim]\n")

    # Parse --var overrides
    overrides: dict[str, str] = {}
    for v in var:
        if "=" not in v:
            raise click.ClickException(
                f"--var должен быть в формате key=value, получено: {v}"
            )
        k, val = v.split("=", 1)
        overrides[k] = val

    if name:
        overrides["project_name"] = name

    # Resolve variables
    if defaults or not sys.stdin.isatty():
        context = resolve_variables_defaults(meta, overrides)
    else:
        context = resolve_variables_interactive(meta, overrides)

    context["template_type"] = template
    context["template_display_name"] = meta.get("display_name", template)

    # Confirm summary
    console.print("\n[bold]Параметры проекта:[/bold]")
    for k, v in context.items():
        if not k.startswith("template_"):
            console.print(f"  {k}: [cyan]{v}[/cyan]")

    if not defaults and sys.stdin.isatty():
        if not Confirm.ask("\nВсё верно?", default=True):
            console.print("[yellow]Отменено.[/yellow]")
            return

    # Scaffold
    output_dir = Path(output).expanduser().resolve()
    scaffold_project(template, context, output_dir)

    project_slug = context.get("project_slug", "project")
    dest_root = output_dir / project_slug

    # Post-create
    if not no_post_create:
        run_post_create(meta, dest_root)

    print_next_steps(context, dest_root, meta)


if __name__ == "__main__":
    cli()
