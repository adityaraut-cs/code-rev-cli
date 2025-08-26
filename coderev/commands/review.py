import typer
from coderev.services.ai import review_code
from coderev.utils.file_ops import read_file
from coderev.utils.output import print_result, print_banner
from coderev.utils.lang import infer_fence_label_from_filename


def review(file: str, lang: str | None = None):
    """Review a single code file using AI."""
    print_banner("Code-Rev CLI • Review")
    code = read_file(file)
    fence_label = lang or infer_fence_label_from_filename(file) or ""
    feedback = review_code(code, fence_label=fence_label)
    print_result(feedback)

