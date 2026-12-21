"""Build report/Project_Report.md (tables filled in) and report/Project_Report.pdf.

Run from the project root after src.run_all and src.report_tables:
    python -m src.build_report
The PDF needs pandoc and a Chrome/Chromium binary; if either is missing only the
Markdown report is written.
"""
import re
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPORT = ROOT / "report"

CSS = """
body { font-family: 'Georgia', serif; max-width: 52em; margin: auto; font-size: 10.5pt;
       line-height: 1.45; color: #111; }
h1 { font-size: 1.45em; border-bottom: 1px solid #999; margin-top: 1.6em; }
h2 { font-size: 1.15em; }
header h1.title { font-size: 1.9em; border: none; text-align: center; margin-top: 3em; }
p.subtitle { text-align: center; font-size: 1.15em; }
p.author, p.date { text-align: center; margin: 0.2em; }
header { page-break-after: always; }
table { border-collapse: collapse; margin: 0.8em 0; font-size: 8.3pt; width: 100%; }
th, td { border: 1px solid #bbb; padding: 2px 5px; text-align: left; }
th { background: #eee; }
td { font-variant-numeric: tabular-nums; }
img { max-width: 100%; display: block; margin: 0.5em auto; }
figure { page-break-inside: avoid; margin: 1em 0; }
figcaption { font-size: 0.9em; text-align: center; color: #333; }
pre { background: #f4f4f4; padding: 0.6em; font-size: 8.5pt; page-break-inside: avoid; }
code { font-size: 0.92em; }
li { page-break-inside: avoid; break-inside: avoid; }
h1, h2, h3 { page-break-after: avoid; break-after: avoid; }
h1 + ol, h1 + ul { page-break-before: avoid; break-before: avoid; }
p, figure, table { orphans: 3; widows: 3; }
@page { size: A4; margin: 18mm 16mm; }
"""


def fill_tables(template, tables_md):
    sections = {}
    for block in re.split(r"^## ", tables_md, flags=re.M)[1:]:
        name, _, body = block.partition("\n")
        sections[name.strip()] = body.strip()

    def repl(m):
        name = m.group(1).strip()
        if name not in sections:
            raise KeyError(f"no generated table called {name!r}")
        return sections[name]

    return re.sub(r"\{\{TABLE:\s*([^}]+)\}\}", repl, template)


def find_chrome():
    for name in ("google-chrome", "chromium", "chromium-browser", "chrome"):
        if shutil.which(name):
            return shutil.which(name)
    mac = Path("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
    return str(mac) if mac.exists() else None


def main():
    template = (REPORT / "report_template.md").read_text()
    tables = (REPORT / "generated_tables.md").read_text()
    template = re.sub(r"<!-- Source template.*?-->\n", "", template, flags=re.S)
    text = fill_tables(template, tables)
    md_path = REPORT / "Project_Report.md"
    md_path.write_text(text)
    print("Wrote report/Project_Report.md")

    chrome = find_chrome()
    if not shutil.which("pandoc") or not chrome:
        print("pandoc or Chrome not found: skipping the PDF")
        return
    css = REPORT / "report.css"
    css.write_text(CSS)
    html = REPORT / "Project_Report.html"
    subprocess.run(["pandoc", str(md_path), "-s", "--mathml", "--embed-resources",
                    "--css", str(css), "--resource-path", str(REPORT),
                    "-o", str(html)], check=True, cwd=REPORT)
    pdf = REPORT / "Project_Report.pdf"
    subprocess.run([chrome, "--headless", "--no-sandbox", "--disable-gpu",
                    "--no-pdf-header-footer", f"--print-to-pdf={pdf}", html.as_uri()],
                   check=True, capture_output=True)
    html.unlink()
    css.unlink()
    print("Wrote report/Project_Report.pdf")


if __name__ == "__main__":
    main()
