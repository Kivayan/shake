from __future__ import annotations

from rich.console import Console
from rich.progress import BarColumn, Progress, SpinnerColumn, TextColumn, TimeElapsedColumn
from rich.table import Table

from image_creator.models import RunManifest


class RunProgress:
    def __init__(self) -> None:
        self.console = Console()
        self._progress = Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            BarColumn(),
            TextColumn("{task.completed}/{task.total}"),
            TimeElapsedColumn(),
            console=self.console,
            transient=True,
        )
        self._task_id: int | None = None

    def start(self, total: int) -> None:
        self._progress.start()
        self._task_id = self._progress.add_task("Generating images", total=total)

    def advance(self, message: str) -> None:
        if self._task_id is None:
            return
        self._progress.update(self._task_id, advance=1, description=message)

    def stop(self) -> None:
        self._progress.stop()

    def print_prompt_preview(self, cocktail_id: str, prompt: str) -> None:
        self.console.print(f"[bold]{cocktail_id}[/bold]")
        self.console.print(prompt)
        self.console.print()

    def print_summary(self, manifest: RunManifest, manifest_path: str) -> None:
        table = Table(title="Run Summary")
        table.add_column("Status")
        table.add_column("Count", justify="right")
        table.add_row("success", str(manifest.counts.success))
        table.add_row("failed", str(manifest.counts.failed))
        table.add_row("skipped", str(manifest.counts.skipped))
        self.console.print(table)
        if manifest.interrupted:
            self.console.print("[yellow]Run interrupted by Ctrl+C[/yellow]")
        self.console.print(f"Manifest: {manifest_path}")
