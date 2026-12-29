"""Style et helpers communs aux documents Word du cabinet Elyon Audit & Advisory.

Palette et typographie alignées sur le site (navy #0f2a43, or #c9a24b, Arial).
"""
from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

NAVY = "0F2A43"
GOLD = "C9A24B"
GOLD2 = "9A7B2E"
INK = "15242F"
MUT = "5B6B7A"
LINE = "D5DCE3"
SOFT = "F2F5F8"


def _rgb(h):
    return RGBColor.from_string(h)


def _shade(cell, fill):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    tcPr.append(shd)


def _borders(table, color=LINE, sz=4):
    tbl = table._tbl
    tblPr = tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        el = OxmlElement("w:" + edge)
        el.set(qn("w:val"), "single")
        el.set(qn("w:sz"), str(sz))
        el.set(qn("w:space"), "0")
        el.set(qn("w:color"), color)
        borders.append(el)
    tblPr.append(borders)


def _cell_margins(table, top=60, bottom=60, left=110, right=110):
    tblPr = table._tbl.tblPr
    mar = OxmlElement("w:tblCellMar")
    for name, val in (("top", top), ("left", left), ("bottom", bottom), ("right", right)):
        el = OxmlElement("w:" + name)
        el.set(qn("w:w"), str(val))
        el.set(qn("w:type"), "dxa")
        mar.append(el)
    tblPr.append(mar)


def _field(paragraph, instr):
    r = paragraph.add_run()
    a = OxmlElement("w:fldChar"); a.set(qn("w:fldCharType"), "begin")
    b = OxmlElement("w:instrText"); b.set(qn("xml:space"), "preserve"); b.text = instr
    c = OxmlElement("w:fldChar"); c.set(qn("w:fldCharType"), "separate")
    d = OxmlElement("w:t"); d.text = "1"
    e = OxmlElement("w:fldChar"); e.set(qn("w:fldCharType"), "end")
    for x in (a, b, c, d, e):
        r._r.append(x)
    return r


class Doc:
    """Constructeur de document : page de garde, sections, tableaux, pied de page."""

    def __init__(self, titre, sous_titre="", bandeau="", ref="", meta=None,
                 dest="Cabinet — dossier de mission", date="18 décembre 2026",
                 statut="Planification — aucune opinion émise"):
        self.d = Document()
        self._setup_styles()
        self._setup_page()
        self._header_footer(f"{bandeau}  ·  {ref}".strip(" ·"), dest)
        if bandeau:
            self._kicker(bandeau)
        self._title(titre)
        if sous_titre:
            p = self.d.add_paragraph()
            r = p.add_run(sous_titre)
            r.font.size = Pt(11)
            r.font.color.rgb = _rgb(MUT)
            r.italic = True
            p.paragraph_format.space_after = Pt(10)
        if meta:
            rows = [["Rubrique", "Contenu"]] + [list(m) for m in meta]
            self.table(rows, largeurs=(4.6, 12.4))
            self.space(6)

    # ---------------------------------------------------------------- mise en forme
    def _setup_styles(self):
        st = self.d.styles
        n = st["Normal"]
        n.font.name = "Arial"
        n.font.size = Pt(10.5)
        n.font.color.rgb = _rgb(INK)
        n._element.rPr.rFonts.set(qn("w:eastAsia"), "Arial")
        n.paragraph_format.space_after = Pt(6)
        n.paragraph_format.line_spacing = 1.16
        for name, size, color, bold, before in (
                ("Heading 1", 14, NAVY, True, 16),
                ("Heading 2", 11.5, GOLD2, True, 12),
                ("Heading 3", 10.5, INK, True, 10)):
            s = st[name]
            s.font.name = "Arial"
            s.font.size = Pt(size)
            s.font.bold = bold
            s.font.color.rgb = _rgb(color)
            s.paragraph_format.space_before = Pt(before)
            s.paragraph_format.space_after = Pt(4)
            s.paragraph_format.keep_with_next = True

    def _setup_page(self):
        for s in self.d.sections:
            s.top_margin = Cm(1.9)
            s.bottom_margin = Cm(1.9)
            s.left_margin = Cm(2.2)
            s.right_margin = Cm(2.2)
            s.header_distance = Cm(1.0)
            s.footer_distance = Cm(1.0)

    def _kicker(self, text):
        p = self.d.add_paragraph()
        r = p.add_run(text.upper())
        r.font.size = Pt(8.5)
        r.font.bold = True
        r.font.color.rgb = _rgb(GOLD2)
        p.paragraph_format.space_after = Pt(2)

    def _title(self, text):
        p = self.d.add_paragraph()
        r = p.add_run(text)
        r.font.name = "Arial"
        r.font.size = Pt(20)
        r.font.bold = True
        r.font.color.rgb = _rgb(NAVY)
        p.paragraph_format.space_after = Pt(3)
        bar = self.d.add_paragraph()
        bar.paragraph_format.space_before = Pt(0)
        bar.paragraph_format.space_after = Pt(12)
        pPr = bar._p.get_or_add_pPr()
        pbdr = OxmlElement("w:pBdr")
        bt = OxmlElement("w:bottom")
        bt.set(qn("w:val"), "single"); bt.set(qn("w:sz"), "18")
        bt.set(qn("w:space"), "1"); bt.set(qn("w:color"), GOLD)
        pbdr.append(bt)
        pPr.append(pbdr)

    def _header_footer(self, left_text, dest):
        s = self.d.sections[0]
        h = s.header.paragraphs[0]
        h.text = ""
        r = h.add_run(left_text)
        r.font.size = Pt(8)
        r.font.color.rgb = _rgb(MUT)
        r.font.name = "Arial"
        h.alignment = WD_ALIGN_PARAGRAPH.LEFT
        f = s.footer.paragraphs[0]
        f.text = ""
        f.alignment = WD_ALIGN_PARAGRAPH.LEFT
        r1 = f.add_run(("Diffusion : %s  ·  " % dest) if dest else "")
        r1.font.size = Pt(8)
        r1.font.color.rgb = _rgb(MUT)
        r2 = f.add_run("Page ")
        r2.font.size = Pt(8)
        r2.font.color.rgb = _rgb(MUT)
        _field(f, "PAGE").font.size = Pt(8)
        r3 = f.add_run(" / ")
        r3.font.size = Pt(8)
        r3.font.color.rgb = _rgb(MUT)
        _field(f, "NUMPAGES").font.size = Pt(8)
        for x in f.runs:
            x.font.name = "Arial"
            x.font.color.rgb = _rgb(MUT)

    # ---------------------------------------------------------------- blocs
    def h(self, text, level=1):
        p = self.d.add_heading(text, level=level)
        if level == 1:
            pPr = p._p.get_or_add_pPr()
            pbdr = OxmlElement("w:pBdr")
            bt = OxmlElement("w:bottom")
            bt.set(qn("w:val"), "single"); bt.set(qn("w:sz"), "6")
            bt.set(qn("w:space"), "4"); bt.set(qn("w:color"), LINE)
            pbdr.append(bt)
            pPr.append(pbdr)
        return p

    def p(self, text, taille=10.5, gras=False, couleur=None, avant=0, apres=6, align=None):
        par = self.d.add_paragraph()
        r = par.add_run(text)
        r.font.size = Pt(taille)
        r.font.bold = gras
        if couleur:
            r.font.color.rgb = _rgb(couleur)
        par.paragraph_format.space_before = Pt(avant)
        par.paragraph_format.space_after = Pt(apres)
        if align == "j":
            par.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        return par

    def rich(self, parts, avant=0, apres=6):
        """parts : liste de (texte, gras) ou de texte simple."""
        par = self.d.add_paragraph()
        for it in parts:
            t, g = (it, False) if isinstance(it, str) else (it[0], it[1])
            r = par.add_run(t)
            r.font.size = Pt(10.5)
            r.font.bold = g
        par.paragraph_format.space_before = Pt(avant)
        par.paragraph_format.space_after = Pt(apres)
        return par

    def ul(self, items, style="List Bullet"):
        for it in items:
            par = self.d.add_paragraph(style=style)
            if isinstance(it, (list, tuple)):
                r = par.add_run(it[0])
                r.font.bold = True
                r.font.size = Pt(10.5)
                r2 = par.add_run(it[1])
                r2.font.size = Pt(10.5)
            else:
                r = par.add_run(it)
                r.font.size = Pt(10.5)
            par.paragraph_format.space_after = Pt(3)
            par.paragraph_format.left_indent = Cm(0.6)

    def ol(self, items):
        self.ul(items, style="List Number")

    def table(self, rows, largeurs=None, header=True, align_num=None, taille=9.5):
        t = self.d.add_table(rows=len(rows), cols=len(rows[0]))
        t.alignment = WD_TABLE_ALIGNMENT.LEFT
        t.autofit = False
        _borders(t)
        _cell_margins(t)
        for i, row in enumerate(rows):
            for j, val in enumerate(row):
                cell = t.cell(i, j)
                cell.text = ""
                par = cell.paragraphs[0]
                par.paragraph_format.space_after = Pt(1)
                par.paragraph_format.space_before = Pt(1)
                par.paragraph_format.line_spacing = 1.05
                r = par.add_run("" if val is None else str(val))
                r.font.size = Pt(taille)
                r.font.name = "Arial"
                if header and i == 0:
                    r.font.bold = True
                    r.font.color.rgb = _rgb("FFFFFF")
                    _shade(cell, NAVY)
                else:
                    if align_num and j in align_num:
                        par.alignment = WD_ALIGN_PARAGRAPH.RIGHT
                    if i % 2 == 0:
                        _shade(cell, SOFT)
                if largeurs:
                    cell.width = Cm(largeurs[j])
        if largeurs:
            for row in t.rows:
                for j, cell in enumerate(row.cells):
                    cell.width = Cm(largeurs[j])
        self.space(4)
        return t

    def kv(self, rows, largeurs=(4.6, 12.4)):
        """Tableau à deux colonnes sans en-tête (rubrique / valeur)."""
        return self.table([list(r) for r in rows], largeurs=largeurs, header=False)

    def note(self, text, titre=""):
        t = self.d.add_table(rows=1, cols=1)
        _borders(t, GOLD, 4)
        _cell_margins(t, 90, 90, 140, 140)
        cell = t.cell(0, 0)
        _shade(cell, SOFT)
        cell.text = ""
        par = cell.paragraphs[0]
        if titre:
            r = par.add_run(titre + "  ")
            r.font.bold = True
            r.font.size = Pt(9.5)
            r.font.color.rgb = _rgb(GOLD2)
        r2 = par.add_run(text)
        r2.font.size = Pt(9.5)
        r2.font.color.rgb = _rgb(INK)
        self.space(6)
        return t

    def space(self, pts=6):
        par = self.d.add_paragraph()
        par.paragraph_format.space_after = Pt(0)
        par.paragraph_format.space_before = Pt(0)
        par.runs and None
        r = par.add_run("")
        r.font.size = Pt(max(1, pts / 2))
        return par

    def page_break(self):
        self.d.add_page_break()

    def sign(self, lignes):
        self.space(10)
        rows = [["Nom, qualité", "Date", "Signature"]] + [[a, b, c] for a, b, c in lignes]
        self.table(rows, largeurs=(6.6, 3.4, 7.0))

    def save(self, path, titre_doc=None, sujet="", mots_cles=""):
        cp = self.d.core_properties
        cp.author = "Elyon Audit & Advisory"
        cp.last_modified_by = "Elyon Audit & Advisory"
        cp.title = titre_doc or ""
        cp.subject = sujet
        cp.keywords = mots_cles
        cp.category = "Dossier de mission"
        cp.comments = "Document de travail — dossier au stade de la planification."
        self.d.save(path)
        return path
