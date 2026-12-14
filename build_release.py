"""Génère le dossier release/ pour le cours Vision Industrielle.

Produit :
  - release/1_Enonces/                                    (cours PDF, installation, énoncés PDF, squelettes et images)
  - release/2_Corrections/                                (corrections .py, .ipynb exécutés et .html)
  - release/VisionIndustrielle_Enonces.zip                (archive à diffuser en début de module)
  - release/VisionIndustrielle_Enonces_et_Corrections.zip (archive complète énoncés + corrections fusionnés par dossier)

Exemples d'utilisation :
  .venv\\Scripts\\python.exe build_release.py help             # Afficher l'aide complète et toutes les cibles
  .venv\\Scripts\\python.exe build_release.py                  # Tout générer (équivalent à ALL)
  .venv\\Scripts\\python.exe build_release.py ALL --skip-pptx  # Tout sauf réexport PowerPoint
  .venv\\Scripts\\python.exe build_release.py ALL-C            # Toutes les corrections (TD1-C à TD5-C)
  .venv\\Scripts\\python.exe build_release.py ALL-E            # Tous les énoncés (COURS, INSTALL, TD1..TD5, TP)
  .venv\\Scripts\\python.exe build_release.py TD1 TD1-C        # Énoncé + correction du TD1 uniquement
  .venv\\Scripts\\python.exe build_release.py TD4-C --no-zip   # Correction TD4 sans recréer les .zip
  .venv\\Scripts\\python.exe build_release.py --list           # Afficher toutes les cibles disponibles
"""

from __future__ import annotations

import argparse
import base64
import html
import mimetypes
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path
from typing import Callable

import mistune
import nbclient
import nbformat
from lxml import etree

ROOT = Path(__file__).resolve().parent
REL = ROOT / "release"
DIR_ENONCES = REL / "1_Enonces"
DIR_CORRECTIONS = REL / "2_Corrections"
ZIP_ENONCES = REL / "VisionIndustrielle_Enonces.zip"
ZIP_COMPLET = REL / "VisionIndustrielle_Enonces_et_Corrections.zip"

DIR_EVAL_ROOT = REL / "Evaluations"
DIR_EVAL_ENONCES = DIR_EVAL_ROOT / "1_Enonces"
DIR_EVAL_CORRECTIONS = DIR_EVAL_ROOT / "2_Corrections"
ZIP_EVAL_ENONCES = DIR_EVAL_ROOT / "Evaluations_Enonces.zip"
ZIP_EVAL_COMPLET = DIR_EVAL_ROOT / "Evaluations_Enonces_et_Corrections.zip"

EDGE_CANDIDATES = [
    Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"),
    Path(r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"),
]

CSS = """
@page { size: A4; margin: 18mm 16mm 18mm 16mm; }
body {
    font-family: "Segoe UI", Calibri, Arial, sans-serif;
    font-size: 10.5pt;
    line-height: 1.5;
    color: #1f2937;
    max-width: 900px;
    margin: 0 auto;
    padding: 8px;
}
h1 { font-size: 18pt; color: #0f3d6e; border-bottom: 2px solid #0f3d6e; padding-bottom: 5px; margin-top: 0; }
h2 { font-size: 13.5pt; color: #164e87; margin-top: 18px; border-bottom: 1px solid #d1d5db; padding-bottom: 3px; }
h3 { font-size: 11.5pt; color: #1e40af; margin-top: 14px; }
p { margin: 6px 0 8px 0; }
ul, ol { margin: 4px 0 10px 0; padding-left: 22px; }
li { margin-bottom: 4px; }
table { border-collapse: collapse; margin: 10px 0; width: 100%; }
th, td { border: 1px solid #cbd5e1; padding: 6px 10px; text-align: left; vertical-align: middle; }
th { background-color: #f1f5f9; font-weight: 600; }
code { background: #f3f4f6; padding: 1px 4px; border-radius: 3px; font-family: Consolas, "Courier New", monospace; font-size: 9.5pt; }
pre { background: #f8fafc; border: 1px solid #e2e8f0; border-radius: 4px; padding: 10px 12px; overflow-x: auto; font-size: 9pt; }
pre code { background: none; padding: 0; }
blockquote { border-left: 3px solid #3b82f6; background: #eff6ff; padding: 6px 12px; margin: 10px 0; color: #1e3a5f; }
hr { border: none; border-top: 1px solid #d1d5db; margin: 14px 0; }
img { max-width: 90%; height: auto; display: block; margin: 8px auto; }
img.inline { height: 22px; width: auto; vertical-align: middle; margin: 0 3px; display: inline-block; }
table img { margin: 2px auto; }
"""

MD_PARSER = mistune.create_markdown(escape=False, plugins=["table"])


def find_edge() -> Path:
    for p in EDGE_CANDIDATES:
        if p.exists():
            return p
    found = shutil.which("msedge") or shutil.which("chrome")
    if found:
        return Path(found)
    raise FileNotFoundError("Microsoft Edge (ou Chrome) introuvable pour la génération PDF.")


# ---------------------------------------------------------------------------
# Conversions Markdown / DOCX / PPTX -> HTML / PDF
# ---------------------------------------------------------------------------
def inline_images(html_str: str, base_dir: Path) -> str:
    def repl(match: re.Match) -> str:
        src = match.group(1)
        if src.startswith(("http://", "https://", "data:")):
            return match.group(0)
        p = (base_dir / src).resolve()
        if not p.exists():
            return match.group(0)
        mime, _ = mimetypes.guess_type(str(p))
        b64 = base64.b64encode(p.read_bytes()).decode("ascii")
        return f'src="data:{mime or "application/octet-stream"};base64,{b64}"'

    return re.sub(r'src="([^"]+)"', repl, html_str)


def md_to_html_str(md_path: Path, title: str, strip_associated: bool = True) -> str:
    raw = md_path.read_text(encoding="utf-8")
    if strip_associated:
        raw = re.split(r"\n---\s*\n+## Fichiers associés|\n## Fichiers associés", raw)[0].strip()
    body = inline_images(MD_PARSER(raw), md_path.parent)
    return (
        f'<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8">'
        f"<title>{html.escape(title)}</title><style>{CSS}</style></head>"
        f"<body>{body}</body></html>"
    )


def html_to_pdf(html_content: str, out_pdf: Path, edge: Path, tmp_dir: Path) -> None:
    tmp_html = tmp_dir / f"{out_pdf.stem}.html"
    tmp_html.write_text(html_content, encoding="utf-8")
    out_pdf.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [
            str(edge),
            "--headless=new",
            "--disable-gpu",
            "--no-sandbox",
            "--no-pdf-header-footer",
            f"--print-to-pdf={out_pdf}",
            tmp_html.as_uri(),
        ],
        check=True,
        capture_output=True,
        text=True,
        timeout=45,
    )
    print(f"  [PDF]  {out_pdf.relative_to(ROOT)} ({out_pdf.stat().st_size // 1024} Ko)")


def md_to_pdf(md_path: Path, out_pdf: Path, title: str, edge: Path, tmp_dir: Path) -> None:
    html_to_pdf(md_to_html_str(md_path, title, strip_associated=True), out_pdf, edge, tmp_dir)


def docx_to_pdf(docx_path: Path, out_pdf: Path, title: str, edge: Path, tmp_dir: Path) -> None:
    W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
    A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
    R = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
    WP = "{http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing}"
    parts: list[str] = []
    with zipfile.ZipFile(docx_path) as z:
        rels = etree.fromstring(z.read("word/_rels/document.xml.rels"))
        rmap = {r.get("Id"): r.get("Target") for r in rels}
        root = etree.fromstring(z.read("word/document.xml"))
        body = root.find(W + "body")
        first_p = True
        for p in body.findall(W + "p"):
            pstyle_el = p.find(f"{W}pPr/{W}pStyle")
            pstyle = pstyle_el.get(W + "val") if pstyle_el is not None else ""
            has_num = p.find(f"{W}pPr/{W}numPr") is not None
            txt = "".join(t.text or "" for t in p.findall(f".//{W}t")).strip()
            has_text = bool(txt)
            inline_parts: list[str] = []
            for r in p.findall(W + "r"):
                for child in r:
                    tag = etree.QName(child).localname
                    if tag == "t" and child.text:
                        inline_parts.append(html.escape(child.text))
                    elif tag == "drawing":
                        blip = child.find(f".//{A}blip")
                        if blip is not None:
                            tgt = rmap.get(blip.get(R + "embed"))
                            if tgt:
                                zpath = "word/" + tgt.lstrip("/")
                                if zpath in z.namelist():
                                    mime, _ = mimetypes.guess_type(zpath)
                                    b64 = base64.b64encode(z.read(zpath)).decode("ascii")
                                    extent = child.find(f".//{WP}extent")
                                    cy = int(extent.get("cy")) if extent is not None and extent.get("cy") else 0
                                    if has_text and 0 < cy < 500_000:
                                        inline_parts.append(f'<img class="inline" src="data:{mime or "image/png"};base64,{b64}"/>')
                                    else:
                                        inline_parts.append(f'<img src="data:{mime or "image/png"};base64,{b64}" style="max-height:220px;"/>')
            content = "".join(inline_parts).strip()
            if not content:
                continue
            if first_p and txt:
                parts.append(f"<h1>{content}</h1>")
                first_p = False
            elif "Heading" in pstyle or "Titre" in pstyle or txt.startswith("Vérification du fonctionnement"):
                parts.append(f"<h2>{content}</h2>")
            elif txt.startswith("$>"):
                parts.append(f"<pre><code>{html.escape(txt)}</code></pre>")
            elif has_num and txt:
                parts.append(f'<p style="margin-left:16px;">• {content}</p>')
            else:
                parts.append(f"<p>{content}</p>")
    doc = (
        f'<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8">'
        f"<title>{html.escape(title)}</title><style>{CSS}</style></head>"
        f'<body>{"".join(parts)}</body></html>'
    )
    html_to_pdf(doc, out_pdf, edge, tmp_dir)


def pptx_to_pdf(pptx_path: Path, out_pdf: Path) -> None:
    out_pdf.parent.mkdir(parents=True, exist_ok=True)
    ps = f"""
$ErrorActionPreference = 'Stop'
$ppt = $null; $pres = $null
try {{
    $ppt = New-Object -ComObject PowerPoint.Application
    $pres = $ppt.Presentations.Open('{pptx_path}', -1, 0, 0)
    $pres.SaveAs('{out_pdf}', 32)
}} finally {{
    if ($pres) {{ $pres.Close(); [void][System.Runtime.InteropServices.Marshal]::ReleaseComObject($pres) }}
    if ($ppt)  {{ $ppt.Quit();   [void][System.Runtime.InteropServices.Marshal]::ReleaseComObject($ppt) }}
}}
"""
    subprocess.run(["powershell", "-NoProfile", "-Command", ps], check=True, capture_output=True, text=True, timeout=120)
    print(f"  [PPTX] {out_pdf.relative_to(ROOT)} ({out_pdf.stat().st_size // 1024} Ko)")


# ---------------------------------------------------------------------------
# Conversion .py (# %%) -> .ipynb (exécuté optionnellement) -> .html
# ---------------------------------------------------------------------------
def parse_percent_py(py_path: Path) -> list[tuple[str, str]]:
    text = py_path.read_text(encoding="utf-8")
    cells: list[tuple[str, str]] = []
    cur_type: str | None = None
    cur_lines: list[str] = []
    for line in text.splitlines():
        if line.startswith("# %% [markdown]"):
            if cur_type is not None:
                cells.append((cur_type, "\n".join(cur_lines).strip("\n")))
            cur_type = "markdown"
            cur_lines = []
        elif line.startswith("# %%"):
            if cur_type is not None:
                cells.append((cur_type, "\n".join(cur_lines).strip("\n")))
            cur_type = "code"
            cur_lines = []
        else:
            if cur_type == "markdown":
                if line.startswith("# "):
                    cur_lines.append(line[2:])
                elif line == "#":
                    cur_lines.append("")
                else:
                    cur_lines.append(line)
            else:
                cur_lines.append(line)
    if cur_type is not None:
        cells.append((cur_type, "\n".join(cur_lines).strip("\n")))
    return cells


def build_from_py(
    py_path: Path,
    out_dir: Path,
    execute: bool = False,
    exec_cwd: Path | None = None,
) -> None:
    """Copie .py, génère .ipynb (exécuté si demandé) et .html dans out_dir."""
    out_dir.mkdir(parents=True, exist_ok=True)
    stem = py_path.stem

    shutil.copy2(py_path, out_dir / py_path.name)

    nb_cells = []
    for ctype, src in parse_percent_py(py_path):
        if ctype == "markdown":
            nb_cells.append(nbformat.v4.new_markdown_cell(src))
        else:
            nb_cells.append(nbformat.v4.new_code_cell(src))
    nb = nbformat.v4.new_notebook(
        cells=nb_cells,
        metadata={
            "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
            "language_info": {"name": "python", "version": f"{sys.version_info.major}.{sys.version_info.minor}"},
        },
    )
    dst_ipynb = out_dir / f"{stem}.ipynb"
    nbformat.write(nb, dst_ipynb)

    if execute:
        client = nbclient.NotebookClient(
            nb,
            timeout=120,
            kernel_name="python3",
            resources={"metadata": {"path": str(exec_cwd or out_dir)}},
        )
        client.execute()
        nbformat.write(nb, dst_ipynb)

    subprocess.run(
        [sys.executable, "-m", "nbconvert", "--to", "html", str(dst_ipynb), "--output-dir", str(out_dir)],
        check=True,
        capture_output=True,
        text=True,
        timeout=60,
    )
    tag = "PY+NB(exec)+HTML" if execute else "PY+NB+HTML"
    print(f"  [{tag}] {out_dir.relative_to(ROOT)}/{stem}.*")


# ---------------------------------------------------------------------------
# Création des archives .zip
# ---------------------------------------------------------------------------
def zip_directory(src_dir: Path, zip_path: Path, root_folder_name: str) -> None:
    if not src_dir.exists():
        print(f"  [SKIP] {src_dir.relative_to(ROOT)} absent, archive {zip_path.name} ignorée.")
        return
    if zip_path.exists():
        zip_path.unlink()
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for file in sorted(src_dir.rglob("*")):
            if file.is_file():
                zf.write(file, Path(root_folder_name) / file.relative_to(src_dir))
    print(f"  [ZIP]  {zip_path.relative_to(ROOT)} ({zip_path.stat().st_size // 1024} Ko)")


def zip_merged_complete(
    enonces_dir: Path,
    corrections_dir: Path,
    zip_path: Path,
    root_name: str = "VisionIndustrielle_Complet",
) -> None:
    """Crée une archive unique où énoncés et corrections sont réunis dans chaque dossier."""
    if not enonces_dir.exists() and not corrections_dir.exists():
        print(f"  [SKIP] Aucun contenu à archiver dans {zip_path.name}.")
        return
    if zip_path.exists():
        zip_path.unlink()
    written: set[str] = set()
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for base in (enonces_dir, corrections_dir):
            if not base.exists():
                continue
            for file in sorted(base.rglob("*")):
                if file.is_file():
                    arc = str(Path(root_name) / file.relative_to(base))
                    if arc not in written:
                        zf.write(file, arc)
                        written.add(arc)
    print(f"  [ZIP]  {zip_path.relative_to(ROOT)} ({zip_path.stat().st_size // 1024} Ko)")


# ---------------------------------------------------------------------------
# Tâches atomiques par cible
# ---------------------------------------------------------------------------
class BuildContext:
    def __init__(self, tmp_dir: Path, skip_pptx: bool) -> None:
        self.tmp_dir = tmp_dir
        self.skip_pptx = skip_pptx
        self._edge: Path | None = None

    @property
    def edge(self) -> Path:
        if self._edge is None:
            self._edge = find_edge()
        return self._edge


def reset_dir(path: Path) -> None:
    if path.exists():
        shutil.rmtree(path)
    path.mkdir(parents=True, exist_ok=True)


def build_cours(ctx: BuildContext) -> None:
    slides_pdf = DIR_ENONCES / "Cours" / "Vision industrielle.pdf"
    if ctx.skip_pptx and slides_pdf.exists():
        print(f"  [SKIP] {slides_pdf.relative_to(ROOT)} conservé (--skip-pptx)")
        return
    pptx_to_pdf(ROOT / "cours" / "Vision industrielle.pptx", slides_pdf)


def build_install(ctx: BuildContext) -> None:
    inst_dir = DIR_ENONCES / "Installation"
    reset_dir(inst_dir)
    inst_html = inst_dir / "installation_venv_opencv.html"
    inst_html.write_text(
        md_to_html_str(ROOT / "installation" / "installation_venv_opencv.md", "Installation Python & OpenCV", strip_associated=False),
        encoding="utf-8",
    )
    print(f"  [HTML] {inst_html.relative_to(ROOT)}")
    shutil.copy2(ROOT / "installation" / "install_venv_TD4.ps1", inst_dir / "install_venv_TD4.ps1")
    print(f"  [COPY] {(inst_dir / 'install_venv_TD4.ps1').relative_to(ROOT)}")


def build_td1(ctx: BuildContext) -> None:
    out = DIR_ENONCES / "TD1"
    reset_dir(out)
    md_to_pdf(
        ROOT / "TD/TD1_Boite_QRCode/enonce/TD1-Boite_QRCode.md",
        out / "TD1-Boite_QRCODE.pdf",
        "TD 1 : Caméra linéaire — Boîte & QR Code",
        ctx.edge,
        ctx.tmp_dir,
    )


def build_td1_c(ctx: BuildContext) -> None:
    out = DIR_CORRECTIONS / "TD1"
    reset_dir(out)
    build_from_py(ROOT / "TD/TD1_Boite_QRCode/correction/TD1-Boite_QRCode_correction.py", out, execute=True)


def build_td2(ctx: BuildContext) -> None:
    out = DIR_ENONCES / "TD2"
    reset_dir(out)
    md_to_pdf(
        ROOT / "TD/TD2_Objectifs/enonce/TD2-Objectifs.md",
        out / "TD2-Objectifs.pdf",
        "TD 2 : Les objectifs des caméras",
        ctx.edge,
        ctx.tmp_dir,
    )


def build_td2_c(ctx: BuildContext) -> None:
    out = DIR_CORRECTIONS / "TD2"
    reset_dir(out)
    build_from_py(ROOT / "TD/TD2_Objectifs/correction/TD2-Objectifs_correction.py", out, execute=True)


def build_td3(ctx: BuildContext) -> None:
    out = DIR_ENONCES / "TD3"
    reset_dir(out)
    md_to_pdf(
        ROOT / "TD/TD3_Gourde/enonce/TD3-JupyterNotebookBouteille.md",
        out / "TD3-JupyterNotebookBouteille.pdf",
        "TD 3 : Contrôle qualité d'une gourde décorée",
        ctx.edge,
        ctx.tmp_dir,
    )


def build_td3_c(ctx: BuildContext) -> None:
    out = DIR_CORRECTIONS / "TD3"
    reset_dir(out)
    build_from_py(ROOT / "TD/TD3_Gourde/correction/TD3-JupyterNotebookBouteille_correction.py", out, execute=True)


def build_td4(ctx: BuildContext) -> None:
    out = DIR_ENONCES / "TD4"
    reset_dir(out)
    md_to_pdf(
        ROOT / "TD/TD4_Traitement_Image/enonce/TD4-Traitement_image.md",
        out / "TD4-Traitement_image.pdf",
        "TD 4 : Traitement d'image avec OpenCV",
        ctx.edge,
        ctx.tmp_dir,
    )
    build_from_py(ROOT / "TD/TD4_Traitement_Image/enonce/TD4-Traitement_image.py", out, execute=False)
    shutil.copytree(ROOT / "TD/TD4_Traitement_Image/enonce/images", out / "images")
    print(f"  [COPY] {(out / 'images').relative_to(ROOT)}/ ({len(list((out / 'images').iterdir()))} images)")


def build_td4_c(ctx: BuildContext) -> None:
    out = DIR_CORRECTIONS / "TD4"
    reset_dir(out)
    build_from_py(
        ROOT / "TD/TD4_Traitement_Image/correction/TD4-Traitement_image_correction.py",
        out,
        execute=True,
        exec_cwd=ROOT / "TD/TD4_Traitement_Image/enonce",
    )


def build_td5(ctx: BuildContext) -> None:
    out = DIR_ENONCES / "TD5"
    reset_dir(out)
    md_to_pdf(
        ROOT / "TD/TD5_Analyse_Video/enonce/TD5-AnalyseVideo.md",
        out / "TD5-AnalyseVideo.pdf",
        "TD 5 : Analyse vidéo",
        ctx.edge,
        ctx.tmp_dir,
    )
    build_from_py(ROOT / "TD/TD5_Analyse_Video/enonce/TD5-AnalyseVideo.py", out, execute=False)


def build_td5_c(ctx: BuildContext) -> None:
    out = DIR_CORRECTIONS / "TD5"
    reset_dir(out)
    td5_video_present = (ROOT / "TD/TD5_Analyse_Video/enonce/video/veh2.mp4").exists()
    build_from_py(
        ROOT / "TD/TD5_Analyse_Video/correction/TD5-AnalyseVideo_correction.py",
        out,
        execute=td5_video_present,
        exec_cwd=ROOT / "TD/TD5_Analyse_Video/enonce",
    )


def build_tp(ctx: BuildContext) -> None:
    out = DIR_ENONCES / "TP_Asyril_EYE+"
    reset_dir(out)
    docx_to_pdf(
        ROOT / "TD/TP_Asyril_EYE+/enonce/Asyril_eye+.docx",
        out / "Asyril_eye+.pdf",
        "TP Asyril EYE+",
        ctx.edge,
        ctx.tmp_dir,
    )


def build_eval1(ctx: BuildContext) -> None:
    out = DIR_EVAL_ENONCES / "Eval_01"
    reset_dir(out)
    md_to_pdf(
        ROOT / "evaluations/Eval_01/enonce/Eval_01.md",
        out / "Eval_01.pdf",
        "Évaluation Vision industrielle — Sujet 1",
        ctx.edge,
        ctx.tmp_dir,
    )


def build_eval1_c(ctx: BuildContext) -> None:
    out = DIR_EVAL_CORRECTIONS / "Eval_01"
    reset_dir(out)
    build_from_py(ROOT / "evaluations/Eval_01/correction/Eval_01_correction.py", out, execute=True)


def build_eval2(ctx: BuildContext) -> None:
    out = DIR_EVAL_ENONCES / "Eval_02"
    reset_dir(out)
    md_to_pdf(
        ROOT / "evaluations/Eval_02/enonce/Eval_02.md",
        out / "Eval_02.pdf",
        "Évaluation Vision industrielle — Sujet 2",
        ctx.edge,
        ctx.tmp_dir,
    )


def build_eval2_c(ctx: BuildContext) -> None:
    out = DIR_EVAL_CORRECTIONS / "Eval_02"
    reset_dir(out)
    build_from_py(ROOT / "evaluations/Eval_02/correction/Eval_02_correction.py", out, execute=True)


# Registre ordonné des cibles atomiques
ATOMIC_TARGETS: dict[str, tuple[str, str, Callable[[BuildContext], None]]] = {
    # clé: (catégorie, description, fonction)
    "COURS":   ("enonce",          "Support de cours (Vision industrielle.pptx -> PDF)", build_cours),
    "INSTALL": ("enonce",          "Guide d'installation HTML + script PowerShell",      build_install),
    "TD1":     ("enonce",          "Énoncé TD1 (PDF)",                                   build_td1),
    "TD1-C":   ("correction",      "Correction TD1 (.py, .ipynb exécuté, .html)",        build_td1_c),
    "TD2":     ("enonce",          "Énoncé TD2 (PDF)",                                   build_td2),
    "TD2-C":   ("correction",      "Correction TD2 (.py, .ipynb exécuté, .html)",        build_td2_c),
    "TD3":     ("enonce",          "Énoncé TD3 (PDF)",                                   build_td3),
    "TD3-C":   ("correction",      "Correction TD3 (.py, .ipynb exécuté, .html)",        build_td3_c),
    "TD4":     ("enonce",          "Énoncé TD4 (PDF, squelette .py/.ipynb/.html, images)", build_td4),
    "TD4-C":   ("correction",      "Correction TD4 (.py, .ipynb exécuté, .html)",        build_td4_c),
    "TD5":     ("enonce",          "Énoncé TD5 (PDF, squelette .py/.ipynb/.html)",       build_td5),
    "TD5-C":   ("correction",      "Correction TD5 (.py, .ipynb, .html)",                build_td5_c),
    "TP":      ("enonce",          "Énoncé TP Asyril EYE+ (PDF)",                        build_tp),
    "EVAL1":   ("eval_enonce",     "Énoncé Évaluation 1 (PDF, isolé dans release/Evaluations/)", build_eval1),
    "EVAL1-C": ("eval_correction", "Correction Évaluation 1 (.py, .ipynb exécuté, .html)",       build_eval1_c),
    "EVAL2":   ("eval_enonce",     "Énoncé Évaluation 2 (PDF, isolé dans release/Evaluations/)", build_eval2),
    "EVAL2-C": ("eval_correction", "Correction Évaluation 2 (.py, .ipynb exécuté, .html)",       build_eval2_c),
}

ENONCE_KEYS = [k for k, (cat, _, _) in ATOMIC_TARGETS.items() if cat == "enonce"]
CORRECTION_KEYS = [k for k, (cat, _, _) in ATOMIC_TARGETS.items() if cat == "correction"]
EVAL_ENONCE_KEYS = [k for k, (cat, _, _) in ATOMIC_TARGETS.items() if cat == "eval_enonce"]
EVAL_CORRECTION_KEYS = [k for k, (cat, _, _) in ATOMIC_TARGETS.items() if cat == "eval_correction"]

GROUP_ALIASES: dict[str, tuple[str, list[str]]] = {
    "ALL":         ("Tout le cours et les TD (hors évaluations)",                 ENONCE_KEYS + CORRECTION_KEYS),
    "ALL-E":       ("Tous les énoncés uniquement (COURS, INSTALL, TD1..TD5, TP)", ENONCE_KEYS),
    "ENONCES":     ("Alias de ALL-E",                                             ENONCE_KEYS),
    "ALL-C":       ("Toutes les corrections TD uniquement (TD1-C..TD5-C)",        CORRECTION_KEYS),
    "CORRECTIONS": ("Alias de ALL-C",                                             CORRECTION_KEYS),
    "ASYRIL":      ("Alias de TP",                                                ["TP"]),
    "EVAL":        ("Énoncés d'évaluations uniquement (EVAL1, EVAL2)",            EVAL_ENONCE_KEYS),
    "EVAL-C":      ("Corrections d'évaluations uniquement (EVAL1-C, EVAL2-C)",    EVAL_CORRECTION_KEYS),
    "EVAL-ALL":    ("Énoncés + corrections des évaluations (isolés dans release/Evaluations/)", EVAL_ENONCE_KEYS + EVAL_CORRECTION_KEYS),
    "ZIP":         ("Recréer uniquement les archives .zip depuis release/",       []),
}


def print_targets() -> None:
    print("Cibles individuelles :")
    for k, (_, desc, _) in ATOMIC_TARGETS.items():
        print(f"  {k:<12} {desc}")
    print("\nGroupes et alias :")
    for k, (desc, _) in GROUP_ALIASES.items():
        print(f"  {k:<12} {desc}")
    print("\nCommande spéciale :")
    print(f"  {'HELP':<12} Afficher l'aide complète et les exemples d'utilisation")


def print_full_help(parser: argparse.ArgumentParser) -> None:
    parser.print_help()
    print()
    print_targets()


def resolve_targets(raw_targets: list[str]) -> tuple[list[str], bool]:
    """Résout la liste d'arguments en cibles atomiques dédupliquées + drapeau force_zip."""
    if not raw_targets:
        raw_targets = ["ALL"]
    ordered: list[str] = []
    seen: set[str] = set()
    force_zip = False
    valid_names = set(ATOMIC_TARGETS) | set(GROUP_ALIASES)

    for tok in raw_targets:
        key = tok.strip().upper()
        if key not in valid_names:
            raise SystemExit(
                f"Erreur : cible inconnue '{tok}'.\n"
                f"Utilisez --list pour voir les cibles disponibles "
                f"({', '.join(sorted(valid_names))})."
            )
        if key == "ZIP":
            force_zip = True
            continue
        expanded = [key] if key in ATOMIC_TARGETS else GROUP_ALIASES[key][1]
        for item in expanded:
            if item not in seen:
                ordered.append(item)
                seen.add(item)
    return ordered, force_zip


# ---------------------------------------------------------------------------
# Point d'entrée CLI
# ---------------------------------------------------------------------------
def main() -> None:
    parser = argparse.ArgumentParser(
        description="Construit sélectivement ou totalement release/ (Énoncés, Corrections et archives .zip).",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Exemples :\n"
            "  python build_release.py                  # Tout régénérer (ALL)\n"
            "  python build_release.py ALL-E            # Tous les énoncés\n"
            "  python build_release.py ALL-C            # Toutes les corrections\n"
            "  python build_release.py TD1 TD1-C        # Énoncé + correction TD1\n"
            "  python build_release.py TD4-C --no-zip   # Correction TD4 sans recréer les .zip\n"
            "  python build_release.py ALL --clean --skip-pptx"
        ),
    )
    parser.add_argument(
        "targets",
        nargs="*",
        help="Cibles à générer (ex: help, TD1, TD1-C, TD2, TD2-C, COURS, INSTALL, TP, ALL, ALL-E, ALL-C, ZIP). Défaut : ALL.",
    )
    parser.add_argument("--list", action="store_true", help="Afficher la liste des cibles disponibles et quitter.")
    parser.add_argument("--clean", action="store_true", help="Supprimer intégralement release/ avant de générer.")
    parser.add_argument("--skip-pptx", action="store_true", help="Ne pas réexporter PowerPoint si le PDF du cours existe déjà.")
    parser.add_argument("--no-zip", action="store_true", help="Ne pas (re)générer les archives .zip.")
    args = parser.parse_args()

    if any(t.strip().upper() == "HELP" for t in args.targets):
        print_full_help(parser)
        return

    if args.list:
        print_targets()
        return

    tasks, force_zip = resolve_targets(args.targets)

    # Sauvegarde du PDF du cours si --clean + --skip-pptx
    cached_slides: bytes | None = None
    slides_pdf = DIR_ENONCES / "Cours" / "Vision industrielle.pdf"
    if args.clean and args.skip_pptx and slides_pdf.exists():
        cached_slides = slides_pdf.read_bytes()

    if args.clean and REL.exists():
        shutil.rmtree(REL)
        print("[CLEAN] Dossier release/ supprimé.")

    REL.mkdir(parents=True, exist_ok=True)
    if cached_slides is not None:
        slides_pdf.parent.mkdir(parents=True, exist_ok=True)
        slides_pdf.write_bytes(cached_slides)

    has_enonce = any(ATOMIC_TARGETS[t][0] == "enonce" for t in tasks)
    has_correction = any(ATOMIC_TARGETS[t][0] == "correction" for t in tasks)
    has_eval_enonce = any(ATOMIC_TARGETS[t][0] == "eval_enonce" for t in tasks)
    has_eval_correction = any(ATOMIC_TARGETS[t][0] == "eval_correction" for t in tasks)

    with tempfile.TemporaryDirectory() as td:
        ctx = BuildContext(tmp_dir=Path(td), skip_pptx=args.skip_pptx)
        for key in tasks:
            _, desc, fn = ATOMIC_TARGETS[key]
            print(f"[{key}] {desc}...")
            fn(ctx)

        if not args.no_zip:
            if force_zip or has_enonce:
                print("[ZIP] Mise à jour de VisionIndustrielle_Enonces.zip...")
                zip_directory(DIR_ENONCES, ZIP_ENONCES, "VisionIndustrielle_Enonces")
            if force_zip or has_enonce or has_correction:
                print("[ZIP] Mise à jour de VisionIndustrielle_Enonces_et_Corrections.zip...")
                zip_merged_complete(DIR_ENONCES, DIR_CORRECTIONS, ZIP_COMPLET, "VisionIndustrielle_Complet")
            if (force_zip and DIR_EVAL_ENONCES.exists()) or has_eval_enonce:
                print("[ZIP] Mise à jour de Evaluations_Enonces.zip...")
                zip_directory(DIR_EVAL_ENONCES, ZIP_EVAL_ENONCES, "Evaluations_Enonces")
            if (force_zip and (DIR_EVAL_ENONCES.exists() or DIR_EVAL_CORRECTIONS.exists())) or has_eval_enonce or has_eval_correction:
                print("[ZIP] Mise à jour de Evaluations_Enonces_et_Corrections.zip...")
                zip_merged_complete(DIR_EVAL_ENONCES, DIR_EVAL_CORRECTIONS, ZIP_EVAL_COMPLET, "Evaluations_Complet")

    print("\nBuild release/ terminé avec succès !")


if __name__ == "__main__":
    main()
