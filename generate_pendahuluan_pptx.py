import os
import sys
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

def build_presentation():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank_layout = prs.slide_layouts[6]

    # Theme Palette: Sleek Dark Slate & Deep Tech Navy (Matching User Example)
    BG_COLOR = RGBColor(11, 19, 43)          # #0B132B Deep Slate
    CARD_BG = RGBColor(22, 34, 58)           # #16223A Card Background
    CARD_BG_ALT = RGBColor(28, 44, 76)       # #1C2C4C Slightly lighter card
    CARD_BORDER = RGBColor(45, 68, 110)      # #2D446E Subtle Border
    
    TEXT_WHITE = RGBColor(248, 250, 252)     # #F8FAFC Heading text
    TEXT_LIGHT = RGBColor(203, 213, 225)     # #CBD5E1 Body text
    TEXT_MUTED = RGBColor(148, 163, 184)     # #94A3B8 Secondary/subtext
    
    ACCENT_CYAN = RGBColor(56, 189, 248)     # #38BDF8 Cyan
    ACCENT_EMERALD = RGBColor(52, 211, 153)  # #34D399 Emerald
    ACCENT_AMBER = RGBColor(251, 191, 36)    # #FBBF24 Amber
    ACCENT_ROSE = RGBColor(244, 63, 94)      # #F43F5E Rose
    ACCENT_PURPLE = RGBColor(168, 85, 247)   # #A855F7 Purple
    ACCENT_INDIGO = RGBColor(99, 102, 241)   # #6366F1 Indigo

    def bg(slide):
        s = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height)
        s.fill.solid()
        s.fill.fore_color.rgb = BG_COLOR
        s.line.fill.background()
        return s

    def header(slide, badge, title, subtitle=None, num=None):
        # Badge Pill
        b = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(0.35), Inches(4.8), Inches(0.32))
        b.fill.solid()
        b.fill.fore_color.rgb = RGBColor(18, 28, 52)
        b.line.color.rgb = ACCENT_CYAN
        b.line.width = Pt(1)
        tf = b.text_frame
        tf.word_wrap = True
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        r = p.add_run()
        r.text = badge.upper()
        r.font.size = Pt(9.5)
        r.font.bold = True
        r.font.color.rgb = ACCENT_CYAN
        r.font.name = "Segoe UI"

        # Title Box
        tb = slide.shapes.add_textbox(Inches(0.8), Inches(0.72), Inches(10.5), Inches(0.85))
        tf_t = tb.text_frame
        tf_t.word_wrap = True
        tf_t.margin_left = tf_t.margin_top = tf_t.margin_right = tf_t.margin_bottom = 0
        p_t = tf_t.paragraphs[0]
        r_t = p_t.add_run()
        r_t.text = title
        r_t.font.size = Pt(21)
        r_t.font.bold = True
        r_t.font.color.rgb = TEXT_WHITE
        r_t.font.name = "Segoe UI"

        if subtitle:
            p_s = tf_t.add_paragraph()
            p_s.space_before = Pt(2)
            r_s = p_s.add_run()
            r_s.text = subtitle
            r_s.font.size = Pt(11)
            r_s.font.color.rgb = ACCENT_CYAN
            r_s.font.name = "Segoe UI"

        if num:
            tb_num = slide.shapes.add_textbox(Inches(11.5), Inches(0.35), Inches(1.0), Inches(0.32))
            tf_num = tb_num.text_frame
            p_num = tf_num.paragraphs[0]
            p_num.alignment = PP_ALIGN.RIGHT
            r_num = p_num.add_run()
            r_num.text = f"{num:02d} / 10"
            r_num.font.size = Pt(11)
            r_num.font.bold = True
            r_num.font.color.rgb = TEXT_MUTED
            r_num.font.name = "Segoe UI"

    def card(slide, left, top, width, height, title=None, border_color=CARD_BORDER, bg_color=CARD_BG, title_color=ACCENT_CYAN, icon_glyph=None):
        c = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
        c.fill.solid()
        c.fill.fore_color.rgb = bg_color
        c.line.color.rgb = border_color
        c.line.width = Pt(1.2)
        
        if title:
            # Title with optional icon glyph
            tb = slide.shapes.add_textbox(left + Inches(0.2), top + Inches(0.14), width - Inches(0.4), Inches(0.35))
            tf = tb.text_frame
            tf.word_wrap = True
            tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
            p = tf.paragraphs[0]
            
            if icon_glyph:
                r_ico = p.add_run()
                r_ico.text = f"{icon_glyph} "
                r_ico.font.size = Pt(12)
                r_ico.font.bold = True
                r_ico.font.color.rgb = title_color
                r_ico.font.name = "Segoe UI Symbol"
                
            r = p.add_run()
            r.text = title
            r.font.size = Pt(12)
            r.font.bold = True
            r.font.color.rgb = title_color
            r.font.name = "Segoe UI"
        return c

    def add_card_text(slide, card_shape, text_paragraphs, top_offset=0.48):
        left = card_shape.left + Inches(0.2)
        top = card_shape.top + Inches(top_offset)
        width = card_shape.width - Inches(0.4)
        height = card_shape.height - Inches(top_offset + 0.1)
        tb = slide.shapes.add_textbox(left, top, width, height)
        tf = tb.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
        for i, (bold_prefix, body, color) in enumerate(text_paragraphs):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            p.space_before = Pt(5)
            if bold_prefix:
                r1 = p.add_run()
                r1.text = bold_prefix + " "
                r1.font.bold = True
                r1.font.size = Pt(9.5)
                r1.font.color.rgb = color or TEXT_WHITE
                r1.font.name = "Segoe UI"
            r2 = p.add_run()
            r2.text = body
            r2.font.size = Pt(9.5)
            r2.font.color.rgb = TEXT_LIGHT
            r2.font.name = "Segoe UI"

    def stat_badge(slide, left, top, width, height, val, lbl, sub=None, color=ACCENT_CYAN):
        c = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
        c.fill.solid()
        c.fill.fore_color.rgb = CARD_BG
        c.line.color.rgb = color
        c.line.width = Pt(1.5)
        tf = c.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = Inches(0.08)
        
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        r = p.add_run()
        r.text = str(val)
        r.font.size = Pt(20)
        r.font.bold = True
        r.font.color.rgb = color
        r.font.name = "Segoe UI"

        p2 = tf.add_paragraph()
        p2.alignment = PP_ALIGN.CENTER
        p2.space_before = Pt(2)
        r2 = p2.add_run()
        r2.text = lbl
        r2.font.size = Pt(10)
        r2.font.bold = True
        r2.font.color.rgb = TEXT_WHITE
        r2.font.name = "Segoe UI"

        if sub:
            p3 = tf.add_paragraph()
            p3.alignment = PP_ALIGN.CENTER
            p3.space_before = Pt(1)
            r3 = p3.add_run()
            r3.text = sub
            r3.font.size = Pt(8.5)
            r3.font.color.rgb = TEXT_MUTED
            r3.font.name = "Segoe UI"
        return c

    def add_notes(slide, text):
        notes_slide = slide.notes_slide
        text_frame = notes_slide.notes_text_frame
        text_frame.text = text.strip()

    # =========================================================================
    # SLIDE 1: JUDUL & IDENTITAS PROPOSAL CAPSTONE
    # =========================================================================
    s1 = prs.slides.add_slide(blank_layout)
    bg(s1)

    # Top Tag
    hb = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(1.5), Inches(1.15), Inches(6.0), Inches(0.42))
    hb.fill.solid()
    hb.fill.fore_color.rgb = RGBColor(18, 28, 52)
    hb.line.color.rgb = ACCENT_CYAN
    tf_hb = hb.text_frame
    p_hb = tf_hb.paragraphs[0]
    p_hb.alignment = PP_ALIGN.CENTER
    r_hb = p_hb.add_run()
    r_hb.text = "PROPOSAL CAPSTONE PROJECT & PENELITIAN SKRIPSI"
    r_hb.font.bold = True
    r_hb.font.size = Pt(11)
    r_hb.font.color.rgb = ACCENT_CYAN
    r_hb.font.name = "Segoe UI"

    # Main Title
    tb_title = s1.shapes.add_textbox(Inches(1.5), Inches(1.8), Inches(10.3), Inches(2.2))
    tf_t = tb_title.text_frame
    tf_t.word_wrap = True
    p1 = tf_t.paragraphs[0]
    r1 = p1.add_run()
    r1.text = "SKILLGAP ANALYZER"
    r1.font.size = Pt(38)
    r1.font.bold = True
    r1.font.color.rgb = TEXT_WHITE
    r1.font.name = "Segoe UI"

    p2 = tf_t.add_paragraph()
    p2.space_before = Pt(8)
    r2 = p2.add_run()
    r2.text = "Platform Analisis Kesenjangan Keterampilan Berbasis Bukti (Evidence-Backed)\n& Perencanaan Karir Terarah Mahasiswa Informatika Menuju Industri IT"
    r2.font.size = Pt(15.5)
    r2.font.color.rgb = ACCENT_CYAN
    r2.font.name = "Segoe UI"

    # 3 Focus Cards on Title Slide
    cards_data = [
        ("Kesenjangan Kurikulum vs Industri", "Asimetri terminologi antara silabus akademik konseptual dan spesifikasi alat di lowongan kerja IT.", ACCENT_ROSE, "[!]"),
        ("Penilaian Mandiri Berbasis Bukti", "Menghapus bias 'klaim teks resume' dengan pemisahan level kemahiran & audit repositori GitHub.", ACCENT_EMERALD, "[✓]"),
        ("Algoritma Transparan & Anti-Black-Box", "Formula Simple & Weighted Coverage yang deterministik, dapat diaudit, dan bebas halusinasi AI.", ACCENT_CYAN, "[#]")
    ]
    card_w = Inches(3.2)
    card_gap = Inches(0.35)
    start_x = Inches(1.5)
    for i, (ctitle, cdesc, ccolor, cglyph) in enumerate(cards_data):
        cx = start_x + i * (card_w + card_gap)
        cshape = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, cx, Inches(4.3), card_w, Inches(1.8))
        cshape.fill.solid()
        cshape.fill.fore_color.rgb = CARD_BG
        cshape.line.color.rgb = ccolor
        cshape.line.width = Pt(1.5)
        tf_c = cshape.text_frame
        tf_c.word_wrap = True
        tf_c.margin_left = tf_c.margin_top = tf_c.margin_right = tf_c.margin_bottom = Inches(0.18)
        
        p = tf_c.paragraphs[0]
        r = p.add_run()
        r.text = f"{cglyph} {ctitle}"
        r.font.bold = True
        r.font.size = Pt(11)
        r.font.color.rgb = ccolor
        r.font.name = "Segoe UI"
        
        p_d = tf_c.add_paragraph()
        p_d.space_before = Pt(6)
        r_d = p_d.add_run()
        r_d.text = cdesc
        r_d.font.size = Pt(9.5)
        r_d.font.color.rgb = TEXT_LIGHT
        r_d.font.name = "Segoe UI"

    # Bottom Metadata
    tb_foot = s1.shapes.add_textbox(Inches(1.5), Inches(6.45), Inches(10.3), Inches(0.6))
    tf_f = tb_foot.text_frame
    p_f = tf_f.paragraphs[0]
    r_f = p_f.add_run()
    r_f.text = "Fokus Bahasan: Latar Belakang, Identifikasi Masalah, Perumusan Masalah, Batasan, Tujuan, Persona & Konsep Solusi"
    r_f.font.size = Pt(10.5)
    r_f.font.color.rgb = TEXT_MUTED
    r_f.font.name = "Segoe UI"

    add_notes(s1, """Selamat pagi/siang Bapak/Ibu Dewan Penguji dan rekan-rekan sekalian.
Pada kesempatan ini, kami memaparkan fondasi konseptual Capstone Project kami yang berjudul 'SkillGap Analyzer'.
Presentasi ini berfokus khusus pada landasan awal proyek: latar belakang masalah, identifikasi urgensi di lapangan, perumusan masalah produk dan riset, batasan ruang lingkup, tujuan dan manfaat, persona pengguna representatif, serta konsep solusi yang ditawarkan.""")

    # =========================================================================
    # SLIDE 2: LATAR BELAKANG MASALAH
    # =========================================================================
    s2 = prs.slides.add_slide(blank_layout)
    bg(s2)
    header(s2, "Latar Belakang Masalah", "Kesenjangan Kompetensi Lulusan IT vs Ekspektasi Industri", "Mengapa mahasiswa informatika kesulitan memenuhi persyaratan lowongan kerja tingkat pemula?", 2)

    p_cards = [
        ("1. Asimetri Terminologi Kurikulum", 
         [("Kesenjangan Nomenklatur:", "Silabus akademik kampus umumnya mengajarkan konsep umum teoritis (misal: 'Basis Data Relasional', 'Pemrograman Berorientasi Objek', atau 'Rekayasa Perangkat Lunak').", ACCENT_ROSE),
          ("Tuntutan Spesifik Industri:", "Sebaliknya, lowongan kerja industri menuntut penguasaan alat spesifik: 'PostgreSQL Indexing & Optimization', 'FastAPI Async IO', 'Alembic Database Migration', dan 'Docker Container'.", TEXT_LIGHT),
          ("Dampak Disorientasi:", "Mahasiswa bingung apakah mata kuliah yang diselesaikannya telah relevan dengan ekspektasi nyata pekerjaan.", TEXT_MUTED)],
         ACCENT_ROSE, "[📖]"),
        ("2. Bias Penilaian Mandiri (Self-Assessment)", 
         [("Dunning-Kruger Effect:", "Pelamar tingkat pemula cenderung mencantumkan daftar keahlian panjang di resume tanpa membedakan pemahaman konsep (Level 1) vs keahlian praktisi mandiri (Level 2-3).", ACCENT_AMBER),
          ("Klaim Tanpa Artefak Bukti:", "Keahlian hanya diklaim dalam bentuk kata-kata (bullet points) tanpa tautan repositori koding atau demo proyek publik yang dapat diverifikasi.", TEXT_LIGHT),
          ("Kegagalan Skrining:", "Kandidat sering gagal di tahap wawancara teknis karena klaim di resume tidak mencerminkan kemampuan riil.", TEXT_MUTED)],
         ACCENT_AMBER, "[👤]"),
        ("3. Bahaya 'Black-Box AI' Komersial", 
         [("Skor Persentase Arbitrer:", "Sebagian besar platform rekrutmen komersial berbasis AI memberikan persentase kecocokan (misal '85% Match') tanpa rumus transparansi yang dapat diaudit.", ACCENT_PURPLE),
          ("Rentan Halusinasi:", "Model Large Language Models (LLM) tanpa pagaran ontologi sering berhalusinasi dan memberikan interpretasi yang inkonsisten.", TEXT_LIGHT),
          ("Ketiadaan Tindak Lanjut:", "Mahasiswa tidak diberi tahu rumus perhitungannya dan tidak tahu keahlian mana yang paling mendesak untuk dipelajari.", TEXT_MUTED)],
         ACCENT_PURPLE, "[👁️]")
    ]
    card_w = Inches(3.65)
    gap = Inches(0.3)
    start_x = Inches(0.8)
    for i, (ctitle, cparagraphs, ccolor, cglyph) in enumerate(p_cards):
        cx = start_x + i * (card_w + gap)
        c = card(s2, cx, Inches(1.8), card_w, Inches(5.1), ctitle, ccolor, CARD_BG, ccolor, cglyph)
        add_card_text(s2, c, cparagraphs, top_offset=0.48)

    add_notes(s2, """Slide 2 menjelaskan 3 pilar latar belakang masalah:
1. Asimetri istilah: Kurikulum mengajarkan konsep umum, sedangkan lowongan industri menuntut spesifikasi teknologi nyata.
2. Bias self-assessment: Mahasiswa merasa sudah menguasai alat karena pernah mendengar di kelas, padahal belum pernah membuat proyek mandiri.
3. Keterbatasan sistem komersial: Algoritma Black-box AI memberikan persentase kecocokan tanpa formula yang dapat dipertanggungjawabkan.""")

    # =========================================================================
    # SLIDE 3: IDENTIFIKASI & AKAR MASALAH (ROOT CAUSE ANALYSIS)
    # =========================================================================
    s3 = prs.slides.add_slide(blank_layout)
    bg(s3)
    header(s3, "Identifikasi Masalah", "Analisis Akar Masalah: Realita Kampus vs Tuntutan Industri", "Empat titik gesekan (friction points) yang menghambat transisi mahasiswa menuju dunia kerja", 3)

    friction_items = [
        ("A. Format Persyaratan Kerja Tidak Terstruktur", 
         "Deskripsi lowongan tersebar di berbagai portal, menggunakan variasi penulisan sinonim (misal: 'Postgres', 'PSQL', 'PostgreSQL'), serta menggabungkan istilah teknis Inggris dengan kalimat bahasa Indonesia (code-mixing).",
         ACCENT_CYAN, "01"),
        ("B. Ketiadaan Pemetaan Kompetensi yang Objektif", 
         "Mahasiswa kesulitan membedakan antara sekadar pernah mendengar istilah (skill mention), kecocokan kata kunci (skill match), dan kemahiran praktisi berbasis bukti (skill proficiency).",
         ACCENT_EMERALD, "02"),
        ("C. Ketidakjelasan Prioritas Kesenjangan", 
         "Tanpa pemisahan bobot persyaratan (Keterampilan Wajib vs Diutamakan), mahasiswa sering membuang waktu berminggu-minggu mempelajari teknologi pelengkap sebelum menguasai fondasi inti.",
         ACCENT_AMBER, "03"),
        ("D. Tidak Ada Penghubung antara Evaluasi dan Rencana Belajar", 
         "Mengetahui kelemahan diri belum tentu menghasilkan rencana aksi. Mahasiswa membutuhkan kurikulum remedial bertahap dengan modul rujukan resmi dan proyek latihan konkret.",
         ACCENT_ROSE, "04")
    ]

    f_w = Inches(5.7)
    f_h = Inches(2.35)
    for i, (ftitle, fdesc, fcolor, fnum) in enumerate(friction_items):
        r_idx = i // 2
        c_idx = i % 2
        x = Inches(0.8) + c_idx * (f_w + Inches(0.33))
        y = Inches(1.8) + r_idx * (f_h + Inches(0.25))
        c = card(s3, x, y, f_w, f_h, f"{fnum}. {ftitle}", fcolor, CARD_BG, fcolor)
        tb = s3.shapes.add_textbox(x + Inches(0.2), y + Inches(0.48), f_w - Inches(0.4), f_h - Inches(0.55))
        tf = tb.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        r = p.add_run()
        r.text = fdesc
        r.font.size = Pt(9.5)
        r.font.color.rgb = TEXT_LIGHT
        r.font.name = "Segoe UI"

    add_notes(s3, """Slide 3 membedah 4 akar masalah spesifik:
A. Teks lowongan tidak terstruktur dan sarat sinonim istilah.
B. Ketiadaan pemetaan objektif yang membedakan hafalan teori dengan kemampuan praktis.
C. Ketidakjelasan prioritas: mana yang wajib (Mandatory) dan mana yang sekadar pelengkap (Preferred).
D. Ketiadaan jembatan konkrit antara hasil penilaian dengan rencana belajar remedial.""")

    # =========================================================================
    # SLIDE 4: TARGET PENGGUNA & PERSONA REPRESENTATIF
    # =========================================================================
    s4 = prs.slides.add_slide(blank_layout)
    bg(s4)
    header(s4, "Target Pengguna & Persona", "Persona Pengguna Representatif: 'Rian' (Mahasiswa Semester 7)", "Representasi nyata mahasiswa teknik informatika yang mempersiapkan diri menuju magang industri", 4)

    # Left Card: Profile & Attributes
    c_p1 = card(s4, Inches(0.8), Inches(1.8), Inches(4.2), Inches(5.1), "Profil & Latar Belakang Mahasiswa", ACCENT_CYAN, CARD_BG, ACCENT_CYAN, "[🎓]")
    add_card_text(s4, c_p1, [
        ("Nama Persona:", "Rian (Mahasiswa Informatika S1)", ACCENT_WHITE := TEXT_WHITE),
        ("Semester:", "Semester 7 (Menjelang Magang & Tugas Akhir)", ACCENT_CYAN),
        ("Target Karir:", "Junior Backend Developer", ACCENT_EMERALD),
        ("Riwayat Akademik:", "Telah lulus mata kuliah inti: Pemrograman Berorientasi Objek (PBO), Basis Data, Rekayasa Perangkat Lunak, dan Jaringan Komputer.", TEXT_LIGHT),
        ("Pengalaman Coding:", "Pernah membuat tugas kuliah pemrograman Python dan query SQL dasar, namun belum pernah memiliki pengalaman kerja atau magang nyata.", TEXT_LIGHT),
        ("Karakteristik:", "Memiliki motivasi tinggi untuk belajar, namun merasa cemas dan ragu akan kedalaman kompetensi dirinya menghadapi wawancara teknis.", TEXT_MUTED)
    ], top_offset=0.45)

    # Right Side: 3 Contextual Cards
    c_p2 = card(s4, Inches(5.3), Inches(1.8), Inches(7.23), Inches(1.5), "Kutipan Keresahan (Voice of User)", ACCENT_AMBER, CARD_BG_ALT, ACCENT_AMBER, "[💬]")
    add_card_text(s4, c_p2, [
        ("Kata Rian:", "\"Saya sering membaca lowongan Junior Backend yang meminta Docker, REST API, JWT, dan ORM. Di kampus saya hanya diajarkan query SELECT SQL dan sintaks fungsi. Saya bingung materi mana yang harus saya pelajari lebih dulu dan bagaimana membuktikan kemampuan saya di CV tanpa pengalaman magang.\"", TEXT_WHITE)
    ], top_offset=0.42)

    c_p3 = card(s4, Inches(5.3), Inches(3.55), Inches(7.23), Inches(1.6), "Empat Kendala Utama yang Dihadapi Rian", ACCENT_ROSE, CARD_BG, ACCENT_ROSE, "[⚠️]")
    add_card_text(s4, c_p3, [
        ("1. Disorientasi Persyaratan:", "Merasa bingung membedakan antara kebutuhan mutlak vs pelengkap.", ACCENT_ROSE),
        ("2. Self-Assessment Bias:", "Ragu apakah kemampuan Python-nya sudah cukup untuk standar junior.", ACCENT_AMBER),
        ("3. Tanpa Prioritas Remediasi:", "Tidak memiliki peta jalan (roadmap) terstruktur untuk mengejar ketertinggalan.", ACCENT_CYAN),
        ("4. Portofolio Lemah:", "Hanya mengklaim keahlian di CV tanpa bukti artefak repositori GitHub nyata.", TEXT_MUTED)
    ], top_offset=0.42)

    c_p4 = card(s4, Inches(5.3), Inches(5.35), Inches(7.23), Inches(1.55), "Kebutuhan Solusi yang Diharapkan Rian", ACCENT_EMERALD, CARD_BG, ACCENT_EMERALD, "[🎯]")
    add_card_text(s4, c_p4, [
        ("Harapan Pengguna:", "- Mengetahui secara jujur dan transparan persentase kesiapan dirinya terhadap lowongan target.\n- Memperoleh daftar kesenjangan prioritas tinggi yang harus diselesaikan dalam 4 minggu.\n- Memiliki panduan menautkan repositori GitHub nyata sebagai bukti penguasaan alat.", ACCENT_EMERALD)
    ], top_offset=0.42)

    add_notes(s4, """Slide 4 memperkenalkan persona 'Rian', mahasiswa informatika semester 7.
Rian adalah representasi audiens utama kami: telah lulus mata kuliah teori dasar, namun mengalami imposter syndrome ketika melihat lowongan industri yang meminta Docker, FastAPI, dan ORM.
Rian membutuhkan platform yang tidak menghakimi, melainkan membimbingnya secara terukur menuju kualifikasi industri.""")

    # =========================================================================
    # SLIDE 5: PERUMUSAN MASALAH (RESEARCH QUESTIONS & ENGINEERING)
    # =========================================================================
    s5 = prs.slides.add_slide(blank_layout)
    bg(s5)
    header(s5, "Perumusan Masalah", "Perumusan Masalah: Rekayasa Produk & Riset Akademis", "Pendekatan ganda (dual-track) untuk menjamin kualitas perangkat lunak sekaligus ketelitian ilmiah", 5)

    c_rq1 = card(s5, Inches(0.8), Inches(1.8), Inches(5.7), Inches(5.1), "Track Rekayasa Produk (Engineering Problems)", ACCENT_CYAN, CARD_BG, ACCENT_CYAN, "[⚙️]")
    add_card_text(s5, c_rq1, [
        ("1. Masalah Normalisasi Istilah:", "Bagaimana menormalkan variasi sinonim teknologi (misal: 'postgres', 'psql', 'REST/API') dari input bebas pengguna ke nama kanonis tanpa tabrakan leksikal?", ACCENT_CYAN),
        ("2. Masalah Evaluasi Deterministik:", "Bagaimana merancang formula evaluasi kesenjangan (Coverage) yang matematis, deterministik, dan dapat diaudit pengguna tanpa ketergantungan model black-box AI?", ACCENT_CYAN),
        ("3. Masalah Prioritisasi Bertingkat:", "Bagaimana membedakan bobot keharusan persyaratan kerja (Mandatory w=2 vs Preferred w=1) dan memetakannya terhadap level kemahiran pengguna?", ACCENT_CYAN),
        ("4. Masalah Verifikasi Berbasis Bukti:", "Bagaimana mengotomatisasi audit bukti portofolio (repositori GitHub) untuk memvalidasi klaim keahlian secara objektif?", ACCENT_CYAN)
    ], top_offset=0.45)

    c_rq2 = card(s5, Inches(6.8), Inches(1.8), Inches(5.7), Inches(5.1), "Track Riset Akademis (Research Questions)", ACCENT_PURPLE, CARD_BG, ACCENT_PURPLE, "[🔬]")
    add_card_text(s5, c_rq2, [
        ("RQ1 (Akurasi Baseline Kamus Aturan):", "Berapa tingkat Precision, Recall, dan F1-Score metode pencocokan berbasis kamus aturan dalam mengidentifikasi keterampilan teknis dari lowongan IT Indonesia?", ACCENT_PURPLE),
        ("RQ2 (Efektivitas Semantic Matching):", "Apakah model Semantic Similarity mampu meningkatkan Recall secara signifikan pada kalimat parafrase fungsional tanpa menurunkan Precision pada istilah spesifik?", ACCENT_PURPLE),
        ("RQ3 (Karakteristik Kesalahan Klasifikasi):", "Pada karakteristik teks, struktur kalimat, atau istilah teknis apa masing-masing metode mengalami False Positive dan False Negative?", ACCENT_PURPLE),
        ("RQ4 (Transparansi & Nilai Guna Pengguna):", "Bagaimana penyajian skor transparan (Explainable Coverage) mempengaruhi kejelasan rencana belajar mahasiswa?", ACCENT_PURPLE)
    ], top_offset=0.45)

    add_notes(s5, """Slide 5 membagi rumusan masalah ke dalam dua jalur (dual-track):
1. Track Rekayasa: 4 masalah fundamental sistem (normalisasi istilah, kalkulasi coverage deterministik, prioritisasi bertingkat, dan audit bukti GitHub).
2. Track Riset Akademis: 4 Research Questions (RQ1 hingga RQ4) yang menguji efektivitas baseline kamus aturan melawan metode semantik, analisis galat, dan transparansi metrik.""")

    # =========================================================================
    # SLIDE 6: BATASAN MASALAH & RUANG LINGKUP (SCOPE BOUNDARIES)
    # =========================================================================
    s6 = prs.slides.add_slide(blank_layout)
    bg(s6)
    header(s6, "Batasan Masalah & Ruang Lingkup", "Ruang Lingkup Proyek: In-Scope vs Out-of-Scope", "Menjaga fokus penelitian dan integritas pengujian MVP dengan batasan operasional yang tegas", 6)

    c_in = card(s6, Inches(0.8), Inches(1.8), Inches(5.7), Inches(5.1), "Ruang Lingkup Terpenuhi (In-Scope MVP)", ACCENT_EMERALD, CARD_BG, ACCENT_EMERALD, "[✓]")
    add_card_text(s6, c_in, [
        ("Fokus Peran Awal Terkendali:", "Fokus mendalam pada posisi Junior Backend Developer dengan 12 kompetensi kanonis terstruktur (8 Mandatory, 4 Preferred).", ACCENT_EMERALD),
        ("Taksonomi Tak Bertabrakan:", "Penyusunan kamus 173 alias leksikal yang dilengkapi aturan regex word boundary untuk mencegah concept collision.", ACCENT_EMERALD),
        ("Evaluasi Deterministik Baku:", "Kalkulasi eksplisit Simple Coverage dan Weighted Coverage yang menampilkan pembilang, penyebut, dan rincian bobot.", ACCENT_EMERALD),
        ("Verifikasi Repositori Publik:", "Pemeriksaan keabsahan repositori GitHub via REST API v3 (bahasa dominan & artefak file penanda).", ACCENT_EMERALD),
        ("Rencana Belajar Remedial:", "Penyusunan kurikulum mingguan bertahap yang dipetakan langsung dari kesenjangan prioritas tinggi.", ACCENT_EMERALD)
    ], top_offset=0.45)

    c_out = card(s6, Inches(6.8), Inches(1.8), Inches(5.7), Inches(5.2), "Batasan Sistem (Out-of-Scope / Non-Tujuan)", ACCENT_ROSE, CARD_BG, ACCENT_ROSE, "[✕]")
    add_card_text(s6, c_out, [
        ("Bukan Alat Otomasi Seleksi (ATS):", "Sistem TIDAK menjamin kelulusan wawancara kerja, bukan penentu kelulusan seleksi HRD, dan tidak merekomendasikan kandidat ke perusahaan.", ACCENT_ROSE),
        ("Bukan Sertifikasi Kemampuan Mutlak:", "Sistem mencatat tingkat kemahiran mandiri (Level 0-4) dan memvalidasi keberadaan kode publik, BUKAN penguji logika runtime atau koding live.", ACCENT_ROSE),
        ("Bukan Model Black-Box Generatif:", "Sistem menolak skor arbitrer AI tanpa rumus matematis yang dapat dipertanggungjawabkan kepada mahasiswa.", ACCENT_ROSE),
        ("Tidak Ada Web Scraping Ilegal:", "Data lowongan dikurasi secara manual dan sah dari portal publik per Oktober 2026 atau ditarik via Public REST APIs resmi.", ACCENT_ROSE),
        ("Tidak Memproses Dokumen Fisik CV:", "Prinsip minimalisasi data UU PDP: sistem tidak mengunggah berkas CV/Resume lengkap.", ACCENT_ROSE)
    ], top_offset=0.45)

    add_notes(s6, """Slide 6 menegaskan batasan ruang lingkup (scope boundaries).
Kami membedakan secara tegas apa yang menjadi fokus kami (In-Scope) dan apa yang bukan menjadi tujuan sistem (Out-of-Scope).
Sistem ini bukan ATS otomatisasi penerimaan kerja dan bukan sertifikasi mutlak.
Pembatasan ini penting agar evaluasi MVP tetap fokus pada akurasi pencocokan dan transparansi nilai kesiapan.""")

    # =========================================================================
    # SLIDE 7: TUJUAN PENELITIAN & REKAYASA (OBJECTIVES)
    # =========================================================================
    s7 = prs.slides.add_slide(blank_layout)
    bg(s7)
    header(s7, "Tujuan Penelitian & Proyek", "Tujuan Strategis Rekayasa Sistem & Target Capaian", "Empat capaian terukur yang diwujudkan melalui platform SkillGap Analyzer", 7)

    goals = [
        ("1. Normalisasi Leksikal Idempotent", 
         "Membangun modul SkillNormalizer yang mampu membersihkan teks inputan bebas dan memetakannya ke bentuk kanonis secara instan dengan hash lookup O(1) serta bebas dari tabrakan leksikal kata pendek.",
         ACCENT_CYAN, "TARGET 1"),
        ("2. Mesin Evaluasi Kesenjangan Transparan", 
         "Mengembangkan GapAnalyzer yang menghitung Simple Coverage dan Weighted Coverage secara matematis tanpa ketergantungan black-box AI, dilengkapi modal dekonstruksi rumus interaktif.",
         ACCENT_EMERALD, "TARGET 2"),
        ("3. Mekanisme Verifikasi Portofolio Otomatis", 
         "Mengintegrasikan audit repositori GitHub REST API v3 guna mengubah status klaim keahlian mahasiswa dari sekadar 'Self-Reported' menjadi 'Verified-Evidence' berbasis artefak koding nyata.",
         ACCENT_AMBER, "TARGET 3"),
        ("4. Sistem Remediasi Terarah 4-Minggu", 
         "Menyediakan generator rencana belajar mingguan yang memprioritaskan kesenjangan wajib (Mandatory) dan menautkan bahan ajar resmi serta artikel tutorial praktisi terkurasi.",
         ACCENT_PURPLE, "TARGET 4")
    ]

    g_w = Inches(5.7)
    g_h = Inches(2.35)
    for i, (gtitle, gdesc, gcolor, gbadge) in enumerate(goals):
        r_idx = i // 2
        c_idx = i % 2
        x = Inches(0.8) + c_idx * (g_w + Inches(0.33))
        y = Inches(1.8) + r_idx * (g_h + Inches(0.25))
        c = card(s7, x, y, g_w, g_h, gtitle, gcolor, CARD_BG, gcolor)
        
        # Target badge in top right of card
        tb_b = s7.shapes.add_textbox(x + g_w - Inches(1.3), y + Inches(0.12), Inches(1.1), Inches(0.28))
        tf_b = tb_b.text_frame
        p_b = tf_b.paragraphs[0]
        p_b.alignment = PP_ALIGN.RIGHT
        r_b = p_b.add_run()
        r_b.text = gbadge
        r_b.font.bold = True
        r_b.font.size = Pt(8.5)
        r_b.font.color.rgb = gcolor
        r_b.font.name = "Segoe UI"

        tb = s7.shapes.add_textbox(x + Inches(0.2), y + Inches(0.48), g_w - Inches(0.4), g_h - Inches(0.55))
        tf = tb.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        r = p.add_run()
        r.text = gdesc
        r.font.size = Pt(9.5)
        r.font.color.rgb = TEXT_LIGHT
        r.font.name = "Segoe UI"

    add_notes(s7, """Slide 7 menyajikan 4 target tujuan strategis proyek:
1. Menghadirkan normalisasi leksikal berkecepatan tinggi O(1) yang aman dari tabrakan kata.
2. Mengembangkan engine evaluasi deterministik yang transparan dan dapat dibedah rumusnya.
3. Mengotomatisasi audit bukti portofolio GitHub untuk memvalidasi klaim keahlian.
4. Menghasilkan roadmap belajar 4 minggu terarah berbasis prioritas kesenjangan.""")

    # =========================================================================
    # SLIDE 8: MANFAAT PENELITIAN & NILAI KEBARUAN (VALUE PROPOSITION)
    # =========================================================================
    s8 = prs.slides.add_slide(blank_layout)
    bg(s8)
    header(s8, "Manfaat & Nilai Kebaruan", "Manfaat Proyek & Nilai Kebaruan (Value Proposition)", "Kontribusi nyata platform bagi mahasiswa, institusi pendidikan, dan perkembangan riset IT", 8)

    benefits = [
        ("Bagi Mahasiswa Informatika", 
         [("Panduan Obyektif:", "Memperoleh kejelasan mengenai posisi kompetensi dirinya terhadap standar riil lowongan kerja industri.", ACCENT_CYAN),
          ("Mereduksi Imposter Syndrome:", "Mengetahui secara transparan materi apa yang sudah dikuasai dan materi mana yang perlu dipelajari.", TEXT_LIGHT),
          ("Efisiensi Waktu Belajar:", "Fokus mempelajari keahlian prioritas tinggi (wajib) sebelum waktu magang tiba.", TEXT_LIGHT),
          ("Portofolio Berbasis Bukti:", "Terdorong membangun artefak koding nyata di repositori GitHub.", TEXT_MUTED)],
         ACCENT_CYAN, "[🎓]"),
        ("Bagi Institusi Perguruan Tinggi", 
         [("Instrumen Audit Kurikulum:", "Menjadi alat ukur keselarasan materi mata kuliah terhadap dinamika tuntutan industri software modern.", ACCENT_EMERALD),
          ("Laporan Akademik Siap Cetak:", "Dosen pembimbing atau Career Center memperoleh laporan kesiapan karier formal bertanda tangan (Academic Readiness Report).", TEXT_LIGHT),
          ("Peningkatan Serapan Lulusan:", "Membantu menaikkan daya saing lulusan baru pada program magang industri.", TEXT_MUTED)],
         ACCENT_EMERALD, "[🏛️]"),
        ("Bagi Pengembangan Ilmu & Riset", 
         [("Ontologi IT Indonesia:", "Menyusun taksonomi 29 keterampilan kanonis dan 173 alias yang adaptif terhadap code-mixing bahasa Indonesia.", ACCENT_PURPLE),
          ("Dataset Ground Truth Teranotasi:", "Menyediakan korpus lowongan teranotasi independen dengan validitas Cohen's Kappa 0.9887.", TEXT_LIGHT),
          ("Studi Komparatif NLP Terapan:", "Membuktikan batasan ilmiah metode aturan leksikal vs pencocokan semantik.", TEXT_MUTED)],
         ACCENT_PURPLE, "[🔬]")
    ]

    b_w = Inches(3.65)
    b_gap = Inches(0.3)
    b_start_x = Inches(0.8)
    for i, (btitle, bparagraphs, bcolor, bglyph) in enumerate(benefits):
        bx = b_start_x + i * (b_w + b_gap)
        c = card(s8, bx, Inches(1.8), b_w, Inches(5.1), btitle, bcolor, CARD_BG, bcolor, bglyph)
        add_card_text(s8, c, bparagraphs, top_offset=0.48)

    add_notes(s8, """Slide 8 memaparkan 3 dimensi manfaat proyek:
1. Bagi Mahasiswa: Memperoleh panduan objektif, efisiensi waktu belajar, dan portofolio koding terverifikasi.
2. Bagi Kampus: Menjadi instrumen asesmen keselarasan kurikulum dengan industri serta menyediakan lembar laporan akademik formal.
3. Bagi Riset: Menghadirkan ontologi kompetensi lokal Indonesia dan dataset acuan dengan reliabilitas saintifik tinggi.""")

    # =========================================================================
    # SLIDE 9: KONSEP SOLUSI YANG DITAWARKAN (CONCEPTUAL FRAMEWORK)
    # =========================================================================
    s9 = prs.slides.add_slide(blank_layout)
    bg(s9)
    header(s9, "Konsep Solusi", "Kerangka Konseptual Solusi: Alur Kerja 4 Pilar Sistem", "Bagaimana SkillGap Analyzer mentransformasikan keresahan mahasiswa menjadi rencana aksi konkret", 9)

    steps = [
        ("Pilar 1: Profil Berbasis Bukti", 
         "Mahasiswa menginput keterampilan yang dimiliki, memilih level kemahiran (0-4), mencatat ringkasan pengalaman, dan melampirkan URL repositori GitHub publik.",
         ACCENT_CYAN, "TAHAP 1"),
        ("Pilar 2: Normalisasi & Katalog", 
         "Sistem membersihkan teks, mencocokkan istilah dengan 173 alias kanonis, serta membandingkannya dengan katalog posisi terstruktur (bobot Mandatory vs Preferred).",
         ACCENT_EMERALD, "TAHAP 2"),
        ("Pilar 3: Evaluasi Deterministik", 
         "Mesin GapAnalyzer menghitung skor Simple Coverage & Weighted Coverage secara transparan serta mengklasifikasikan kesenjangan ke dalam tingkat prioritas High/Medium/Low.",
         ACCENT_AMBER, "TAHAP 3"),
        ("Pilar 4: Remediasi Belajar Terarah", 
         "Kesenjangan prioritas tinggi otomatis ditransformasikan ke dalam roadmap belajar 4 minggu, dilengkapi tautan dokumentasi resmi dan artikel tutorial komunitas.",
         ACCENT_PURPLE, "TAHAP 4")
    ]

    step_w = Inches(2.7)
    step_gap = Inches(0.31)
    step_start_x = Inches(0.8)
    for i, (stitle, sdesc, scolor, sbadge) in enumerate(steps):
        sx = step_start_x + i * (step_w + step_gap)
        c = card(s9, sx, Inches(1.8), step_w, Inches(3.6), stitle, scolor, CARD_BG, scolor)
        
        # Badge
        tb_sb = s9.shapes.add_textbox(sx + Inches(0.18), Inches(2.2), step_w - Inches(0.36), Inches(0.25))
        tf_sb = tb_sb.text_frame
        p_sb = tf_sb.paragraphs[0]
        r_sb = p_sb.add_run()
        r_sb.text = sbadge
        r_sb.font.bold = True
        r_sb.font.size = Pt(8.5)
        r_sb.font.color.rgb = scolor
        r_sb.font.name = "Segoe UI"

        tb = s9.shapes.add_textbox(sx + Inches(0.18), Inches(2.55), step_w - Inches(0.36), Inches(2.7))
        tf = tb.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        r = p.add_run()
        r.text = sdesc
        r.font.size = Pt(9.5)
        r.font.color.rgb = TEXT_LIGHT
        r.font.name = "Segoe UI"

    # Bottom Summary Callout
    c_sum = card(s9, Inches(0.8), Inches(5.65), Inches(11.73), Inches(1.35), "Prinsip Utama: Determinism, Explainability, & Evidence", ACCENT_INDIGO, RGBColor(16, 26, 48))
    add_card_text(s9, c_sum, [
        ("Kausalitas Gamblang:", "Setiap persentase nilai yang keluar dapat ditelusuri variabel pembilang dan penyebutnya. Mahasiswa tidak lagi bertanya-tanya mengapa skornya rendah.", ACCENT_CYAN),
        ("Aksi Nyata:", "Sistem tidak berhenti pada angka persentase, melainkan membimbing mahasiswa menghasilkan artefak repositori GitHub nyata sebelum waktu kelulusan tiba.", ACCENT_EMERALD)
    ], top_offset=0.42)

    add_notes(s9, """Slide 9 menguraikan kerangka kerja konseptual solusi 4 pilar:
1. Profil berbasis bukti (Level 0-4 + link GitHub).
2. Normalisasi kamus cerdas bebas tabrakan kata.
3. Evaluasi deterministik dengan formula transparan Simple & Weighted Coverage.
4. Remediasi bertahap berupa Roadmap 4 Minggu yang dilengkapi modul belajar resmi dan tutorial.""")

    # =========================================================================
    # SLIDE 10: METODOLOGI DSRM & PETA RENCANA PELAKSANAAN
    # =========================================================================
    s10 = prs.slides.add_slide(blank_layout)
    bg(s10)
    header(s10, "Metodologi & Rencana Pelaksanaan", "Metodologi DSRM & Tahapan Pelaksanaan Proyek Capstone", "Siklus rekayasa ilmiah terpadu menuju terwujudnya platform SkillGap Analyzer", 10)

    dsrm_phases = [
        ("Fase 1: Fondasi Konsep & Persona", "Perumusan persona Rian, 4 masalah inti, batasan solusi, dan skala kemahiran baku.", ACCENT_CYAN),
        ("Fase 2: Studi Literatur & Research Gap", "Kajian SOTA (Bhola, Gugnani, Gnehm, Rikala), perumusan RQ1-RQ4, dan protokol DSRM.", ACCENT_CYAN),
        ("Fase 3: Desain Data & Korpus Acuan", "Skema basis data relasional 3NF, kurasi 29 keahlian kanonis, 173 alias, dan korpus uji 15 lowongan.", ACCENT_EMERALD),
        ("Fase 4: Rekayasa Engine & REST API", "Pembangunan SkillNormalizer, GapAnalyzer matematis, backend FastAPI, dan antarmuka web SPA.", ACCENT_EMERALD),
        ("Fase 5: Evaluasi Baseline Empiris", "Pengujian korpus acuan (180 keputusan), uji Cohen's Kappa anotator, dan analisis galat mendalam.", ACCENT_AMBER),
        ("Fase 6: Dokumentasi & Desiminasi", "Penyusunan laporan capstone, naskah riset skripsi, laporan cetak formal, dan open-source repository.", ACCENT_PURPLE)
    ]

    p_w = Inches(3.65)
    p_h = Inches(2.2)
    for i, (ptitle, pdesc, pcolor) in enumerate(dsrm_phases):
        r_idx = i // 3
        c_idx = i % 3
        x = Inches(0.8) + c_idx * (p_w + Inches(0.35))
        y = Inches(1.8) + r_idx * (p_h + Inches(0.3))
        c = card(s10, x, y, p_w, p_h, ptitle, pcolor, CARD_BG, pcolor)
        tb = s10.shapes.add_textbox(x + Inches(0.18), y + Inches(0.48), p_w - Inches(0.36), p_h - Inches(0.55))
        tf = tb.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        r = p.add_run()
        r.text = pdesc
        r.font.size = Pt(9.5)
        r.font.color.rgb = TEXT_LIGHT
        r.font.name = "Segoe UI"

    # Bottom Closing Statement Card
    c_close = card(s10, Inches(0.8), Inches(5.8), Inches(11.73), Inches(1.2), "Komitmen Penyelesaian Proyek Capstone", ACCENT_EMERALD, RGBColor(16, 26, 48))
    add_card_text(s10, c_close, [
        ("Kesiapan Sistem:", "Dengan fondasi masalah yang kokoh, metodologi terstruktur, dan batasan operasional yang jelas, SkillGap Analyzer siap dikembangkan menjadi platform yang memberikan dampak nyata bagi mahasiswa IT.", ACCENT_WHITE),
        ("Sesi Tanya Jawab:", "Terima kasih atas perhatian Bapak/Ibu Dewan Penguji. Kami membuka ruang diskusi untuk masukan penyempurnaan proposal.", ACCENT_CYAN)
    ], top_offset=0.38)

    add_notes(s10, """Slide 10 merangkum peta rencana pelaksanaan proyek berdasarkan 6 tahapan DSRM.
Mulai dari pemantapan konsep di Fase 1 hingga diseminasi laporan formal di Fase 6.
Kami siap menjawab pertanyaan dan menerima masukan dari Dewan Penguji untuk penyempurnaan implementasi.
Terima kasih.""")

    # Save presentation
    output_path = "PRESENTASI_PROPOSAL_SKILLGAP_ANALYZER.pptx"
    prs.save(output_path)
    print(f"Presentation generated successfully: {output_path} (10 Slides)")

if __name__ == "__main__":
    build_presentation()
