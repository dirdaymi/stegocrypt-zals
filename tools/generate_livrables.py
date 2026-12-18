"""Génère le rapport HTML/PDF et la présentation Markdown/HTML/PPTX/PDF.

    python tools/generate_livrables.py
    python tools/generate_livrables.py --skip-pdf
    python tools/generate_livrables.py --chrome /chemin/vers/chrome

Les images sont intégrées aux fichiers HTML et au PowerPoint. Les PDF sont
produits par Chrome/Chromium en mode headless, puis vérifiés avec pypdf.
"""

from __future__ import annotations

import argparse
import base64
from io import BytesIO
import json
import mimetypes
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

import markdown
from PIL import Image
from pypdf import PdfReader, PdfWriter
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.util import Inches, Pt
from reportlab.pdfgen import canvas

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from stegocrypt.console import configure_console  # noqa: E402

REPORT = ROOT / "rapport"
SLIDES = ROOT / "presentation"
NAVY = "0B1220"
NAVY_2 = "111C33"
CYAN = "22D3EE"
WHITE = "F8FAFC"
MUTED = "CBD5E1"
ORANGE = "FB923C"
GREEN = "34D399"


def data_uri(path: Path) -> str:
    mime = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
    encoded = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:{mime};base64,{encoded}"


def embed_markdown_images(html_text: str, base_dir: Path) -> str:
    def replace(match: re.Match) -> str:
        source = match.group(1)
        if source.startswith(("data:", "http://", "https://")):
            return match.group(0)
        path = (base_dir / source).resolve()
        if not path.is_file():
            raise FileNotFoundError(f"Image référencée introuvable : {path}")
        return f'src="{data_uri(path)}"'

    return re.sub(r'src="([^"]+)"', replace, html_text)


REPORT_CSS = """
@page { size: A4; margin: 17mm 17mm 19mm 17mm; }
* { box-sizing: border-box; }
html { -webkit-print-color-adjust: exact; print-color-adjust: exact; }
body { margin: 0 auto; max-width: 176mm; color: #172033; background: white;
       font-family: "Segoe UI", Arial, sans-serif; font-size: 10.4pt; line-height: 1.5; }
h1, h2, h3 { color: #0b3450; line-height: 1.2; break-after: avoid; }
h1 { font-size: 25pt; border-bottom: 3px solid #0891b2; padding-bottom: 4mm; }
h2 { font-size: 17pt; margin-top: 8mm; border-bottom: 1px solid #99c7d5; padding-bottom: 1.5mm; }
h3 { font-size: 12.5pt; margin-top: 5mm; }
p { margin: 2.2mm 0; }
ul, ol { padding-left: 6mm; }
li { margin: 1mm 0; }
table { width: 100%; border-collapse: collapse; margin: 4mm 0; font-size: 8.8pt;
        break-inside: avoid; }
th { color: white; background: #0b4563; padding: 2mm; text-align: left; }
td { border-bottom: 1px solid #cbd5e1; padding: 1.8mm; vertical-align: top; }
tr:nth-child(even) td { background: #f1f5f9; }
pre { padding: 3mm; background: #0f172a; color: #e2e8f0; border-radius: 2mm;
      white-space: pre-wrap; overflow-wrap: anywhere; font-size: 8.3pt; line-height: 1.4;
      break-inside: avoid; }
code { font-family: Consolas, "Courier New", monospace; }
p code, li code, td code { color: #9f1239; background: #fff1f2; padding: 0 1mm; }
pre code { color: inherit; background: transparent; padding: 0; }
img { display: block; max-width: 100%; max-height: 158mm; object-fit: contain;
      margin: 4mm auto; break-inside: avoid; }
a { color: #0e7490; overflow-wrap: anywhere; }
.cover { height: 235mm; display: flex; flex-direction: column; justify-content: center;
         text-align: center; padding: 15mm; color: white; background: linear-gradient(145deg, #08111f, #0e4f68);
         border-radius: 4mm; }
.cover h1 { color: white; border: 0; font-size: 43pt; margin: 0 0 8mm; }
.cover h2 { color: #67e8f9; border: 0; font-size: 23pt; margin: 0 0 15mm; }
.cover p { color: white; font-size: 12pt; line-height: 1.8; }
.page-break { break-after: page; }
@media print { body { max-width: none; } a { color: #0e7490; text-decoration: none; } }
"""


def build_report_html() -> Path:
    source = REPORT / "RAPPORT.md"
    body = markdown.markdown(
        source.read_text(encoding="utf-8"),
        extensions=["tables", "fenced_code", "toc", "md_in_html"],
    )
    body = embed_markdown_images(body, REPORT)
    document = f"""<!doctype html>
<html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<title>StegoCrypt — Rapport</title><style>{REPORT_CSS}</style></head>
<body>{body}</body></html>"""
    output = REPORT / "StegoCrypt_Rapport.html"
    output.write_text(document, encoding="utf-8", newline="\n")
    return output


def bullets_html(items: list[str]) -> str:
    return "<ul>" + "".join(f"<li>{item}</li>" for item in items) + "</ul>"


def slide_content(slide: dict) -> str:
    kind = slide.get("kind", "content")
    bullets = bullets_html(slide.get("bullets", []))
    diagram = slide.get("diagram", [])
    diagram_html = ""
    if diagram:
        cards = "".join(f'<div class="card">{item.replace(chr(10), "<br>")}</div>' for item in diagram)
        diagram_html = f'<div class="diagram count-{len(cards)}">{cards}</div>'
    code = slide.get("code", [])
    code_html = ""
    if code:
        code_html = "<pre>" + "\n\n".join(code) + "</pre>"
    images = slide.get("images", [])
    image_html = ""
    if images:
        tags = "".join(
            f'<div class="image-frame"><img src="{data_uri((SLIDES / relative).resolve())}" alt="Illustration"></div>'
            for relative in images
        )
        image_html = f'<div class="images images-{len(images)}">{tags}</div>'
    if kind == "cover":
        return f'<div class="cover-layout"><div><h1>{slide["title"]}</h1><h2>{slide["subtitle"]}</h2>{bullets}</div>{image_html}</div>'
    title = f'<h2 class="slide-title">{slide["title"]}</h2>'
    if kind == "image":
        return f'{title}<div class="split"><div>{bullets}</div>{image_html}</div>'
    if kind == "images":
        return f'{title}<div class="compact">{bullets}</div>{image_html}'
    if kind == "demo":
        return f'{title}<div class="demo-bullets">{bullets}</div>{code_html}'
    return f'{title}<div class="main-content">{bullets}{diagram_html}{code_html}</div>'


SLIDE_CSS = """
@page { size: 1280px 720px; margin: 0; }
* { box-sizing: border-box; }
html, body { margin: 0; padding: 0; background: #020617; font-family: "Segoe UI", Arial, sans-serif;
             -webkit-print-color-adjust: exact; print-color-adjust: exact; }
.slide { position: relative; width: 1280px; height: 720px; padding: 54px 66px 48px;
         color: #f8fafc; background: radial-gradient(circle at 92% 8%, #164e63 0, #0b1220 38%, #080d18 100%);
         overflow: hidden; page-break-after: always; }
.slide:last-child { page-break-after: auto; }
.slide::before { content: ""; position: absolute; left: 0; top: 0; width: 12px; height: 100%; background: #22d3ee; }
h1 { font-size: 70px; margin: 0 0 18px; letter-spacing: -2px; }
h2 { font-weight: 600; }
.cover-layout h2 { color: #67e8f9; font-size: 31px; line-height: 1.25; margin: 0 0 35px; }
.slide-title { font-size: 42px; line-height: 1.12; margin: 0 0 30px; padding-bottom: 18px;
               border-bottom: 2px solid #22d3ee; }
ul { margin: 0; padding-left: 28px; }
li { font-size: 25px; line-height: 1.35; margin: 0 0 17px; }
.cover-layout { display: grid; grid-template-columns: 1.05fr .95fr; gap: 42px; align-items: center; height: 100%; }
.cover-layout li { font-size: 20px; color: #cbd5e1; }
.cover-layout .images { height: 460px; }
.main-content { padding-top: 12px; }
.main-content > ul { max-width: 1120px; }
.diagram { display: flex; gap: 18px; align-items: stretch; margin-top: 42px; }
.card { flex: 1; min-height: 150px; display: flex; align-items: center; justify-content: center;
        padding: 22px; text-align: center; white-space: normal; font-size: 23px; line-height: 1.4;
        color: #e0f2fe; background: #111c33; border: 2px solid #0e7490; border-radius: 18px;
        box-shadow: 0 12px 30px #0004; }
.count-5 .card { font-size: 18px; padding: 14px; }
.count-4 .card { font-size: 20px; }
.split { display: grid; grid-template-columns: 32% 68%; gap: 24px; align-items: center; height: 515px; }
.split li { font-size: 21px; margin-bottom: 22px; }
.images { display: grid; gap: 16px; height: 100%; align-items: center; }
.images-2 { grid-template-columns: 1fr 1fr; height: 390px; }
.image-frame { width: 100%; height: 100%; display: flex; align-items: center; justify-content: center;
               background: white; border-radius: 14px; padding: 9px; overflow: hidden; }
.image-frame img { max-width: 100%; max-height: 100%; object-fit: contain; }
.compact ul { columns: 2; column-gap: 50px; margin-bottom: 18px; }
.compact li { font-size: 19px; margin-bottom: 10px; break-inside: avoid; }
.demo-bullets li { font-size: 22px; margin-bottom: 11px; }
pre { margin: 22px 0 0; padding: 22px; color: #a5f3fc; background: #020617;
      border: 1px solid #155e75; border-radius: 12px; white-space: pre-wrap; overflow-wrap: anywhere;
      font: 16px/1.45 Consolas, monospace; }
.footer { position: absolute; left: 66px; right: 50px; bottom: 22px; display: flex; justify-content: space-between;
          color: #94a3b8; font-size: 15px; letter-spacing: .5px; }
@media screen { .slide { margin: 24px auto; box-shadow: 0 20px 70px #000; } }
@media print { html, body { width: 1280px; } .slide { margin: 0; } }
"""


def build_slides_html(slides: list[dict]) -> Path:
    sections = []
    for slide in slides:
        sections.append(
            f'<section class="slide" id="slide-{slide["number"]}">'
            f'{slide_content(slide)}<div class="footer"><span>{slide["duration"]}</span>'
            f'<span>{slide["number"]:02d} / {len(slides):02d}</span></div></section>'
        )
    document = f"""<!doctype html><html lang="fr"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width"><title>StegoCrypt — Exposé</title>
<style>{SLIDE_CSS}</style></head><body>{''.join(sections)}</body></html>"""
    output = SLIDES / "StegoCrypt_Expose.html"
    output.write_text(document, encoding="utf-8", newline="\n")
    return output


def build_slides_markdown(slides: list[dict]) -> None:
    lines = [
        "# StegoCrypt — support oral en solo",
        "",
        "Source : `slides.json`. Les notes sont également intégrées au PowerPoint.",
        "",
    ]
    for slide in slides:
        lines.append(f'## {slide["number"]}. {slide["title"]} ({slide["duration"]})')
        lines.append("")
        if slide.get("subtitle"):
            lines.extend([f'**{slide["subtitle"]}**', ""])
        lines.extend(f"- {item}" for item in slide.get("bullets", []))
        if slide.get("diagram"):
            lines.extend(["", " → ".join(item.replace("\n", " — ") for item in slide["diagram"])])
        if slide.get("code"):
            lines.extend(["", "```bash", *slide["code"], "```"])
        if slide.get("images"):
            lines.extend(["", "Visuels : " + ", ".join(f"`{item}`" for item in slide["images"])])
        lines.extend(["", f'**Note orateur :** {slide["notes"]}', ""])
    (SLIDES / "EXPOSE.md").write_text("\n".join(lines), encoding="utf-8", newline="\n")


def rgb(value: str) -> RGBColor:
    return RGBColor.from_string(value)


def add_rect(slide, x, y, w, h, fill, line=None, radius=True):
    shape = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE,
        Inches(x), Inches(y), Inches(w), Inches(h),
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = rgb(fill)
    shape.line.color.rgb = rgb(line or fill)
    return shape


def add_text(slide, text, x, y, w, h, size=24, color=WHITE, bold=False,
             font="Segoe UI", align=None):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    frame = box.text_frame
    frame.clear()
    frame.word_wrap = True
    frame.margin_left = frame.margin_right = Inches(0.02)
    frame.margin_top = frame.margin_bottom = Inches(0.02)
    paragraph = frame.paragraphs[0]
    paragraph.text = text
    if align is not None:
        paragraph.alignment = align
    for run in paragraph.runs:
        run.font.name = font
        run.font.size = Pt(size)
        run.font.bold = bold
        run.font.color.rgb = rgb(color)
    return box


def add_bullets(slide, items, x, y, w, h, size=23, color=WHITE):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    frame = box.text_frame
    frame.clear()
    frame.word_wrap = True
    frame.margin_left = frame.margin_right = Inches(0.02)
    for index, item in enumerate(items):
        paragraph = frame.paragraphs[0] if index == 0 else frame.add_paragraph()
        paragraph.text = f"• {item}"
        paragraph.space_after = Pt(size * 0.55)
        paragraph.line_spacing = 1.08
        for run in paragraph.runs:
            run.font.name = "Segoe UI"
            run.font.size = Pt(size)
            run.font.color.rgb = rgb(color)
    return box


def add_picture_contain(slide, path: Path, x, y, w, h):
    with Image.open(path) as image:
        iw, ih = image.size
    scale = min(w / iw, h / ih)
    width, height = iw * scale, ih * scale
    px, py = x + (w - width) / 2, y + (h - height) / 2
    add_rect(slide, x, y, w, h, "FFFFFF", "FFFFFF")
    slide.shapes.add_picture(str(path), Inches(px), Inches(py), Inches(width), Inches(height))


def base_slide(prs: Presentation, data: dict):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    background = slide.background.fill
    background.solid()
    background.fore_color.rgb = rgb(NAVY)
    add_rect(slide, 0, 0, 0.12, 7.5, CYAN, CYAN, radius=False)
    if data.get("kind") != "cover":
        add_text(slide, data["title"], 0.65, 0.42, 11.9, 0.72, size=31, bold=True)
        add_rect(slide, 0.65, 1.18, 12.0, 0.025, CYAN, CYAN, radius=False)
    add_text(slide, data["duration"], 0.65, 7.12, 1.2, 0.22, size=10, color=MUTED)
    add_text(slide, f'{data["number"]:02d} / 14', 11.55, 7.12, 1.0, 0.22, size=10, color=MUTED)
    notes = data.get("notes")
    if notes:
        try:
            slide.notes_slide.notes_text_frame.text = notes
        except (AttributeError, NotImplementedError):
            pass
    return slide


def build_pptx(slides: list[dict]) -> Path:
    prs = Presentation()
    prs.slide_width = Inches(13.333333)
    prs.slide_height = Inches(7.5)
    prs.core_properties.title = "StegoCrypt — LSB et AES-256-GCM"
    prs.core_properties.author = "Louki (dirdaymi) — groupe ZALS"
    prs.core_properties.subject = "Projet de cryptographie — sujet 4"
    prs.core_properties.keywords = "LSB, AES-256-GCM, scrypt, stéganographie"

    for data in slides:
        slide = base_slide(prs, data)
        kind = data.get("kind", "content")
        bullets = data.get("bullets", [])
        if kind == "cover":
            add_text(slide, data["title"], 0.72, 1.05, 5.9, 1.0, size=48, bold=True)
            add_text(slide, data["subtitle"], 0.72, 2.05, 5.65, 1.3, size=25, color=CYAN)
            add_bullets(slide, bullets, 0.75, 3.75, 5.55, 2.1, size=16, color=MUTED)
            add_picture_contain(slide, (SLIDES / data["images"][0]).resolve(), 7.05, 1.15, 5.45, 4.85)
            continue
        if kind == "image":
            add_bullets(slide, bullets, 0.7, 1.55, 3.6, 4.95, size=18)
            add_picture_contain(slide, (SLIDES / data["images"][0]).resolve(), 4.55, 1.45, 8.0, 5.25)
            continue
        if kind == "images":
            add_bullets(slide, bullets, 0.7, 1.3, 11.9, 1.5, size=15)
            add_picture_contain(slide, (SLIDES / data["images"][0]).resolve(), 0.7, 3.0, 5.85, 3.65)
            add_picture_contain(slide, (SLIDES / data["images"][1]).resolve(), 6.8, 3.0, 5.85, 3.65)
            continue
        if kind == "demo":
            add_bullets(slide, bullets, 0.72, 1.42, 11.85, 1.55, size=18)
            add_rect(slide, 0.72, 3.2, 11.85, 3.25, "020617", "155E75")
            add_text(slide, "\n\n".join(data["code"]), 0.95, 3.45, 11.35, 2.75,
                     size=12, color="A5F3FC", font="Consolas")
            continue

        bullet_height = 1.1 + len(bullets) * 0.52
        add_bullets(slide, bullets, 0.75, 1.48, 11.75, min(bullet_height, 3.6),
                    size=22 if len(bullets) <= 4 else 20)
        diagram = data.get("diagram", [])
        if diagram:
            y = 4.25 if len(bullets) >= 3 else 3.25
            height = 1.65 if len(bullets) >= 3 else 2.5
            gap = 0.16
            width = (11.8 - gap * (len(diagram) - 1)) / len(diagram)
            for index, item in enumerate(diagram):
                x = 0.72 + index * (width + gap)
                add_rect(slide, x, y, width, height, NAVY_2, "0E7490")
                add_text(slide, item, x + 0.1, y + 0.2, width - 0.2, height - 0.4,
                         size=14 if len(diagram) >= 5 else 17, color="E0F2FE", align=1)

    output = SLIDES / "StegoCrypt_Expose.pptx"
    prs.save(output)
    return output


def find_chrome(explicit: str | None) -> str:
    if explicit:
        path = shutil.which(explicit) or explicit
        if Path(path).is_file():
            return str(Path(path).resolve())
        raise FileNotFoundError(f"Navigateur introuvable : {explicit}")
    candidates = ["google-chrome", "chromium", "chromium-browser", "chrome", "msedge"]
    for name in candidates:
        found = shutil.which(name)
        if found:
            return found
    paths = []
    if sys.platform == "win32":
        for variable in ("PROGRAMFILES", "PROGRAMFILES(X86)", "LOCALAPPDATA"):
            base = os.environ.get(variable)
            if base:
                paths.extend([
                    Path(base) / "Google/Chrome/Application/chrome.exe",
                    Path(base) / "Microsoft/Edge/Application/msedge.exe",
                    Path(base) / "Chromium/Application/chrome.exe",
                ])
    elif sys.platform == "darwin":
        paths.extend([
            Path("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"),
            Path("/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge"),
        ])
    for path in paths:
        if path.is_file():
            return str(path)
    raise FileNotFoundError("Chrome/Chromium est requis pour les PDF ; utilisez --chrome ou --skip-pdf.")


def print_pdf(chrome: str, html_path: Path, pdf_path: Path) -> None:
    with tempfile.TemporaryDirectory(prefix="stegocrypt-chrome-") as profile:
        command = [
            chrome,
            "--headless=new",
            "--disable-gpu",
            "--disable-extensions",
            "--disable-background-networking",
            "--no-first-run",
            "--allow-file-access-from-files",
            "--run-all-compositor-stages-before-draw",
            "--virtual-time-budget=1500",
            "--no-pdf-header-footer",
            f"--user-data-dir={profile}",
            f"--print-to-pdf={pdf_path.resolve()}",
            html_path.resolve().as_uri(),
        ]
        completed = subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                   timeout=120, check=False)
    if completed.returncode or not pdf_path.is_file():
        error = completed.stderr.decode("utf-8", errors="replace")
        raise RuntimeError(f"Échec de génération de {pdf_path.name} :\n{error}")


def add_page_numbers(pdf_path: Path, title: str) -> None:
    writer = PdfWriter(clone_from=str(pdf_path))
    total = len(writer.pages)
    for index, page in enumerate(writer.pages, start=1):
        width = float(page.mediabox.width)
        height = float(page.mediabox.height)
        buffer = BytesIO()
        overlay = canvas.Canvas(buffer, pagesize=(width, height))
        overlay.setFont("Helvetica", 8)
        overlay.setFillColorRGB(0.30, 0.36, 0.42)
        overlay.drawString(36, 18, title)
        overlay.drawRightString(width - 36, 18, f"{index} / {total}")
        overlay.save()
        buffer.seek(0)
        page.merge_page(PdfReader(buffer).pages[0])
    writer.add_metadata({"/Title": title, "/Author": "Louki (dirdaymi) — groupe ZALS"})
    with pdf_path.open("wb") as stream:
        writer.write(stream)


def validate_outputs(report_pdf: Path, slides_pdf: Path, pptx_path: Path) -> None:
    report_pages = len(PdfReader(str(report_pdf)).pages)
    slide_pages = len(PdfReader(str(slides_pdf)).pages)
    deck_pages = len(Presentation(str(pptx_path)).slides)
    if report_pages < 8:
        raise ValueError(f"Rapport PDF anormalement court : {report_pages} pages")
    if slide_pages != 14 or deck_pages != 14:
        raise ValueError(f"Présentation invalide : PDF={slide_pages}, PPTX={deck_pages}, attendu=14")
    print(f"Rapport PDF : {report_pages} pages")
    print(f"Présentation : {slide_pages} pages PDF, {deck_pages} diapositives PPTX")


def main() -> None:
    configure_console()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--chrome", help="chemin vers Chrome, Chromium ou Edge")
    parser.add_argument("--skip-pdf", action="store_true", help="ne génère que les sources éditables")
    args = parser.parse_args()

    slides = json.loads((SLIDES / "slides.json").read_text(encoding="utf-8"))
    if [slide["number"] for slide in slides] != list(range(1, 15)):
        raise ValueError("La présentation doit contenir exactement les diapositives 1 à 14.")

    report_html = build_report_html()
    slides_html = build_slides_html(slides)
    build_slides_markdown(slides)
    pptx_path = build_pptx(slides)
    print(f"HTML : {report_html.name}, {slides_html.name}")
    print(f"PowerPoint : {pptx_path.name}")

    if not args.skip_pdf:
        chrome = find_chrome(args.chrome)
        report_pdf = REPORT / "StegoCrypt_Rapport.pdf"
        slides_pdf = SLIDES / "StegoCrypt_Expose.pdf"
        print_pdf(chrome, report_html, report_pdf)
        add_page_numbers(report_pdf, "StegoCrypt | Rapport de cryptographie")
        print_pdf(chrome, slides_html, slides_pdf)
        validate_outputs(report_pdf, slides_pdf, pptx_path)


if __name__ == "__main__":
    main()
