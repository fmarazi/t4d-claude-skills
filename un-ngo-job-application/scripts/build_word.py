"""Build a CV and a cover letter in Word from one JSON file.

    python build_word.py application.json output_folder

Needs python-docx. Uses real Word styles, one column, no tables, no images,
so people can edit the files and applicant tracking systems can read them.
It works offline and only writes the two .docx files.
"""
import json
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

from docx import Document
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.text import WD_COLOR_INDEX, WD_TAB_ALIGNMENT
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Mm, Pt, RGBColor

FONT = "Calibri"
ACCENT = RGBColor(0x1F, 0x3A, 0x5F)
GREY = RGBColor(0x50, 0x50, 0x50)
PAPER = {"A4": (Mm(210), Mm(297)), "Letter": (Mm(215.9), Mm(279.4))}
MARGIN = Mm(20)
NBSP = "\u00a0"
PLACEHOLDER = re.compile(r"(\[[^\]]+\])")

LABELS = {
    "en": dict(lang="en-GB", summary="Professional Summary", skills="Core Competencies",
               achievements="Selected Achievements", experience="Professional Experience",
               earlier="Earlier Experience", education="Education",
               certifications="Certifications", languages="Languages", colon=": ",
               page="Page", cv="CV", letter="Cover Letter"),
    "fr": dict(lang="fr-FR", summary="Profil professionnel", skills="Compétences clés",
               achievements="Réalisations clés", experience="Expérience professionnelle",
               earlier="Expérience antérieure", education="Formation",
               certifications="Certifications", languages="Langues", colon=NBSP + ": ",
               page="Page", cv="CV", letter="Lettre de motivation"),
}


# ---------- text ----------

def clean(text, lang):
    """Straighten spaces and quotes; add French non-breaking spaces."""
    text = re.sub(r"[ \t\r\n]+", " ", str(text)).strip()
    text = re.sub(r"(?<=\w)'(?=\w)", "\u2019", text)
    if lang == "fr":
        text = re.sub(r" ([:;?!»%€])", NBSP + r"\1", text)
        text = text.replace("« ", "«" + NBSP)
        text = re.sub(r"(?<=\d) (?=\d{3}(?!\d))", NBSP, text)
    return text


def period(item):
    return " \u2013 ".join(str(item[k]) for k in ("start", "end") if item.get(k))


# ---------- low-level Word helpers ----------

def set_font(style, size, bold=False, italic=False, color=None):
    font = style.font
    font.name, font.size, font.bold, font.italic = FONT, Pt(size), bold, italic
    if color is not None:
        font.color.rgb = color
    fonts = style.element.get_or_add_rPr().get_or_add_rFonts()
    for name in list(fonts.attrib):
        if "Theme" in name or "theme" in name:
            del fonts.attrib[name]
    for name in ("ascii", "hAnsi", "cs", "eastAsia"):
        fonts.set(qn(f"w:{name}"), FONT)


def set_spacing(style, before=0, after=0, line=1.0, keep_next=False, keep_lines=True):
    p = style.paragraph_format
    p.space_before, p.space_after, p.line_spacing = Pt(before), Pt(after), line
    p.keep_with_next, p.keep_together, p.widow_control = keep_next, keep_lines, True


def element(tag, **attrs):
    el = OxmlElement(tag)
    for k, v in attrs.items():
        el.set(qn(f"w:{k}"), str(v))
    return el


def bottom_line(style):
    border = element("w:pBdr")
    border.append(element("w:bottom", val="single", sz=6, space=2, color=str(ACCENT)))
    ppr = style.element.get_or_add_pPr()
    # pBdr has a fixed place in the schema: before spacing
    ppr.insert_element_before(border, "w:shd", "w:tabs", "w:suppressAutoHyphens",
                              "w:spacing", "w:ind", "w:jc", "w:outlineLvl")


def bullet_list(doc, style):
    """Attach a real Word bullet list to the style, with a hanging indent."""
    numbering = doc.part.numbering_part.element
    abs_id = 1 + max([int(a.get(qn("w:abstractNumId")))
                      for a in numbering.findall(qn("w:abstractNum"))] or [0])
    abstract = element("w:abstractNum", abstractNumId=abs_id)
    abstract.append(element("w:multiLevelType", val="hybridMultilevel"))
    level = element("w:lvl", ilvl=0)
    for tag, val in (("start", 1), ("numFmt", "bullet"), ("lvlText", "\u2022"), ("lvlJc", "left")):
        level.append(element(f"w:{tag}", val=val))
    ppr = element("w:pPr")
    ppr.append(element("w:ind", left=340, hanging=227))
    level.append(ppr)
    rpr = element("w:rPr")
    rpr.append(element("w:rFonts", ascii=FONT, hAnsi=FONT, cs=FONT, hint="default"))
    level.append(rpr)
    abstract.append(level)
    first_num = numbering.find(qn("w:num"))
    if first_num is not None:
        first_num.addprevious(abstract)
    else:
        numbering.append(abstract)
    num_id = numbering.add_num(abs_id).numId
    ppr = style.element.get_or_add_pPr()
    num_pr = ppr.get_or_add_numPr()
    num_pr.get_or_add_numId().val = num_id
    for ind in ppr.findall(qn("w:ind")):
        ppr.remove(ind)
    for ctx in ppr.findall(qn("w:contextualSpacing")):
        ppr.remove(ctx)


def add_field(paragraph, code):
    for kind, text in (("begin", None), (None, code), ("separate", None), ("text", "1"), ("end", None)):
        run = paragraph.add_run()
        if kind == "text":
            run.text = text
        elif kind:
            run._r.append(element("w:fldChar", fldCharType=kind))
        else:
            instr = element("w:instrText")
            instr.set(qn("xml:space"), "preserve")
            instr.text = f" {text} "
            run._r.append(instr)


def add_link(paragraph, text, url):
    rel = paragraph.part.relate_to(url, RT.HYPERLINK, is_external=True)
    link = OxmlElement("w:hyperlink")
    link.set(qn("r:id"), rel)
    run = paragraph.add_run(text)
    link.append(run._r)
    paragraph._p.append(link)


# ---------- document ----------

class Doc:
    def __init__(self, data, kind):
        self.data, self.lang = data, data.get("lang", "en")
        if self.lang not in LABELS:
            raise SystemExit('"lang" must be "en" or "fr".')
        self.t = LABELS[self.lang]
        self.doc = Document()
        self._page_and_settings()
        self._styles()
        self._properties(kind)

    def _page_and_settings(self):
        section = self.doc.sections[0]
        paper = self.data.get("paper", "A4")
        if paper not in PAPER:
            raise SystemExit('"paper" must be "A4" or "Letter".')
        section.page_width, section.page_height = PAPER[paper]
        section.left_margin = section.right_margin = MARGIN
        section.top_margin = section.bottom_margin = Mm(18)
        section.header_distance = section.footer_distance = Mm(9)
        self.text_width = section.page_width - 2 * MARGIN
        settings = self.doc.settings.element
        zoom = settings.find(qn("w:zoom"))
        if zoom is not None:
            zoom.set(qn("w:percent"), "100")
        # Without this, Word opens the file in Compatibility Mode.
        compat = settings.find(qn("w:compat"))
        if compat is None:
            compat = element("w:compat")
            anchor = next((settings.find(qn(f"w:{t}")) for t in
                           ("docVars", "rsids", "themeFontLang", "clrSchemeMapping", "shapeDefaults",
                            "decimalSymbol", "listSeparator")
                           if settings.find(qn(f"w:{t}")) is not None), None)
            anchor.addprevious(compat) if anchor is not None else settings.append(compat)
        for old in compat.findall(qn("w:compatSetting")):
            compat.remove(old)
        compat.append(element("w:compatSetting", name="compatibilityMode",
                              uri="http://schemas.microsoft.com/office/word", val=15))

    def _styles(self):
        styles = self.doc.styles
        for lang in styles.element.iter(qn("w:lang")):
            lang.set(qn("w:val"), self.t["lang"])

        def style(name, base="Normal"):
            try:
                return styles[name]
            except KeyError:
                s = styles.add_style(name, WD_STYLE_TYPE.PARAGRAPH)
                s.base_style, s.quick_style = styles[base], True
                return s

        s = styles["Normal"]
        set_font(s, 11)
        set_spacing(s, after=4, line=1.08, keep_lines=False)

        # Not Word's own Title style: some CV readers treat it as metadata and lose the name.
        s = style("Applicant Name")
        set_font(s, 22, bold=True, color=ACCENT)
        set_spacing(s, keep_next=True)

        s = style("Applicant Headline")
        set_font(s, 13, color=GREY)
        set_spacing(s, after=3, keep_next=True)

        s = style("Contact")
        set_font(s, 10.5)
        set_spacing(s, after=0)

        s = styles["Heading 1"]
        set_font(s, 13, bold=True, color=ACCENT)
        set_spacing(s, before=13, after=5, keep_next=True)
        bottom_line(s)

        s = styles["Heading 2"]
        set_font(s, 11, bold=True, color=RGBColor(0, 0, 0))
        set_spacing(s, before=8, after=0, keep_next=True)

        s = style("Job Details")
        set_font(s, 10.5, italic=True, color=GREY)
        set_spacing(s, after=2, keep_next=True)
        s.paragraph_format.tab_stops.add_tab_stop(self.text_width, WD_TAB_ALIGNMENT.RIGHT)

        s = styles["List Bullet"]
        set_font(s, 11)
        set_spacing(s, after=2, line=1.05)
        bullet_list(self.doc, s)

        s = style("Letter Text")
        set_font(s, 11)
        set_spacing(s, after=8, line=1.1, keep_lines=False)

        s = style("Letter Block")
        set_font(s, 11)
        set_spacing(s, after=0)

        s = style("Letter Subject")
        set_font(s, 11, bold=True)
        set_spacing(s, before=12, after=12, keep_next=True)

        s = styles["Footer"]
        set_font(s, 9, color=GREY)

    def _properties(self, kind):
        p, core = self.data["person"], self.doc.core_properties
        core.author = core.last_modified_by = p["name"]
        core.title = f'{self.t[kind]} - {p["name"]} - {self.data["job"]["title"]}'
        core.language, core.comments, core.keywords, core.subject = self.t["lang"], "", "", ""
        core.created = core.modified = datetime.now(timezone.utc).replace(tzinfo=None, microsecond=0)

    # -- writing --

    def write(self, paragraph, text, bold=None):
        """Add text and highlight every [placeholder] in yellow."""
        for part in PLACEHOLDER.split(text):
            if part:
                run = paragraph.add_run(part)
                run.bold = bold
                if PLACEHOLDER.fullmatch(part):
                    run.font.highlight_color = WD_COLOR_INDEX.YELLOW

    def add(self, text, style, label=None):
        p = self.doc.add_paragraph(style=style)
        if label:
            self.write(p, clean(label, self.lang) + self.t["colon"], bold=True)
        self.write(p, clean(text, self.lang))
        return p

    def bullets(self, items):
        # Keep at least two bullets on each side of a page break; never split a short list.
        for i, item in enumerate(items):
            p = self.add(item, "List Bullet")
            if i < len(items) - 1 and (len(items) <= 3 or i in (0, len(items) - 2)):
                p.paragraph_format.keep_with_next = True

    def header_block(self, subtitle):
        p = self.data["person"]
        self.add(p["name"], "Applicant Name")
        if subtitle:
            self.add(subtitle, "Applicant Headline")
        line = self.doc.add_paragraph(style="Contact")
        parts = [(p.get("location"), None), (p.get("phone"), None),
                 (p.get("email"), "mailto:"), (p.get("linkedin"), "https://")]
        first = True
        for text, scheme in parts:
            if not text:
                continue
            if not first:
                line.add_run("  |  ")
            first = False
            if scheme and not PLACEHOLDER.search(text):
                shown = re.sub(r"^https?://(www\.)?", "", text).rstrip("/")
                add_link(line, shown, text if text.startswith("http") else scheme + text)
            else:
                self.write(line, text.replace(" ", NBSP))

    def footer(self):
        p = self.doc.sections[0].footer.paragraphs[0]
        # Replace the default centre and right tab stops with one at the margin.
        tabs = p.style.element.pPr.find(qn("w:tabs"))
        if tabs is not None:
            p.style.element.pPr.remove(tabs)
        p.style.paragraph_format.tab_stops.add_tab_stop(self.text_width, WD_TAB_ALIGNMENT.RIGHT)
        p.add_run(f'{self.data["person"]["name"]}\t{self.t["page"]} ')
        add_field(p, "PAGE")
        p.add_run(" / ")
        add_field(p, "NUMPAGES")

    def job(self, item):
        self.add(item["title"], "Heading 2")
        place = clean(", ".join(x for x in (item.get("organisation"), item.get("location")) if x), self.lang)
        dates = clean(period(item), self.lang)
        # Dates sit at the right margin. After a long line they get their own line instead.
        lines = [place, dates] if len(place) > 72 and dates else [f"{place}\t{dates}" if dates else place]
        for text in lines:
            p = self.doc.add_paragraph(style="Job Details")
            self.write(p, text)
            p.paragraph_format.space_after = None if text == lines[-1] else Pt(0)
        self.bullets(item.get("bullets", []))
        if not item.get("bullets"):
            p.paragraph_format.keep_with_next = False


def build_cv(data):
    d, cv = Doc(data, "cv"), data["cv"]
    t = d.t

    def section(key, write):
        if cv.get(key):
            d.doc.add_paragraph(t[{"competencies": "skills"}.get(key, key)], style="Heading 1")
            write(cv[key])

    d.header_block(cv.get("headline") or data["job"]["title"])
    section("summary", lambda x: d.add(x, "Normal"))
    section("competencies", lambda x: [d.add(", ".join(g["items"]), "Normal", g["group"]) for g in x])
    section("achievements", d.bullets)
    section("experience", lambda x: [d.job(j) for j in x])
    section("earlier", d.bullets)
    section("education", d.bullets)
    section("certifications", d.bullets)
    section("languages", lambda x: d.add(" | ".join(
        f'{l["language"]}{t["colon"]}{l["level"]}' for l in x), "Normal"))
    d.footer()
    return d.doc


def build_letter(data):
    d, letter = Doc(data, "letter"), data["letter"]
    d.header_block(None)
    date = d.add(letter["date"], "Letter Block")
    date.paragraph_format.space_before, date.paragraph_format.space_after = Pt(20), Pt(12)
    for line in letter.get("recipient", []):
        d.add(line, "Letter Block")
    d.add(letter["subject"], "Letter Subject")
    d.add(letter["greeting"], "Letter Text")
    for text in letter["paragraphs"]:
        d.add(text, "Letter Text")
    closing = d.add(letter["closing"], "Letter Text")
    closing.paragraph_format.keep_with_next = True
    closing.paragraph_format.space_after = Pt(22)
    d.add(data["person"]["name"], "Letter Block")
    return d.doc


# ---------- checks ----------

def page_count(path):
    office = shutil.which("soffice") or shutil.which("libreoffice")
    if not office:
        return None
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run([office, "--headless", "--convert-to", "pdf", "--outdir", tmp, str(path)],
                       capture_output=True, timeout=180)
        pdf = Path(tmp) / (path.stem + ".pdf")
        if not pdf.exists():
            return None
        return len(re.findall(rb"/Type\s*/Page(?!s)", pdf.read_bytes()))


def check(path, limit):
    doc = Document(path)
    problems = []
    texts = [p.text for p in doc.paragraphs]
    todo = sorted({m for t in texts for m in PLACEHOLDER.findall(t)})
    if todo:
        problems.append("to complete: " + ", ".join(todo))
    if any(not t.strip() for t in texts):
        problems.append("empty paragraph found")
    pages = page_count(path)
    if pages and pages > limit:
        problems.append(f"{pages} pages, limit is {limit}: cut words, do not shrink the text")
    shown = f"{pages} page(s)" if pages else "page count not checked (LibreOffice not found)"
    print(f"{path.name}: {shown}; " + ("; ".join(problems) if problems else "no problem found"))


def safe(name):
    name = re.sub(r"\(\w{1,4}\)", "", name)  # "Chargé(e)" -> "Chargé"
    return re.sub(r"\s+", " ", re.sub(r"[^\w .-]", " ", name)).strip()


def main():
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    data = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    out = Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    t = LABELS.get(data.get("lang", "en"), LABELS["en"])
    ending = safe(f'{data["person"]["name"]} - {data["job"]["title"]}') + ".docx"
    for key, build, label, limit in (("cv", build_cv, t["cv"], data.get("cv_pages", 3)),
                                     ("letter", build_letter, t["letter"], 1)):
        if data.get(key):
            path = out / f"{label} {ending}"
            build(data).save(path)
            check(path, limit)


if __name__ == "__main__":
    main()
