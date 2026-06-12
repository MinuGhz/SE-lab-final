from django.core.management.base import BaseCommand

from monitor.models import ProbeResult
from monitor.services.probes import run_probe
from monitor.services.ranking import latest_ranked_results


class Command(BaseCommand):
    help = "Probe mirrors and print a ranked table."

    def add_arguments(self, parser):
        parser.add_argument("--service", default="all")
        parser.add_argument("--rank-only", action="store_true")

    def handle(self, *args, **options):
        service = options["service"].lower()
        if not options["rank_only"]:
            self.run_with_progress(service)
        results = latest_ranked_results(service)
        self.print_table(results)

    def run_with_progress(self, service: str):
        try:
            from rich.console import Console
            from rich.progress import BarColumn, Progress, SpinnerColumn, TextColumn, TimeElapsedColumn
        except Exception:
            self.stdout.write("Starting scan...")
            return run_probe(service_slug=service, trigger="cli")

        console = Console()
        task_id = None
        progress = Progress(
            SpinnerColumn(),
            TextColumn("[bold cyan]{task.description}"),
            BarColumn(bar_width=None, complete_style="green", finished_style="bold green", pulse_style="cyan"),
            TextColumn("[progress.percentage]{task.percentage:>3.0f}%"),
            TextColumn("[magenta]{task.completed:.0f}/{task.total:.0f}"),
            TimeElapsedColumn(),
            console=console,
        )

        def update(total, current, endpoint, measurement, result):
            nonlocal task_id
            if task_id is None:
                task_id = progress.add_task("Scanning mirrors", total=total)
            color = "green" if measurement.status == ProbeResult.ONLINE else "red"
            status = "online" if measurement.status == ProbeResult.ONLINE else "offline"
            latency = "-" if measurement.latency_ms is None else f"{measurement.latency_ms:.0f} ms"
            console.log(
                f"[{color}]{status}[/{color}] "
                f"[bold]{endpoint.provider}[/bold] "
                f"{endpoint.service.slug} latency={latency}"
            )
            progress.update(task_id, completed=current)

        with progress:
            run = run_probe(service_slug=service, trigger="cli", on_progress=update)
            if task_id is None:
                task_id = progress.add_task("Scanning mirrors", total=0)
            progress.update(task_id, completed=progress.tasks[task_id].total, description=f"Scan #{run.id} complete")
        return run

    def print_table(self, results: list[ProbeResult]) -> None:
        try:
            from rich.console import Console
            from rich.table import Table
        except Exception:
            for index, result in enumerate(results, start=1):
                self.stdout.write(f"{index}. {result.endpoint.provider} {result.endpoint.service.slug} {result.status} {result.score}")
            return

        table = Table(title="Iranian Mirror Ranking", show_lines=True)
        for column in ["#", "Provider", "Service", "Status", "Latency", "Download", "Upload", "Score"]:
            table.add_column(column)
        for index, result in enumerate(results, start=1):
            status = "[green]online[/green]" if result.status == ProbeResult.ONLINE else "[red]offline[/red]"
            table.add_row(
                str(index),
                str(result.endpoint.provider),
                result.endpoint.service.slug,
                status,
                "-" if result.latency_ms is None else f"{result.latency_ms:.0f} ms",
                "-" if result.download_kbps is None else f"{result.download_kbps:.0f} KB/s",
                result.upload_label,
                f"{result.score:.2f}",
            )
        Console().print(table)
