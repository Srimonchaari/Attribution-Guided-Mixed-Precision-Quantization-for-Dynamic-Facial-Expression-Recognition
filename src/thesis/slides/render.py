"""Turn a finished HTML deck into a PDF with headless Chrome."""

import subprocess
from pathlib import Path

CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"


def html_to_pdf(html_path: Path, pdf_path: Path) -> None:
    """Print the HTML deck to a PDF without browser headers or footers."""
    command = [
        CHROME,
        "--headless=new",
        "--disable-gpu",
        "--no-pdf-header-footer",
        f"--print-to-pdf={pdf_path}",
        html_path.as_uri(),
    ]
    subprocess.run(command, check=True, capture_output=True)
