import os
import sys
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

def create_presentation():
    prs = Presentation()
    # 16:9 Widescreen dimensions
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank_layout = prs.slide_layouts[6] # blank layout

    # Color Palette: Modern Tech Slate & Deep Navy
    BG_COLOR = RGBColor(11, 19, 43)        # Very deep navy #0B132B
    CARD_BG = RGBColor(26, 38, 71)         # Card background #1A2647
    CARD_BORDER = RGBColor(48, 66, 110)    # Card border #30426E
    CODE_BG = RGBColor(15, 23, 42)         # Code block bg #0F172A
    CODE_BORDER = RGBColor(30, 41, 59)     # Code border
    
    TEXT_WHITE = RGBColor(248, 250, 252)   # #F8FAFC
    TEXT_MUTED = RGBColor(148, 163, 184)   # #94A3B8
    TEXT_LIGHT = RGBColor(203, 213, 225)   # #CBD5E1
    
    ACCENT_CYAN = RGBColor(56, 189, 248)   # #38BDF8
    ACCENT_EMERALD = RGBColor(52, 211, 153)# #34D399
    ACCENT_AMBER = RGBColor(251, 191, 36)  # #FBBF24
    ACCENT_ROSE = RGBColor(244, 63, 94)    # #F43F5E
    ACCENT_PURPLE = RGBColor(168, 85, 247) # #A855F7

    def set_slide_background(slide):
        bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height)
        bg.fill.solid()
        bg.fill.fore_color.rgb = BG_COLOR
        bg.line.fill.background() # no border
        return bg

    def add_header(slide, badge_text, title_text, subtitle_text=None, slide_num=None):
        # Badge
        badge_box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(0.4), Inches(4.5), Inches(0.35))
        badge_box.fill.solid()
        badge_box.fill.fore_color.rgb = RGBColor(20, 30, 55)
        badge_box.line.color.rgb = ACCENT_CYAN
        badge_box.line.width = Pt(1)
        tf = badge_box.text_frame
        tf.word_wrap = True
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        run = p.add_run()
        run.text = badge_text.upper()
        run.font.size = Pt(10)
        run.font.bold = True
        run.font.color.rgb = ACCENT_CYAN
        run.font.name = "Segoe UI"

        # Title
        tb = slide.shapes.add_textbox(Inches(0.8), Inches(0.8), Inches(11.7), Inches(0.8))
        tf_title = tb.text_frame
        tf_title.word_wrap = True
        tf_title.margin_left = tf_title.margin_top = tf_title.margin_right = tf_title.margin_bottom = 0
        p_t = tf_title.paragraphs[0]
        run_t = p_t.add_run()
        run_t.text = title_text
        run_t.font.size = Pt(22)
        run_t.font.bold = True
        run_t.font.color.rgb = TEXT_WHITE
        run_t.font.name = "Segoe UI"

        if subtitle_text:
            p_s = tf_title.add_paragraph()
            p_s.space_before = Pt(3)
            run_s = p_s.add_run()
            run_s.text = subtitle_text
            run_s.font.size = Pt(12)
            run_s.font.color.rgb = ACCENT_CYAN
            run_s.font.name = "Segoe UI"

        if slide_num:
            tb_num = slide.shapes.add_textbox(Inches(11.5), Inches(0.4), Inches(1.0), Inches(0.35))
            tf_num = tb_num.text_frame
            p_num = tf_num.paragraphs[0]
            p_num.alignment = PP_ALIGN.RIGHT
            run_num = p_num.add_run()
            run_num.text = f"{slide_num:02d} / 20"
            run_num.font.size = Pt(11)
            run_num.font.bold = True
            run_num.font.color.rgb = TEXT_MUTED
            run_num.font.name = "Segoe UI"

    def add_card(slide, left, top, width, height, title=None, border_color=CARD_BORDER, bg_color=CARD_BG):
        card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
        card.fill.solid()
        card.fill.fore_color.rgb = bg_color
        card.line.color.rgb = border_color
        card.line.width = Pt(1.2)
        
        if title:
            tb_t = slide.shapes.add_textbox(left + Inches(0.2), top + Inches(0.15), width - Inches(0.4), Inches(0.4))
            tf_t = tb_t.text_frame
            tf_t.word_wrap = True
            tf_t.margin_left = tf_t.margin_top = tf_t.margin_right = tf_t.margin_bottom = 0
            p = tf_t.paragraphs[0]
            run = p.add_run()
            run.text = title
            run.font.size = Pt(13)
            run.font.bold = True
            run.font.color.rgb = ACCENT_CYAN
            run.font.name = "Segoe UI"
        return card

    def add_code_block(slide, left, top, width, height, code_text):
        card = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, left, top, width, height)
        card.fill.solid()
        card.fill.fore_color.rgb = CODE_BG
        card.line.color.rgb = CODE_BORDER
        card.line.width = Pt(1)

        tb = slide.shapes.add_textbox(left + Inches(0.2), top + Inches(0.15), width - Inches(0.4), height - Inches(0.3))
        tf = tb.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0

        lines = code_text.strip().split("\n")
        for i, line in enumerate(lines):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            p.space_after = Pt(2)
            run = p.add_run()
            run.text = line
            run.font.name = "Consolas"
            run.font.size = Pt(9.5)
            
            # Simple syntax highlight simulation
            trimmed = line.strip()
            if trimmed.startswith("//"):
                run.font.color.rgb = RGBColor(100, 116, 139) # comment slate
            elif any(trimmed.startswith(kw) for kw in ["MATCH", "WHERE", "RETURN", "WITH", "OPTIONAL", "MERGE", "SET", "ORDER", "CREATE", "SHOW"]):
                run.font.color.rgb = ACCENT_EMERALD
                run.font.bold = True
            else:
                run.font.color.rgb = TEXT_LIGHT

    def add_notes(slide, notes_text):
        notes_slide = slide.notes_slide
        text_frame = notes_slide.notes_text_frame
        text_frame.text = notes_text.strip()

    # ==========================================
    # SLIDE 1: JUDUL & IDENTITAS PRESENTASI
    # ==========================================
    s1 = prs.slides.add_slide(blank_layout)
    set_slide_background(s1)

    # Hero Badge
    hb = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(1.5), Inches(1.2), Inches(5.0), Inches(0.4))
    hb.fill.solid()
    hb.fill.fore_color.rgb = RGBColor(20, 30, 55)
    hb.line.color.rgb = ACCENT_CYAN
    tf = hb.text_frame
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    run = p.add_run()
    run.text = "PROYEK BASIS DATA GRAF (GRAPH DATABASE) - NEO4J 5.X"
    run.font.bold = True
    run.font.size = Pt(11)
    run.font.color.rgb = ACCENT_CYAN
    run.font.name = "Segoe UI"

    # Main Title Box
    tb_title = s1.shapes.add_textbox(Inches(1.5), Inches(1.8), Inches(10.3), Inches(2.2))
    tf_t = tb_title.text_frame
    tf_t.word_wrap = True
    p1 = tf_t.paragraphs[0]
    r1 = p1.add_run()
    r1.text = "Analisis Kesenjangan Keterampilan (Skill Gap)\nMenggunakan Basis Data Graf Neo4j"
    r1.font.size = Pt(32)
    r1.font.bold = True
    r1.font.color.rgb = TEXT_WHITE
    r1.font.name = "Segoe UI"

    p2 = tf_t.add_paragraph()
    p2.space_before = Pt(12)
    r2 = p2.add_run()
    r2.text = "Pemodelan Labeled Property Graph (LPG), Traversal Multi-Hop O(k), dan Bedah Kueri Cypher Deterministik"
    r2.font.size = Pt(15)
    r2.font.color.rgb = ACCENT_CYAN
    r2.font.name = "Segoe UI"

    # 3 Stat Cards on Title Slide
    cards_data = [
        ("Labeled Property Graph (LPG)", "5 Simpul (User, JobRole, Skill, SkillAlias, Resource)\n4 Relasi Berbobot (POSSESSES, REQUIRES, HAS_*)", ACCENT_PURPLE),
        ("Index-Free Adjacency O(k)", "Kecepatan traversal sub-milidetik (<8 ms)\nBebas dari beban multi-join O(N log N) SQL", ACCENT_EMERALD),
        ("Kueri Cypher Deterministik", "9 Kueri Inti & 5 Kueri Lanjutan\nGap Wajib, Irisan Bukti GitHub, Jaccard & Dual-Coverage", ACCENT_AMBER)
    ]
    card_w = Inches(3.2)
    card_gap = Inches(0.35)
    start_x = Inches(1.5)
    for i, (ctitle, cdesc, ccolor) in enumerate(cards_data):
        cx = start_x + i * (card_w + card_gap)
        cshape = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, cx, Inches(4.3), card_w, Inches(1.8))
        cshape.fill.solid()
        cshape.fill.fore_color.rgb = CARD_BG
        cshape.line.color.rgb = ccolor
        cshape.line.width = Pt(1.5)
        tf_c = cshape.text_frame
        tf_c.word_wrap = True
        tf_c.margin_left = tf_c.margin_top = tf_c.margin_right = tf_c.margin_bottom = Inches(0.2)
        p = tf_c.paragraphs[0]
        r = p.add_run()
        r.text = ctitle
        r.font.bold = True
        r.font.size = Pt(12)
        r.font.color.rgb = ccolor
        r.font.name = "Segoe UI"
        
        p_d = tf_c.add_paragraph()
        p_d.space_before = Pt(8)
        r_d = p_d.add_run()
        r_d.text = cdesc
        r_d.font.size = Pt(10)
        r_d.font.color.rgb = TEXT_LIGHT
        r_d.font.name = "Segoe UI"

    # Footer Metadata
    tb_foot = s1.shapes.add_textbox(Inches(1.5), Inches(6.4), Inches(10.3), Inches(0.6))
    tf_f = tb_foot.text_frame
    p_f = tf_f.paragraphs[0]
    r_f = p_f.add_run()
    r_f.text = "Studi Kasus: Platform SkillGap Analyzer  |  Presenter: Tim Pengembang  |  Edisi Ujian & Dokumentasi Komprehensif"
    r_f.font.size = Pt(11)
    r_f.font.color.rgb = TEXT_MUTED
    r_f.font.name = "Segoe UI"

    add_notes(s1, """Selamat pagi/siang Bapak/Ibu Dosen penguji dan rekan-rekan mahasiswa sekalian.
Pada kesempatan kali ini, kami mempresentasikan penerapan teknologi Basis Data Graf—khususnya Neo4j dengan bahasa kueri deklaratif Cypher—dalam platform 'SkillGap Analyzer'.
Presentasi ini membedah secara menyeluruh mulai dari latar belakang masalah, pemodelan data Labeled Property Graph (LPG), pembuktian keunggulan Index-Free Adjacency O(k), hingga bedah teknis sintaks 14 kueri Cypher yang kami gunakan untuk mendeteksi kesenjangan kompetensi, menghubungkan bukti GitHub, dan merekomendasikan peta jalan belajar.""")

    # Save presentation initially
    prs.save("PRESENTASI_SKILLGAP_ANALYZER_NEO4J.pptx")
    print("Slide 1 generated.")

create_presentation()
