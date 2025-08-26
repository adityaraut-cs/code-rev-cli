import typer
from coderev.commands.review import review as review_impl
from coderev.services.ai import ask_prompt, diagnose as diagnose_service
from coderev.utils.output import print_banner, print_panel

app = typer.Typer(help="Code-Rev CLI: AI-powered code review CLI tool.")

# Use a sub-app to force explicit subcommand style: `review <file>`
review_app = typer.Typer(help="Commands related to reviewing code files.")
app.add_typer(review_app, name="review")


@review_app.callback(invoke_without_command=True)
def review(
    file: str = typer.Argument(..., help="Path to a code file to review"),
    lang: str = typer.Option(None, "--lang", help="Language fence label override (e.g., python)"),
):
    """Review a single code file using AI."""
    review_impl(file, lang)


@app.command("ask")
def ask(prompt: str = typer.Argument(..., help="Prompt to send to the model")):
    """Send a custom prompt to the model and print the response."""
    print_banner("Code-Rev CLI • Ask")
    result = ask_prompt(prompt)
    print_panel("AI Response", result, style="magenta")


@app.command("diagnose")
def diagnose():
    """Check configuration and model connectivity."""
    print_banner("Code-Rev CLI • Diagnose")
    print_panel("Status", diagnose_service(), style="yellow")

if __name__ == "__main__":
    app()

