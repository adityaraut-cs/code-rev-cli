from rich.console import Console
from rich.panel import Panel
from rich.text import Text
from rich import box


console = Console()


def print_banner(title: str = "Code-Rev CLI"):
    text = Text(title, style="bold blue")
    console.rule(text)


def print_result(result: str, title: str = "AI Code Review"):
    console.print(
        Panel(
            result,
            title=title,
            title_align="left",
            border_style="cyan",
            box=box.ROUNDED,
        )
    )


def print_panel(title: str, content: str, style: str = "green"):
    console.print(
        Panel(
            content,
            title=title,
            title_align="left",
            border_style=style,
            box=box.ROUNDED,
        )
    )

