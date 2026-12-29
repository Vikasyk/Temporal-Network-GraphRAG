"""Build a local HTML reading copy of the report from the verified Markdown."""
from pathlib import Path
import re

import mistune

from src.common import ROOT

style = """
body{max-width:930px;margin:0 auto;padding:4rem 5vw;color:#182f43;background:#fff;
font:17px/1.65 'Segoe UI',sans-serif} h1,h2{line-height:1.2;letter-spacing:-.025em}
h1{font-size:clamp(2rem,5vw,3.15rem);border-top:6px solid #087e85;padding-top:1.4rem}
h2{font-size:1.55rem;margin:2.5rem 0 .8rem;border-top:1px solid #d5e2e4;padding-top:1.3rem}
a{color:#086c73;text-underline-offset:3px}table{border-collapse:collapse;width:100%;font-size:.93rem}
th{background:#17344b;color:white}td,th{padding:.6rem .7rem;text-align:left}
td{border-bottom:1px solid #d5e2e4}tr:nth-child(even){background:#f0f7f7}
img{display:block;max-width:100%;height:auto;margin:auto}
pre{padding:1.3rem;overflow-x:auto;background:#f0f7f7;font-size:.9rem;border-left:4px solid #087e85}
@media print{body{padding:0;font-size:10.5pt}h2,h1{break-after:avoid}img{max-height:75vh}
table,pre,img{break-inside:avoid}td,th{font-size:9pt}th{color:#182f43}a{color:inherit}}
"""


def main():
    docs = ROOT/"docs"
    files = [ROOT/"README.md", ROOT/"PROGRESS.md",*docs.glob("*.md"),*(ROOT/"research").glob("*.md")]
    for path in files:
        for target in re.findall(r"\]\(([^)]+)\)",path.read_text(encoding="utf8")):
            if not target.startswith(("https://","http://","#")) and not (path.parent/target).exists():
                raise FileNotFoundError(f"{path.name} links to {target}")
    source = docs/"milestone_1_report.md"
    render = mistune.create_markdown(plugins=["table"])
    body = render(source.read_text(encoding="utf8"))
    out = source.with_suffix(".html")
    out.write_text(f'<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" '
                   f'content="width=device-width, initial-scale=1"><title>LANL network graphs • Milestone 1</title>'
                   f'<style>{style}</style><main>{body}</main></html>', encoding="utf8")
    print("Checked local links in",len(files),"documents.",body.count("<h2>"),"sections and",body.count("<img"),"figures.")


if __name__=="__main__":
    main()
