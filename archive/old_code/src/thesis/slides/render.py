"""Turn a finished HTML deck into a PDF with headless Chrome."""

import subprocess
from pathlib import Path

CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"


def html_to_jpg(html_path: Path, jpg_path: Path, width: int, height: int) -> None:
    """Screenshot the HTML page at twice the size and save it as a JPG."""
    png_path = jpg_path.with_suffix(".png")
    command = [
        CHROME,
        "--headless=new",
        "--disable-gpu",
        "--hide-scrollbars",
        "--force-device-scale-factor=2",
        f"--window-size={width},{height}",
        f"--screenshot={png_path}",
        html_path.as_uri(),
    ]
    subprocess.run(command, check=True, capture_output=True)
    # sips ships with macOS and converts the PNG to JPG without extra packages.
    subprocess.run(
        ["sips", "-s", "format", "jpeg", str(png_path), "--out", str(jpg_path)],
        check=True,
        capture_output=True,
    )
    png_path.unlink()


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
