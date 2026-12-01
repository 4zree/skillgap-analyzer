import os
import sys
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

def build_capstone_presentation():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank_layout = prs.slide_layouts[6]

    # Theme Palette: Modern Dark Slate & Deep Tech Navy
    BG_COLOR = RGBColor(11, 19, 43)          # #0B132B Deep Slate
    CARD_BG = RGBColor(23, 37, 65)           # #172541 Card Background
    CARD_BORDER = RGBColor(45, 68, 110)      # #2D446E Border
    CODE_BG = RGBColor(15, 23, 42)           # #0F172A Monospace Code BG
    CODE_BORDER = RGBColor(30, 41, 59)       # Code block border
    
    TEXT_WHITE = RGBColor(248, 250, 252)     # #F8FAFC
    TEXT_LIGHT = RGBColor(203, 213, 225)     # #CBD5E1 Light Slate
    TEXT_MUTED = RGBColor(148, 163, 184)     # #94A3B8 Muted
    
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
        # Badge
        b = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(0.35), Inches(5.2), Inches(0.32))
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
        r_t.font.size = Pt(20)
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
            r_num.text = f"{num:02d} / 20"
            r_num.font.size = Pt(11)
            r_num.font.bold = True
            r_num.font.color.rgb = TEXT_MUTED
            r_num.font.name = "Segoe UI"

    def card(slide, left, top, width, height, title=None, border_color=CARD_BORDER, bg_color=CARD_BG, title_color=ACCENT_CYAN):
        c = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
        c.fill.solid()
        c.fill.fore_color.rgb = bg_color
        c.line.color.rgb = border_color
        c.line.width = Pt(1.2)
        
        if title:
            tb = slide.shapes.add_textbox(left + Inches(0.2), top + Inches(0.12), width - Inches(0.4), Inches(0.35))
            tf = tb.text_frame
            tf.word_wrap = True
            tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
            p = tf.paragraphs[0]
            r = p.add_run()
            r.text = title
            r.font.size = Pt(12)
            r.font.bold = True
            r.font.color.rgb = title_color
            r.font.name = "Segoe UI"
        return c

    def add_notes(slide, text):
        notes_slide = slide.notes_slide
        text_frame = notes_slide.notes_text_frame
        text_frame.text = text.strip()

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

    def table(slide, left, top, width, height, headers, rows, col_widths=None):
        num_rows = len(rows) + 1
        num_cols = len(headers)
        tbl_shape = slide.shapes.add_table(num_rows, num_cols, left, top, width, height)
        tbl = tbl_shape.table

        if col_widths and len(col_widths) == num_cols:
            for j, w in enumerate(col_widths):
                tbl.columns[j].width = w

        for j, h in enumerate(headers):
            cell = tbl.cell(0, j)
            cell.fill.solid()
            cell.fill.fore_color.rgb = RGBColor(15, 28, 54)
            tf = cell.text_frame
            tf.word_wrap = True
            tf.margin_left = tf.margin_right = Inches(0.1)
            tf.margin_top = tf.margin_bottom = Inches(0.06)
            p = tf.paragraphs[0]
            p.alignment = PP_ALIGN.CENTER
            r = p.add_run()
            r.text = h
            r.font.bold = True
            r.font.size = Pt(10)
            r.font.color.rgb = ACCENT_CYAN
            r.font.name = "Segoe UI"

        for i, row in enumerate(rows):
            row_bg = CARD_BG if i % 2 == 0 else RGBColor(19, 31, 55)
            for j, val in enumerate(row):
                cell = tbl.cell(i + 1, j)
                cell.fill.solid()
                cell.fill.fore_color.rgb = row_bg
                tf = cell.text_frame
                tf.word_wrap = True
                tf.margin_left = tf.margin_right = Inches(0.1)
                tf.margin_top = tf.margin_bottom = Inches(0.05)
                p = tf.paragraphs[0]
                p.alignment = PP_ALIGN.CENTER if j > 0 else PP_ALIGN.LEFT
                r = p.add_run()
                r.text = str(val)
                r.font.size = Pt(9.5)
                r.font.name = "Segoe UI"
                if any(k in str(val) for k in ["100.0%", "98.63%", "96.20%", "94.74%", "PASSED", "Verified", "0.9887"]):
                    r.font.bold = True
                    r.font.color.rgb = ACCENT_EMERALD
                elif any(k in str(val) for k in ["HIGH", "Wajib", "False Positives", "Kesenjangan", "Needs Verification"]):
                    r.font.color.rgb = ACCENT_AMBER
                else:
                    r.font.color.rgb = TEXT_LIGHT
        return tbl_shape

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
            p.space_before = Pt(4)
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

    # =========================================================================
    # SLIDE 1: JUDUL & IDENTITAS CAPSTONE PROJECT
    # =========================================================================
    s1 = prs.slides.add_slide(blank_layout)
    bg(s1)

    hb = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(1.5), Inches(1.1), Inches(6.2), Inches(0.42))
    hb.fill.solid()
    hb.fill.fore_color.rgb = RGBColor(18, 28, 52)
    hb.line.color.rgb = ACCENT_CYAN
    tf_hb = hb.text_frame
    p_hb = tf_hb.paragraphs[0]
    p_hb.alignment = PP_ALIGN.CENTER
    r_hb = p_hb.add_run()
    r_hb.text = "SIDANG AKHIR CAPSTONE PROJECT & REKAYASA SISTEM 2026"
    r_hb.font.bold = True
    r_hb.font.size = Pt(11)
    r_hb.font.color.rgb = ACCENT_CYAN
    r_hb.font.name = "Segoe UI"

    tb_title = s1.shapes.add_textbox(Inches(1.5), Inches(1.75), Inches(10.3), Inches(2.2))
    tf_t = tb_title.text_frame
    tf_t.word_wrap = True
    p1 = tf_t.paragraphs[0]
    r1 = p1.add_run()
    r1.text = "SKILLGAP ANALYZER"
    r1.font.size = Pt(36)
    r1.font.bold = True
    r1.font.color.rgb = TEXT_WHITE
    r1.font.name = "Segoe UI"

    p2 = tf_t.add_paragraph()
    p2.space_before = Pt(8)
    r2 = p2.add_run()
    r2.text = "Platform Analisis Kesenjangan Keterampilan Berbasis Bukti (Evidence-Backed)\n& Perencanaan Karir Terarah Mahasiswa Informatika Menuju Industri IT"
    r2.font.size = Pt(16)
    r2.font.color.rgb = ACCENT_CYAN
    r2.font.name = "Segoe UI"

    cards_data = [
        ("Deterministik & Anti-Black-Box", "Formula Simple & Weighted Coverage transparan\nBebas dari halusinasi dan bias scoring acak AI", ACCENT_CYAN),
        ("Verifikasi Bukti Riil GitHub", "Audit otomatis distribusi bahasa & artefak koding\nStatus: Self-Reported, Evidence-Backed, Verified", ACCENT_EMERALD),
        ("Multi-Platform & Live APIs Suite", "Web SPA Tailwind CSS, Mobile Expo SDK 58,\nHimalayas & FreeHire Live Jobs, Dev.to Tutorials", ACCENT_AMBER)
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
        p_d.space_before = Pt(6)
        r_d = p_d.add_run()
        r_d.text = cdesc
        r_d.font.size = Pt(10)
        r_d.font.color.rgb = TEXT_LIGHT
        r_d.font.name = "Segoe UI"

    tb_foot = s1.shapes.add_textbox(Inches(1.5), Inches(6.45), Inches(10.3), Inches(0.6))
    tf_f = tb_foot.text_frame
    p_f = tf_f.paragraphs[0]
    r_f = p_f.add_run()
    r_f.text = "Pengembang: Tim Capstone Informatika  |  Target: Junior Backend Developer  |  Rilis: v1.0.0 Production-Ready (Fase 1-9 Selesai)"
    r_f.font.size = Pt(10.5)
    r_f.font.color.rgb = TEXT_MUTED
    r_f.font.name = "Segoe UI"

    add_notes(s1, """Selamat pagi/siang Bapak/Ibu Dewan Penguji dan rekan-rekan sekalian.
Pada kesempatan ini kami mempresentasikan hasil rekayasa perangkat lunak dan penelitian ilmiah Capstone Project kami: 'SkillGap Analyzer'.
Platform ini dibangun untuk memecahkan salah satu tantangan terbesar lulusan perguruan tinggi IT, yaitu asimetri informasi kompetensi antara kurikulum akademik kampus dengan kebutuhan riil lowongan kerja industri IT.
Sistem ini telah kami selesaikan secara utuh dari Fase 1 hingga Fase 9, mencakup backend FastAPI, arsitektur relasional 3NF, web responsif SPA, aplikasi mobile Expo React Native, knowledge graph Neo4j, serta integrasi live API dengan GitHub, bursa lowongan kerja, dan artikel belajar praktisi.""")

    # =========================================================================
    # SLIDE 2: LATAR BELAKANG & URGENSI MASALAH
    # =========================================================================
    s2 = prs.slides.add_slide(blank_layout)
    bg(s2)
    header(s2, "Latar Belakang & Identifikasi Masalah", "Kesenjangan Kompetensi Lulusan IT vs Kebutuhan Industri", "Mengapa mahasiswa kesulitan memenuhi kualifikasi lowongan kerja tingkat pemula (entry-level)?", 2)

    p_cards = [
        ("1. Asimetri Terminologi Kurikulum", 
         [("Kesenjangan Bahasa:", "Kurikulum mengajarkan konsep umum seperti 'Basis Data' atau 'Pemrograman Web'. Lowongan industri meminta alat spesifik: 'PostgreSQL Indexing', 'FastAPI Async IO', 'Alembic Migration', 'Docker Container'.", ACCENT_ROSE),
          ("Disorientasi Mahasiswa:", "Mahasiswa bingung apakah materi kuliah yang dipelajarinya sudah cukup atau tidak relevan dengan kebutuhan nyata industri software.", TEXT_MUTED)],
         ACCENT_ROSE),
        ("2. Bias Penilaian Mandiri (Self-Assessment)", 
         [("Dunning-Kruger Effect:", "Pelamar pemula mencantumkan banyak keterampilan di CV tanpa membedakan taraf pemahaman konsep (Level 1) vs keahlian praktisi mandiri (Level 2-3).", ACCENT_AMBER),
          ("Ketiadaan Artefak Bukti:", "Klaim keahlian di resume tidak disertai repositori publik atau demo proyek nyata, membuat asesmen rekruter menjadi bias.", TEXT_MUTED)],
         ACCENT_AMBER),
        ("3. Bahaya 'Black-Box AI' Komersial", 
         [("Skor Tanpa Rumus:", "Platform pencocokan CV komersial memberikan skor persentase secara arbitrer tanpa transparansi formula matematis.", ACCENT_PURPLE),
          ("Halusinasi & Ketidakpastian:", "LLM mentah rentan halusinasi dan tidak dapat diaudit pertanggungjawabannya dalam konteks evaluasi akademik mahasiswa.", TEXT_MUTED)],
         ACCENT_PURPLE)
    ]
    card_w = Inches(3.65)
    gap = Inches(0.3)
    start_x = Inches(0.8)
    for i, (ctitle, cparagraphs, ccolor) in enumerate(p_cards):
        cx = start_x + i * (card_w + gap)
        c = card(s2, cx, Inches(1.8), card_w, Inches(3.6), ctitle, ccolor, CARD_BG, ccolor)
        add_card_text(s2, c, cparagraphs, top_offset=0.45)

    pb = card(s2, Inches(0.8), Inches(5.6), Inches(11.73), Inches(1.4), "Persona Representatif Pengguna: 'Rian' (Mahasiswa Teknik Informatika Semester 7)", ACCENT_CYAN, RGBColor(16, 26, 48))
    add_card_text(s2, pb, [
        ("Karakteristik:", "Telah lulus mata kuliah PBO, Basis Data, dan RPL. Mengincar posisi Junior Backend Developer untuk program magang/kerja pertama.", ACCENT_CYAN),
        ("Pain Points:", "Bingung dengan tumpukan syarat lowongan (ORM, JWT, Docker, PyTest), ragu kemampuan dirinya, dan tidak memiliki rencana belajar terarah sebelum melamar.", TEXT_LIGHT)
    ], top_offset=0.42)

    add_notes(s2, """Slide 2 menjelaskan tiga akar masalah krusial yang mendasari proyek ini:
1. Asimetri terminologi antara silabus akademik vs spesifikasi alat di lowongan kerja.
2. Bias penilaian mandiri di mana mahasiswa tidak memisahkan teori vs kemampuan praktis, serta ketiadaan bukti koding.
3. Keterbatasan sistem komersial yang mengandalkan Black-Box AI tanpa pertanggungjawaban rumus.
Kami juga mendefinisikan persona 'Rian' (Mahasiswa Semester 7) sebagai baseline pengguna yang dipecahkan masalahnya.""")

    # =========================================================================
    # SLIDE 3: TUJUAN, BATASAN SOLUSI & NILAI KEBARUAN
    # =========================================================================
    s3 = prs.slides.add_slide(blank_layout)
    bg(s3)
    header(s3, "Tujuan & Batasan Solusi", "Tujuan Strategis & Ruang Lingkup Proyek Capstone", "Menghadirkan sistem analisis kompetensi yang deterministik, transparan, dan berbasis bukti nyata", 3)

    c1 = card(s3, Inches(0.8), Inches(1.8), Inches(5.7), Inches(5.2), "Tujuan Utama Rekayasa Sistem (Objectives)", ACCENT_EMERALD, CARD_BG, ACCENT_EMERALD)
    add_card_text(s3, c1, [
        ("1. Mesin Normalisasi Leksikal Idempotent:", "Membangun modul pembersih dan pemeta alias teks otomatis dengan batasan batas kata (regex word boundaries) untuk mencegah tabrakan konsep.", ACCENT_CYAN),
        ("2. Mesin Evaluasi Kesenjangan Deterministik:", "Menghitung Simple Coverage dan Weighted Coverage secara matematis tanpa ketergantungan model kotak hitam (black-box).", ACCENT_CYAN),
        ("3. Audit Portofolio Berbasis Bukti:", "Mengotomatisasi verifikasi repositori koding GitHub API v3 guna membuktikan keabsahan klaim penguasaan alat secara obyektif.", ACCENT_CYAN),
        ("4. Remediasi Terarah 4-Minggu:", "Menyusun kurikulum perbaikan kesenjangan kompetensi dengan rujukan dokumentasi resmi dan artikel tutorial komunitas praktisi.", ACCENT_CYAN),
        ("5. Kepatuhan Regulasi Privasi:", "Menerapkan enkripsi sandi PBKDF2 100k iterasi dan pemenuhan hak Right to be Forgotten sesuai UU PDP No. 27/2022.", ACCENT_CYAN)
    ], top_offset=0.45)

    c2 = card(s3, Inches(6.8), Inches(1.8), Inches(5.7), Inches(5.2), "Batasan Ruang Lingkup (Scope Boundaries)", ACCENT_ROSE, CARD_BG, ACCENT_ROSE)
    add_card_text(s3, c2, [
        ("Bukan Otomasi Penerimaan Kerja:", "Sistem tidak bertindak sebagai applicant tracking system (ATS) atau penentu kelulusan seleksi kerja, melainkan instrumen edukasi kesiapan kompetensi diri.", ACCENT_AMBER),
        ("Bukan Sertifikasi Mutlak:", "Sistem mencatat tingkat kemahiran klaim mandiri (Level 0-4) dan memvalidasi keberadaan artefak kode publik, bukan menguji logika runtime pengguna.", ACCENT_AMBER),
        ("Fokus Peran Awal (MVP):", "Fokus mendalam pada Junior Backend Developer (12 kompetensi kanonis terstruktur), diperluas ke Frontend Developer dan Data Analyst.", ACCENT_AMBER),
        ("Legalitas & Etika Pengambilan Data:", "Tidak melakukan web scraping ilegal. Data korpus lowongan dikurasi secara sah dan lowongan live diakses melalui Public REST APIs resmi.", ACCENT_AMBER),
        ("Filosofi Rekayasa:", "'Clarity Over Mystery' — Setiap metrik skor yang dihasilkan wajib dapat didekonstruksi asal-usulnya oleh pengguna.", ACCENT_AMBER)
    ], top_offset=0.45)

    add_notes(s3, """Slide 3 menggarisbawahi 5 tujuan utama sistem dan 5 batasan ruang lingkup.
Sistem ini fokus pada paradigma 'Evidence-Backed Matching' dan menolak klaim otomatisasi rekrutmen.
Kami menegaskan bahwa peran utama kami di MVP adalah Junior Backend Developer karena taksonomi keahliannya sangat matang di industri.
Prinsip utama yang dipegang adalah 'Clarity Over Mystery': transparansi algoritma di atas segalanya.""")

    # =========================================================================
    # SLIDE 4: METODOLOGI PENELITIAN & REKAYASA (DSRM)
    # =========================================================================
    s4 = prs.slides.add_slide(blank_layout)
    bg(s4)
    header(s4, "Metodologi Ilmiah & Rekayasa", "Kerangka Kerja Design Science Research (DSRM)", "6 Tahapan terstruktur pengembangan dan pengujian artefak perangkat lunak (Peffers et al., 2007)", 4)

    dsrm_steps = [
        ("1. Problem Identification", "Identifikasi asimetri kurikulum IT vs industri & bias self-assessment lulusan baru.", ACCENT_CYAN),
        ("2. Objectives Definition", "Merumuskan kebutuhan sistem analisis kesenjangan deterministik, transparan, dan berbasis bukti.", ACCENT_CYAN),
        ("3. Design & Development", "Membangun arsitektur multi-platform (FastAPI, SQLite 3NF, Web SPA, Expo Mobile, Neo4j).", ACCENT_EMERALD),
        ("4. Demonstration", "Demonstrasi sistem terhadap korpus 15 lowongan kerja riil Indonesia (180 titik keputusan).", ACCENT_EMERALD),
        ("5. Evaluation", "Evaluasi kuantitatif baseline vs semantik, Kappa agreement (0.9887), dan error analysis.", ACCENT_AMBER),
        ("6. Communication", "Penyusunan dokumen Capstone, naskah riset skripsi, laporan cetak formal, dan open repository.", ACCENT_PURPLE)
    ]
    dsrm_w = Inches(3.65)
    dsrm_h = Inches(2.2)
    for i, (stitle, sdesc, scolor) in enumerate(dsrm_steps):
        row = i // 3
        col = i % 3
        x = Inches(0.8) + col * (dsrm_w + Inches(0.35))
        y = Inches(1.8) + row * (dsrm_h + Inches(0.3))
        c = card(s4, x, y, dsrm_w, dsrm_h, stitle, scolor, CARD_BG, scolor)
        tb = s4.shapes.add_textbox(x + Inches(0.18), y + Inches(0.48), dsrm_w - Inches(0.36), dsrm_h - Inches(0.6))
        tf = tb.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        r = p.add_run()
        r.text = sdesc
        r.font.size = Pt(9.5)
        r.font.color.rgb = TEXT_LIGHT
        r.font.name = "Segoe UI"

    # Bottom Callout Box
    cb = card(s4, Inches(0.8), Inches(5.8), Inches(11.73), Inches(1.2), "Justifikasi Ilmiah Pemilihan Metodologi DSRM", ACCENT_INDIGO, RGBColor(16, 26, 48))
    add_card_text(s4, cb, [
        ("Mengapa DSRM:", "DSRM memadukan ketelitian ilmiah akademik (rigor) dengan kegunaan praktis rekayasa sistem nyata (relevance).", ACCENT_INDIGO),
        ("Standar Publikasi:", "Metodologi ini menjamin artefak perangkat lunak yang dibangun dapat diuji hipotesisnya secara empiris dan memenuhi standar IEEE / ACM.", TEXT_LIGHT)
    ], top_offset=0.38)

    add_notes(s4, """Slide 4 menjelaskan metodologi penelitian Design Science Research Methodology (DSRM) yang memandu proyek ini melalui 6 fase berurutan:
Mulai dari identifikasi masalah, perumusan tujuan, desain arsitektur, demonstrasi aplikasi, evaluasi empiris menggunakan metrik statistik standar, hingga komunikasi ilmiah dalam bentuk laporan capstone dan naskah skripsi.""")

    # =========================================================================
    # SLIDE 5: ARSITEKTUR SISTEM MULTI-PLATFORM
    # =========================================================================
    s5 = prs.slides.add_slide(blank_layout)
    bg(s5)
    header(s5, "Arsitektur Sistem & Rekayasa", "Arsitektur Multi-Platform & Aliran Data End-to-End", "Pemisahan lapisan (Separation of Concerns) yang modular, asinkron, dan tangguh", 5)

    arch_layers = [
        ("Lapisan Presentasi (Client UI)", 
         "1. Web SPA: Vanilla JS ES6+ reaktif, Tailwind CSS, zero build step, layout cetak @media print.\n2. Mobile App: React Native & Expo SDK 58, 4 tab navigasi, cockpit score dial, host config modal.",
         ACCENT_CYAN),
        ("Lapisan Layanan API (FastAPI REST)", 
         "1. Auth Router: JWT HS256, OAuth2 Bearer, UU PDP Right to be Forgotten.\n2. Catalog & Skills Router: Master kanonis, live normalizer endpoint.\n3. Analysis Router: Kalkulasi skor deterministik, explainability breakdown payload.\n4. Learning Plan & Neo4j Router: Rencana belajar 4 minggu & Cypher queries.",
         ACCENT_EMERALD),
        ("Lapisan Inti Logika Bisnis (Core Engine)", 
         "1. SkillNormalizer: Sanitasi leksikal, regex boundaries, 173 alias idempotent.\n2. GapAnalyzer: Evaluasi coverage (Simple & Weighted), matriks prioritas.\n3. SemanticMatcher: Scikit-learn TF-IDF N-gram (1-3), Sentence Max-P Cosine.\n4. SecurityModule: Hashing PBKDF2-HMAC-SHA256 (100k iterasi), salt 16-byte.",
         ACCENT_AMBER),
        ("Lapisan Integrasi Eksternal (Async HTTPX)", 
         "1. GitHub REST API v3: Audit repositori bukti (bahasa & penanda artefak file).\n2. Himalayas & FreeHire APIs: Sinkronisasi lowongan bursa kerja live.\n3. Dev.to REST API: Kurasi artikel tutorial praktisi berdasarkan tag keahlian.",
         ACCENT_PURPLE),
        ("Lapisan Persistensi Data (Storage)", 
         "1. SQLite 3NF / PostgreSQL: 12 tabel relasional, cascade deletion, integritas referensial.\n2. Neo4j Knowledge Graph: Labeled Property Graph (LPG), 5 simpul, 4 relasi berbobot.",
         ACCENT_ROSE)
    ]

    col_w = Inches(2.25)
    gap_arch = Inches(0.12)
    start_x_arch = Inches(0.8)
    for i, (atitle, adesc, acolor) in enumerate(arch_layers):
        ax = start_x_arch + i * (col_w + gap_arch)
        c = card(s5, ax, Inches(1.8), col_w, Inches(5.1), atitle, acolor, CARD_BG, acolor)
        tb = s5.shapes.add_textbox(ax + Inches(0.1), Inches(2.3), col_w - Inches(0.2), Inches(4.4))
        tf = tb.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
        p = tf.paragraphs[0]
        r = p.add_run()
        r.text = adesc
        r.font.size = Pt(8.8)
        r.font.color.rgb = TEXT_LIGHT
        r.font.name = "Segoe UI"

    add_notes(s5, """Slide 5 membedah arsitektur perangkat lunak 5 lapisan sistem:
1. Lapisan Presentasi: Web SPA modern Vanilla JS + Tailwind CSS dan Mobile App Expo React Native.
2. Lapisan Layanan API: FastAPI RESTful yang asinkron dan terbagi ke dalam 7 router modular.
3. Lapisan Inti Logika Bisnis: Menampung 4 engine utama (Normalizer, Gap Analyzer, Semantic Matcher, Security).
4. Lapisan Integrasi Eksternal: Menghubungkan sistem ke GitHub v3, Himalayas, FreeHire, dan Dev.to secara asinkron.
5. Lapisan Persistensi: Basis data relasional 3NF SQLite dan Basis Data Graf Neo4j.""")

    # =========================================================================
    # SLIDE 6: SKEMA DATA RELASIONAL 3NF & TAKSONOMI SKILL
    # =========================================================================
    s6 = prs.slides.add_slide(blank_layout)
    bg(s6)
    header(s6, "Struktur Data & Taksonomi", "Skema Basis Data Relasional 3NF & 29 Keterampilan Kanonis", "Organisasi 12 tabel ternormalisasi memenuhi Third Normal Form (3NF) tanpa anomali redudansi", 6)

    headers_db = ["Nama Tabel", "Entitas & Peran dalam Sistem", "Kardinalitas & Foreign Key", "Kepatuhan Relasional"]
    rows_db = [
        ["users", "Master pengguna, kredensial PBKDF2 hash, preferensi karir", "1 : N ke user_skills, analysis_runs, plans", "3NF (Independen)"],
        ["skills", "Master 29 kompetensi kanonis (Backend, Frontend, Data)", "1 : N ke aliases, job_role_skills, resources", "3NF (Master Skill)"],
        ["skill_aliases", "173 Sinonim variasi penulisan leksikal istilah", "N : 1 ke skills (ON DELETE CASCADE)", "3NF (Lookup Alias)"],
        ["job_roles", "Katalog jabatan (Junior Backend, Frontend, Data Analyst)", "1 : N ke requirements, sources, analysis", "3NF (Master Jabatan)"],
        ["job_role_skills", "Pemetaan syarat posisi, pembobotan (w=2 vs w=1)", "N : 1 ke job_roles & skills (Unique Pair)", "3NF (Junction Table)"],
        ["job_sources", "Rekam jejak kurasi dokumen lowongan acuan & live", "N : 1 ke job_roles", "3NF (Metadata Sumber)"],
        ["user_skills", "Inventaris kemahiran pengguna (0-4), bukti URL GitHub", "N : 1 ke users & skills", "3NF (Portofolio)"],
        ["analysis_runs", "Log riwayat sesi eksekusi analisis & skor cakupan", "N : 1 ke users & job_roles", "3NF (Histori Evaluasi)"],
        ["analysis_results", "Detail evaluasi per skill, status gap & prioritas", "N : 1 ke analysis_runs (Cascade Delete)", "3NF (Rincian Sesi)"],
        ["learning_resources", "Katalog 29 modul rujukan resmi, durasi, kesulitan", "N : 1 ke skills", "3NF (Bahan Ajar)"],
        ["learning_plans", "Header rencana belajar remedial pengguna aktif", "N : 1 ke users & job_roles", "3NF (Roadmap Header)"],
        ["learning_plan_items", "Milestone tugas mingguan dengan checklist status", "N : 1 ke learning_plans & skills", "3NF (Roadmap Detail)"]
    ]
    col_w_db = [Inches(1.8), Inches(4.5), Inches(3.6), Inches(1.83)]
    table(s6, Inches(0.8), Inches(1.8), Inches(11.73), Inches(5.1), headers_db, rows_db, col_w_db)

    add_notes(s6, """Slide 6 menyajikan desain basis data relasional 3NF yang terdiri dari 12 tabel.
Setiap tabel terisolasi dengan integritas referensial ketat (CASCADE / RESTRICT).
Kami mengelola master 29 kompetensi kanonis lintas 3 peran (Backend, Frontend, Data Analyst) dengan 173 alias sinonim.
Struktur ini memastikan tidak terjadi anomali modifikasi, penyisipan, maupun penghapusan data.""")

    # =========================================================================
    # SLIDE 7: MESIN NORMALISASI LEKSIKAL & ANTI-COLLISION
    # =========================================================================
    s7 = prs.slides.add_slide(blank_layout)
    bg(s7)
    header(s7, "Mesin Normalisasi Leksikal", "SkillNormalizer & Pencegahan Tabrakan Konsep (Collision Guard)", "Menghubungkan variasi input pengguna dan teks lowongan ke bentuk kanonis secara presisi", 7)

    c_norm1 = card(s7, Inches(0.8), Inches(1.8), Inches(5.7), Inches(5.2), "Mekanisme Pembersihan Teks & Idempotensi", ACCENT_CYAN, CARD_BG, ACCENT_CYAN)
    add_card_text(s7, c_norm1, [
        ("1. Sanitasi Garis Miring (Slash Handling):", "Mengonversi pola garis miring menjadi spasi: 'REST/API' -> 'rest api', 'CI/CD' -> 'ci cd'. Mencegah kegagalan parsing istilah majemuk.", ACCENT_CYAN),
        ("2. Standardisasi Karakter Khusus:", "Menjaga karakter relevan teknologi rekayasa seperti '.', '-', '#', dan '+' ('C++', 'C#', 'Node.js', 'Vue.js'), sementara karakter pengganggu dibersihkan.", ACCENT_CYAN),
        ("3. In-Memory Exact Hash Lookup O(1):", "Kamus 173 alias dimuat ke dalam hash-map memori saat aplikasi booting. Proses normalisasi teks input berjalan dalam fraksi sub-milidetik (< 0.1 ms).", ACCENT_CYAN),
        ("4. Fitur Live Normalizer Preview (UI):", "Pengguna web SPA dan Mobile mendapatkan visualisasi instan badge kanonis secara real-time saat mengetik nama teknologi di formulir.", ACCENT_CYAN)
    ], top_offset=0.45)

    c_norm2 = card(s7, Inches(6.8), Inches(1.8), Inches(5.7), Inches(5.2), "Pencegahan Tabrakan Konsep (Concept Collision Boundaries)", ACCENT_EMERALD, CARD_BG, ACCENT_EMERALD)
    add_card_text(s7, c_norm2, [
        ("Tantangan Tabrakan Substring Leksikal:", "Pada NLP sederhana, kata pendek sering memicu False Positive jika berada di dalam kata lain.", ACCENT_AMBER),
        ("Solusi: Word Boundary Regex (`\\b`):", "Sistem menerapkan pembatasan batas kata ketat pada regex pemindaian teks lowongan panjang: r'(?:\\b|_)' + re.escape(alias) + r'(?:\\b|_)'", ACCENT_EMERALD),
        ("Kasus Uji Terbukti Bebas Tabrakan:", "- 'Java' TIDAK PERNAH mencocokkan 'JavaScript'\n- 'C' TIDAK PERNAH mencocokkan 'C++' atau 'C#'\n- 'SQL' TIDAK PERNAH mencocokkan 'PostgreSQL' atau 'MySQL'\n- 'REST' TIDAK PERNAH mencocokkan kata 'Restaurant' atau 'Restricted'", TEXT_WHITE),
        ("Pengujian Otomatis:", "Lulus 100% pada 6 test case di backend/tests/test_normalizer.py.", ACCENT_EMERALD)
    ], top_offset=0.45)

    add_notes(s7, """Slide 7 membedah kelas SkillNormalizer.
Normalizer ini krusial untuk mencegah fenomena Concept Collision.
Sebagai contoh, jika mahasiswa menulis 'REST/API', sistem otomatis mengubahnya menjadi 'rest api' dan memetakannya ke SKL-04 (RESTful API).
Lebih penting lagi, kami memasang boundary regex boundary \b sehingga kata 'Java' tidak akan pernah mencocokkan 'JavaScript', dan 'SQL' tidak akan memicu 'PostgreSQL'.""")

    # =========================================================================
    # SLIDE 8: MESIN EVALUASI KESENJANGAN DETERMINISTIK
    # =========================================================================
    s8 = prs.slides.add_slide(blank_layout)
    bg(s8)
    header(s8, "Mesin Analisis Kesenjangan", "GapAnalyzer Engine & Matriks Prioritas Kesenjangan", "Formula matematis baku Simple & Weighted Coverage serta penentuan tindakan remediasi", 8)

    # 2 Formula Cards on Top
    f1 = card(s8, Inches(0.8), Inches(1.8), Inches(5.7), Inches(2.2), "Formula Simple Coverage (SC)", ACCENT_CYAN, RGBColor(16, 26, 48))
    add_card_text(s8, f1, [
        ("Rumus Matematika:", "SC = ( M / N ) x 100%", ACCENT_CYAN),
        ("Keterangan Variabel:", "M = Jumlah kompetensi yang dikuasai pengguna (Level >= 2)\nN = Total kompetensi yang disyaratkan lowongan posisi target (N = 12)", TEXT_LIGHT),
        ("Karakteristik:", "Mengukur persentase kuantitas murni tanpa membedakan bobot keharusan.", TEXT_MUTED)
    ], top_offset=0.4)

    f2 = card(s8, Inches(6.8), Inches(1.8), Inches(5.7), Inches(2.2), "Formula Weighted Coverage (WC)", ACCENT_EMERALD, RGBColor(16, 26, 48))
    add_card_text(s8, f2, [
        ("Rumus Matematika:", "WC = ( SUM(w_matched) / SUM(w_required) ) x 100%", ACCENT_EMERALD),
        ("Aturan Pembobotan:", "Mandatory Skills: bobot w = 2 (8 skill x 2 = 16 poin)\nPreferred Skills: bobot w = 1 (4 skill x 1 = 4 poin) | Total Bobot = 20", TEXT_LIGHT),
        ("Karakteristik:", "Merefleksikan kesiapan sejati karena kegagalan pada keahlian wajib berdampak penalti skor 2x lebih besar.", TEXT_MUTED)
    ], top_offset=0.4)

    # Priority Decision Matrix Table at Bottom
    headers_mat = ["Status Persyaratan", "Level Pengguna", "Bukti Portofolio", "Status Evaluasi", "Tingkat Prioritas", "Aksi Terarah yang Direkomendasikan"]
    rows_mat = [
        ["Mandatory (Wajib)", "Level 0 (Belum ada)", "Tidak Ada", "Missing Gap", "HIGH (Tinggi)", "Pelajari konsep dasar segera & selesaikan modul fundamental."],
        ["Mandatory (Wajib)", "Level 1 (Konseptual)", "Tidak Ada", "Needs Verification", "HIGH (Tinggi)", "Buat mini proyek mandiri untuk naik ke level praktisi (Level 2)."],
        ["Mandatory (Wajib)", "Level >= 2 (Praktisi)", "Ada Bukti Repo", "Matched", "NONE (Selesai)", "Keahlian terverifikasi penuh dan diakui dalam cakupan."],
        ["Preferred (Diutamakan)", "Level 0 (Belum ada)", "Tidak Ada", "Missing Gap", "MEDIUM (Sedang)", "Pelajari setelah seluruh keahlian wajib terselesaikan."],
        ["Preferred (Diutamakan)", "Level >= 2 (Praktisi)", "Ada / Klaim", "Matched", "NONE (Selesai)", "Menjadi nilai tambah (competitive edge) portofolio."]
    ]
    col_w_mat = [Inches(1.8), Inches(1.6), Inches(1.4), Inches(1.6), Inches(1.5), Inches(3.83)]
    table(s8, Inches(0.8), Inches(4.2), Inches(11.73), Inches(2.7), headers_mat, rows_mat, col_w_mat)

    add_notes(s8, """Slide 8 menyajikan inti matematika platform kami:
Dua formula cakupan: Simple Coverage (proporsi jumlah) dan Weighted Coverage (proporsi berbobot di mana keahlian Mandatory bernilai w=2 dan Preferred bernilai w=1).
Tabel di bawah adalah Matriks Keputusan Prioritas yang secara otomatis mengklasifikasikan kesenjangan ke dalam status Matched, Needs Verification, atau Missing Gap, serta memberikan rekomendasi aksi terarah.""")

    # =========================================================================
    # SLIDE 9: TRANSPARANSI RUMUS & EXPLAINABILITY MODAL
    # =========================================================================
    s9 = prs.slides.add_slide(blank_layout)
    bg(s9)
    header(s9, "Transparansi Algoritma", "Modal Dekonstruksi Formula Transparan & Academic Disclaimer", "Memenuhi prinsip Explainable AI (XAI) agar pengguna dapat membedah asal-usul setiap persentase nilai", 9)

    c_x1 = card(s9, Inches(0.8), Inches(1.8), Inches(5.7), Inches(5.2), "Visualisasi Rincian Komputasi (Explainability Payload)", ACCENT_CYAN, CARD_BG, ACCENT_CYAN)
    add_card_text(s9, c_x1, [
        ("Dekomposisi Interaktif di Frontend:", "Ketika pengguna menekan tombol 'Bongkar Formula Transparan' di Tab Analisis, sistem membuka modal matematika dinamis.", ACCENT_CYAN),
        ("Substitusi Nilai Riil:", "Sistem menampilkan rumus KaTeX sekaligus substitusi angka nyata milik profil mahasiswa aktif:\n- Simple: (8 skill cocok / 12 disyaratkan) x 100% = 66.67%\n- Weighted: (14 poin tercapai / 20 poin total) x 100% = 70.00%", TEXT_WHITE),
        ("Rincian Poin Matched:", "8 Mandatory (w=2) -> 6 terpenuhi = 12 poin\n4 Preferred (w=1) -> 2 terpenuhi = 2 poin\nTotal Matched Weight = 14 / 20", ACCENT_EMERALD),
        ("Payload API Transparan:", "Endpoint /api/analysis/run menyertakan objek coverage_breakdown lengkap dengan detail perhitungan numerik.", TEXT_LIGHT)
    ], top_offset=0.45)

    c_x2 = card(s9, Inches(6.8), Inches(1.8), Inches(5.7), Inches(5.2), "Integritas Akademik & Klausul Disclaimer", ACCENT_AMBER, CARD_BG, ACCENT_AMBER)
    add_card_text(s9, c_x2, [
        ("Pencegahan False Hope:", "Banyak platform rekrutmen memberikan ilusi '90% Match = Pasti Diterima Kerja'. SkillGap Analyzer secara tegas menolak narasi menyesatkan tersebut.", ACCENT_ROSE),
        ("Academic Disclaimer Resmi:", "'Skor kesiapan (Coverage Score) semata-mata merefleksikan cakupan kompetensi yang teridentifikasi secara deterministik dan transparan berdasarkan bukti portofolio. Skor BUKAN penentu kelulusan seleksi rekrutmen dan TIDAK MENJAMIN penerimaan kerja di industri.'", TEXT_WHITE),
        ("Karakteristik Bahasa Edukatif:", "Sistem menggunakan terminologi yang memberdayakan: membedakan label 'Belum tercatat dalam profil' dengan label 'Tidak kompeten' untuk mencegah kecemasan imposter syndrome.", ACCENT_EMERALD),
        ("Klausul Tercetak:", "Disclaimer ini otomatis dicetak di bagian bawah lembar Academic Readiness Report formal.", ACCENT_CYAN)
    ], top_offset=0.45)

    add_notes(s9, """Slide 9 menjelaskan pilar Transparansi dan Explainability.
Pengguna tidak disajikan angka persentase 'ajaib'. Melalui Explainability Modal, mahasiswa dapat melihat dengan gamblang pembilang, penyebut, dan bobot dari mana nilai 70% itu berasal.
Selain itu, kami menyertakan Academic Disclaimer tegas bahwa platform ini adalah alat evaluasi kesiapan diri akademik, bukan jaminan penerimaan kerja komersial.""")

    # =========================================================================
    # SLIDE 10: INTEGRASI API EKSTERNAL 1: AUDIT REPOSITORI GITHUB
    # =========================================================================
    s10 = prs.slides.add_slide(blank_layout)
    bg(s10)
    header(s10, "Integrasi API Eksternal (1/2)", "Verifikasi Bukti Portofolio via GitHub REST API v3", "Mengubah paradigma klaim kosong menjadi portofolio terverifikasi (Verified-Evidence)", 10)

    # 3 Stat Cards on Left
    stat_badge(s10, Inches(0.8), Inches(1.8), Inches(3.65), Inches(1.5), "30% + 30% + 40%", "Formula Confidence Score", "Base (30%) + Bahasa (30%) + File (40%)", ACCENT_CYAN)
    stat_badge(s10, Inches(0.8), Inches(3.5), Inches(3.65), Inches(1.5), "Score >= 60%", "Ambang Status 'Verified'", "Otomatis diakui sebagai Verified Evidence", ACCENT_EMERALD)
    stat_badge(s10, Inches(0.8), Inches(5.2), Inches(3.65), Inches(1.5), "29 Signatures", "Pemetaan Artefak File", "Dockerfile, pytest.ini, models.py, dll", ACCENT_AMBER)

    c_gh = card(s10, Inches(4.75), Inches(1.8), Inches(7.78), Inches(4.9), "Alur Kerja Mesin Inspeksi Repositori (github_service.py)", ACCENT_CYAN, CARD_BG, ACCENT_CYAN)
    add_card_text(s10, c_gh, [
        ("1. Ekstraksi URL Repositori Fleksibel:", "Mengekstrak pasangan (owner, repo) dari berbagai format tautan: https://github.com/user/repo, repo.git, maupun sub-folder.", ACCENT_CYAN),
        ("2. Validasi Keabsahan Repositori:", "Memeriksa status publik dan eksistensi repositori via endpoint GET /repos/{owner}/{repo}. Menandai repositori privat atau tidak ditemukan.", ACCENT_CYAN),
        ("3. Audit Distribusi Bahasa Pemrograman:", "Memeriksa endpoint /languages untuk memastikan bahasa dominan repositori sesuai dengan keahlian yang diklaim (contoh: skill Python wajib memiliki porsi kode Python signifikan).", ACCENT_CYAN),
        ("4. Pemindaian Artefak File Penanda Kritis:", "Endpoint /contents memeriksa keberadaan file teknis standar industri:\n- Docker (SKL-08): Dockerfile, docker-compose.yml\n- Unit Testing (SKL-10): pytest.ini, conftest.py, tests/\n- FastAPI (SKL-02): main.py, app.py, requirements.txt\n- PostgreSQL/ORM (SKL-11): alembic/, models.py, database.py", ACCENT_EMERALD),
        ("5. Penanganan Kasus Khusus (Fork):", "Jika repositori terdeteksi merupakan hasil fork akun lain, sistem memberikan penalti keyakinan (-20%) guna mendorong mahasiswa membuat proyek orisinal.", ACCENT_AMBER)
    ], top_offset=0.45)

    add_notes(s10, """Slide 10 memaparkan inovasi verifikasi artefak portofolio menggunakan GitHub REST API v3.
Alih-alih mempercayai klaim sepihak pengguna, service github_service.py secara asinkron memeriksa keabsahan repo publik, distribusi bahasa koding, serta file kritis seperti Dockerfile atau pytest.ini.
Jika Confidence Score mencapai minimal 60%, status keahlian ditingkatkan menjadi 'Verified'.""")

    # =========================================================================
    # SLIDE 11: INTEGRASI API EKSTERNAL 2: LIVE JOBS & DEV.TO
    # =========================================================================
    s11 = prs.slides.add_slide(blank_layout)
    bg(s11)
    header(s11, "Integrasi API Eksternal (2/2)", "Pemantauan Pasar Kerja Live & Kurasi Tutorial Dev.to", "Menjaga relevansi kurikulum platform terhadap dinamika bursa kerja dan praktik terbaik global", 11)

    c_job = card(s11, Inches(0.8), Inches(1.8), Inches(5.7), Inches(5.2), "Sinkronisasi Pasar Kerja Live (Himalayas & FreeHire)", ACCENT_CYAN, CARD_BG, ACCENT_CYAN)
    add_card_text(s11, c_job, [
        ("1. Integrasi Public REST APIs:", "Menghubungkan platform ke Himalayas Remote Jobs API dan FreeHire API secara real-time tanpa ketergantungan API key berbayar.", ACCENT_CYAN),
        ("2. Deduplikasi Cerdas Berbasis URL:", "Sistem memeriksa keunikan URL sumber di tabel job_sources sebelum menyimpan data baru, mencegah redundansi dokumen lowongan.", ACCENT_CYAN),
        ("3. Ekstraksi Keahlian Otomatis:", "Teks lowongan live yang masuk dipindai oleh SkillNormalizer.extract_skills_from_text() untuk mendeteksi kemunculan keahlian kanonis secara otomatis.", ACCENT_CYAN),
        ("4. Manfaat Strategis Mahasiswa:", "Mahasiswa dapat memantau pergeseran tuntutan teknologi lowongan kerja internasional langsung dari Tab Katalog.", ACCENT_EMERALD)
    ], top_offset=0.45)

    c_devto = card(s11, Inches(6.8), Inches(1.8), Inches(5.7), Inches(5.2), "Kurasi Tutorial Komunitas Global (Dev.to REST API)", ACCENT_EMERALD, CARD_BG, ACCENT_EMERALD)
    add_card_text(s11, c_devto, [
        ("1. Kurasi Bahan Ajar Komunitas:", "Menghubungkan platform ke Dev.to API (GET /api/articles?tag={tag}) untuk menyajikan artikel teknis terpopuler dari praktisi software dunia.", ACCENT_EMERALD),
        ("2. Pemetaan Tag Otomatis (29 Skills):", "Setiap keahlian kanonis dipetakan ke tag resmi komunitas:\n- SKL-01 -> python | SKL-02 -> fastapi\n- SKL-03 -> postgres | SKL-08 -> docker\n- SKL-10 -> testing | SKL-11 -> architecture", ACCENT_EMERALD),
        ("3. Integrasi Langsung di Roadmap Mingguan:", "Pada Tab 4 (Roadmap Belajar), setiap tugas dilengkapi tombol 'Tutorial Dev.to' yang memunculkan artikel dengan durasi baca dan jumlah reaksi komunitas.", ACCENT_CYAN),
        ("4. Relevansi Materi:", "Menyediakan tutorial praktis terkini yang melengkapi dokumentasi teoritis resmi.", ACCENT_CYAN)
    ], top_offset=0.45)

    add_notes(s11, """Slide 11 mengulas dua integrasi eksternal lainnya:
Pertama, sinkronisasi lowongan bursa kerja live melalui Himalayas dan FreeHire API publik. Sistem otomatis mendeteksi skill apa saja yang sering diminta di pasar kerja internasional.
Kedua, penarikan artikel belajar langsung dari Dev.to API untuk setiap modul keahlian yang menjadi gap, sehingga mahasiswa mendapatkan referensi tutorial berkualitas.""")

    # =========================================================================
    # SLIDE 12: EKSPLORASI BASIS DATA GRAF NEO4J & CYPHER
    # =========================================================================
    s12 = prs.slides.add_slide(blank_layout)
    bg(s12)
    header(s12, "Eksplorasi Basis Data Graf", "Pemodelan Labeled Property Graph (LPG) & Kueri Cypher", "Analisis hubungan multidimensi kompetensi menggunakan basis data graf Neo4j 5.x", 12)

    stat_badge(s12, Inches(0.8), Inches(1.8), Inches(2.7), Inches(1.5), "5 Simpul (Nodes)", "LPG Model", "User, JobRole, Skill, Alias, Resource", ACCENT_PURPLE)
    stat_badge(s12, Inches(3.8), Inches(1.8), Inches(2.7), Inches(1.5), "4 Relasi (Edges)", "Relasi Berbobot", "POSSESSES, REQUIRES, HAS_*", ACCENT_CYAN)
    stat_badge(s12, Inches(6.8), Inches(1.8), Inches(2.7), Inches(1.5), "O(k) Sub-ms", "Index-Free Adjacency", "Traversal cepat tanpa multi-join SQL", ACCENT_EMERALD)
    stat_badge(s12, Inches(9.8), Inches(1.8), Inches(2.7), Inches(1.5), "14 Kueri Cypher", "Koleksi Skenario", "9 Inti + 5 Lanjutan di Tab 5 Web", ACCENT_AMBER)

    c_neo = card(s12, Inches(0.8), Inches(3.5), Inches(11.73), Inches(3.5), "Keunggulan Graph Database & Contoh Kueri Cypher Kesenjangan Wajib (Mandatory Gap)", ACCENT_CYAN, CARD_BG, ACCENT_CYAN)
    
    # Left description in card
    tb_nd = s12.shapes.add_textbox(Inches(1.0), Inches(4.0), Inches(5.4), Inches(2.8))
    tf_nd = tb_nd.text_frame
    tf_nd.word_wrap = True
    p = tf_nd.paragraphs[0]
    r = p.add_run()
    r.text = "Mengapa Basis Data Graf Neo4j?\n"
    r.font.bold = True
    r.font.size = Pt(11)
    r.font.color.rgb = ACCENT_CYAN
    
    p2 = tf_nd.add_paragraph()
    r2 = p2.add_run()
    r2.text = "Hubungan dalam domain kompetensi karir bersifat jaringan keterhubungan jamak (many-to-many networks). Pada SQL relasional, traversal multi-hop (misal: mencari bahan ajar dari kesenjangan posisi) menuntut 4 hingga 5 operasi JOIN yang mahal secara komputasional O(N log N).\n\nDengan Neo4j, setiap simpul menyimpan pointer memori fisik langsung ke simpul tetangganya (Index-Free Adjacency O(k)), memungkinkan rekomendasi jalur karir sub-milidetik (<8 ms)."
    r2.font.size = Pt(9.5)
    r2.font.color.rgb = TEXT_LIGHT

    # Right code box in card
    c_code = s12.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(6.6), Inches(4.0), Inches(5.7), Inches(2.8))
    c_code.fill.solid()
    c_code.fill.fore_color.rgb = CODE_BG
    c_code.line.color.rgb = CODE_BORDER
    tb_c = s12.shapes.add_textbox(Inches(6.75), Inches(4.1), Inches(5.4), Inches(2.6))
    tf_c = tb_c.text_frame
    tf_c.word_wrap = True
    p_c = tf_c.paragraphs[0]
    r_c = p_c.add_run()
    r_c.text = """// Kueri Deteksi Kesenjangan Keterampilan Wajib
MATCH (jr:JobRole {id: $job_role_id})-[r:REQUIRES {importance: 'Mandatory'}]->(s:Skill)
WHERE NOT EXISTS {
    MATCH (u:User {id: $user_id})-[p:POSSESSES]->(s)
    WHERE p.level >= 1
}
OPTIONAL MATCH (s)-[:HAS_RESOURCE]->(res:LearningResource)
RETURN s.canonical_name AS MissingSkill,
       r.weight AS Weight,
       res.title AS RecommendedModule,
       res.resource_url AS LearningURL
ORDER BY r.weight DESC, s.canonical_name ASC;"""
    r_c.font.size = Pt(8.5)
    r_c.font.name = "Consolas"
    r_c.font.color.rgb = ACCENT_EMERALD

    add_notes(s12, """Slide 12 menyajikan eksplorasi graf pengetahuan menggunakan Neo4j 5.x.
Domain kompetensi karir sangat alami dimodelkan sebagai graf karena memiliki relasi bercabang banyak.
Dengan model Labeled Property Graph (LPG), simpul User terhubung ke Skill lewat relasi POSSESSES, dan JobRole terhubung ke Skill lewat relasi REQUIRES.
Kami mendemonstrasikan kueri deklaratif Cypher yang mampu mendeteksi gap wajib sekaligus menautkan bahan ajar dalam satu tarikan kueri sub-milidetik.""")

    # =========================================================================
    # SLIDE 13: KORPUS DATA UJI & VALIDASI ANOTASI KAPPA
    # =========================================================================
    s13 = prs.slides.add_slide(blank_layout)
    bg(s13)
    header(s13, "Dataset Korpus & Reliabilitas Data", "Korpus Data Uji Empiris & Validasi Kesepakatan Anotator", "Penyusunan dataset ground truth yang bebas bias melalui protokol Double-Blind Annotation", 13)

    c_corp1 = card(s13, Inches(0.8), Inches(1.8), Inches(5.7), Inches(5.2), "Karakteristik Korpus Uji (test_corpus.json)", ACCENT_CYAN, CARD_BG, ACCENT_CYAN)
    add_card_text(s13, c_corp1, [
        ("1. Ukuran Sampel Terkurasi:", "15 Dokumen lowongan kerja Junior Backend Developer riil di Indonesia yang dihimpun dari 4 portal kerja (Jobstreet, Glints, Kalibrr, Tech in Asia) per Oktober 2026.", ACCENT_CYAN),
        ("2. Diversitas Sektor Industri:", "Mencakup Fintech (JD-01), Software House (JD-02), Edutech (JD-03), E-Commerce (JD-04), Logistics (JD-05), Healthtech (JD-07), IoT (JD-08), SaaS (JD-09), Media (JD-10), GovTech (JD-11), hingga Agritech (JD-15).", ACCENT_CYAN),
        ("3. Tantangan Ragam Teks (Adversarial):", "10 Dokumen standar (code-mixing bahasa Indonesia & Inggris teknis) dan 5 dokumen adversarial memuat kalimat parafrase fungsional serta negasi sintaksis.", ACCENT_AMBER),
        ("4. Ruang Keputusan Klasifikasi Biner:", "15 Dokumen lowongan x 12 Kompetensi Kanonis = 180 Titik Keputusan Klasifikasi Biner yang teranotasi ketat.", ACCENT_EMERALD)
    ], top_offset=0.45)

    c_corp2 = card(s13, Inches(6.8), Inches(1.8), Inches(5.7), Inches(5.2), "Uji Kesepakatan Penilai (Cohen's Kappa Agreement)", ACCENT_EMERALD, CARD_BG, ACCENT_EMERALD)
    add_card_text(s13, c_corp2, [
        ("Protokol Double-Blind Annotation:", "Dua penilai independen (Anotator A dan Anotator B) melakukan pelabelan biner secara terpisah terhadap seluruh 180 titik keputusan tanpa saling berkomunikasi.", ACCENT_CYAN),
        ("Tingkat Kesepakatan Teramati (Po):", "179 dari 180 keputusan identik (Po = 99.44%). Hanya 1 perbedaan interpretasi minor yang diselesaikan pada tahap rekonsiliasi.", ACCENT_CYAN),
        ("Nilai Koefisien Cohen's Kappa:", "kappa = ( Po - Pe ) / ( 1 - Pe ) = 0.9887\n(Kategori: 'Almost Perfect Agreement' / Kesepakatan Sangat Sempurna).", ACCENT_EMERALD),
        ("Signifikansi Akademis:", "Nilai kappa = 0.9887 jauh melampaui batas minimal validitas akademik (kappa >= 0.75), membuktikan bahwa data acuan ground truth memiliki reliabilitas saintifik tinggi dan bebas dari bias subjektif penulis sebelum algoritma diuji.", TEXT_WHITE)
    ], top_offset=0.45)

    add_notes(s13, """Slide 13 membuktikan keabsahan ilmiah dataset ground truth kami.
Banyak skripsi atau capstone diuji pada data buatan sendiri yang bias. Proyek kami menggunakan korpus 15 lowongan kerja riil dari berbagai sektor industri di Indonesia (180 titik keputusan).
Dataset diuji menggunakan protokol double-blind independent annotation dan menghasilkan koefisien Cohen's Kappa sebesar 0.9887, yang membuktikan data ground truth kami berkategori Almost Perfect Agreement dan bebas dari bias subjektif.""")

    # =========================================================================
    # SLIDE 14: HASIL EKSPERIMEN HEAD-TO-HEAD: BASELINE VS SEMANTIK
    # =========================================================================
    s14 = prs.slides.add_slide(blank_layout)
    bg(s14)
    header(s14, "Evaluasi Komparatif & Hasil Riset", "Hasil Eksperimen Komparatif: Baseline Aturan vs Semantik", "Uji empiris head-to-head pada korpus 15 lowongan kerja (180 titik keputusan klasifikasi)", 14)

    headers_comp = ["Metrik Kinerja Evaluasi", "Baseline Aturan (Fase 5)", "Semantic Similarity (Fase 6)", "Selisih Performa (Delta)", "Interpretasi Ilmiah"]
    rows_comp = [
        ["Micro-Precision", "98.63%", "80.85%", "-17.78%", "Baseline unggul jauh; semantik rentan False Positive."],
        ["Micro-Recall", "91.14%", "96.20%", "+5.06%", "Semantik unggul; menangkap parafrase deskriptif."],
        ["Micro-F1 Score", "94.74%", "87.86%", "-6.88%", "Keseimbangan harmonik baseline tetap superior."],
        ["Macro-Precision", "98.81%", "82.83%", "-15.98%", "Baseline sangat konsisten di seluruh kategori skill."],
        ["Macro-Recall", "89.58%", "95.56%", "+5.98%", "Peningkatan recall semantik merata di semua ranah."],
        ["Macro-F1 Score", "93.45%", "87.96%", "-5.49%", "Baseline aturan terkurasi unggul secara konsisten."],
        ["True Positives (TP)", "72 kasus", "76 kasus", "+4 keahlian", "Semantik mendeteksi 4 keahlian tambahan yang luput."],
        ["False Negatives (FN - Luput)", "7 kasus", "3 kasus", "-4 kasus", "Semantik menuntaskan 57.1% kelemahan deteksi baseline."],
        ["False Positives (FP - Salah)", "1 kasus", "18 kasus", "+17 kasus", "Semantik mengalami kebocoran konteks (semantic bleeding)."]
    ]
    col_w_comp = [Inches(2.2), Inches(1.8), Inches(2.2), Inches(1.8), Inches(3.73)]
    table(s14, Inches(0.8), Inches(1.8), Inches(11.73), Inches(4.0), headers_comp, rows_comp, col_w_comp)

    # Hypothesis Validation Box at Bottom
    c_hyp = card(s14, Inches(0.8), Inches(5.95), Inches(11.73), Inches(1.15), "Pembuktian Hipotesis Ilmiah & Rekomendasi Arsitektur Hibrida", ACCENT_CYAN, RGBColor(16, 26, 48))
    add_card_text(s14, c_hyp, [
        ("Hipotesis 1 (H1) DITERIMA:", "Pencocokan semantik (Sentence Max-P) terbukti meningkatkan Recall (+5.06%) untuk kalimat parafrase fungsional.", ACCENT_EMERALD),
        ("Hipotesis 2 (H2) DITERIMA:", "Model semantik murni menurunkan presisi (-17.78%) akibat kemiripan kata umum IT (semantic bleeding).", ACCENT_AMBER),
        ("Rekomendasi Arsitektur Hibrida:", "Gunakan Aturan Leksikal sebagai filter utama (Presisi 98.6%), dan model semantik sebagai fallback bersyarat (threshold 0.10).", ACCENT_CYAN)
    ], top_offset=0.35)

    add_notes(s14, """Slide 14 mempresentasikan hasil eksperimen komparatif head-to-head.
Baseline Aturan mencapai Micro-F1 94.74% dengan Presisi 98.63%.
Pendekatan Semantik Sentence-Level Max-P (threshold 0.10) berhasil meningkatkan Recall hingga 96.20% dan menuntaskan lebih dari 57% kasus False Negative yang luput.
Namun, terjadi trade-off penurunan Presisi menjadi 80.85% akibat kemunculan 18 False Positives.
Temuan ini membuktikan kedua hipotesis penelitian kami sekaligus memberikan justifikasi ilmiah mengapa sistem hibrida bertingkat adalah arsitektur paling kokoh.""")

    # =========================================================================
    # SLIDE 15: ANALISIS GALAT MENDALAM (ERROR ANALYSIS)
    # =========================================================================
    s15 = prs.slides.add_slide(blank_layout)
    bg(s15)
    header(s15, "Analisis Galat & Pembedahan Kasus", "Pembedahan Galat Klasifikasi (Detailed Error Analysis)", "Mengapa baseline gagal pada parafrase dan mengapa semantik gagal pada kata-kata umum?", 15)

    c_fp = card(s15, Inches(0.8), Inches(1.8), Inches(5.7), Inches(5.2), "Analisis False Positive (FP = 1 pada Baseline)", ACCENT_ROSE, CARD_BG, ACCENT_ROSE)
    add_card_text(s15, c_fp, [
        ("Kasus Dokumen:", "JD-12 (E-Learning Platform Startup)", ACCENT_ROSE),
        ("Kutipan Teks Asli:", "'Catatan: Pelamar tidak diwajibkan memahami Docker karena infrastruktur dikelola sepenuhnya oleh tim DevOps cloud.'", TEXT_WHITE),
        ("Penyebab Kegagalan Baseline:", "Metode aturan leksikal mencocokkan kata kunci 'Docker' secara harfiah tanpa memiliki pemahaman konteks negasi sintaksis kalimat ('tidak diwajibkan memahami').", ACCENT_AMBER),
        ("Dampak Numerik:", "Sistem salah memprediksi Docker sebagai syarat yang diminta, menurunkan presisi Docker menjadi 85.71%.", TEXT_MUTED),
        ("Solusi Rekayasa Lanjutan:", "Penambahan dependency parsing atau modul deteksi negasi leksikal (negation scope handler).", ACCENT_CYAN)
    ], top_offset=0.45)

    c_fn = card(s15, Inches(6.8), Inches(1.8), Inches(5.7), Inches(5.2), "Analisis False Negative (FN = 7 pada Baseline)", ACCENT_EMERALD, CARD_BG, ACCENT_EMERALD)
    add_card_text(s15, c_fn, [
        ("Kelemahan Inheren Aturan Kamus:", "Baseline gagal ketika perusahaan mendeskripsikan kompetensi secara fungsional tanpa menyebutkan nama merek/alat:", ACCENT_AMBER),
        ("Kasus 1: Parafrase Redis (JD-14):", "Teks: 'Memahami penyimpanan sementara pada RAM server berkecepatan tinggi...' -> Luput di baseline, BERHASIL ditangkap Semantik (cos = 0.189).", ACCENT_EMERALD),
        ("Kasus 2: Parafrase REST API (JD-11):", "Teks: 'Mampu merancang antarmuka pertukaran data JSON via HTTP...' -> Luput di baseline, BERHASIL ditangkap Semantik (cos = 0.235).", ACCENT_EMERALD),
        ("Kasus 3: Parafrase Unit Testing (JD-15):", "Teks: 'Otomasi pengujian software agar sistem irigasi pintar berjalan stabil...' -> Luput di baseline, BERHASIL ditangkap Semantik (cos = 0.192).", ACCENT_EMERALD),
        ("Insight Saintifik:", "Sentence-Level Max-P terbukti efektif mengatasi vector dilution pada kalimat panjang.", TEXT_WHITE)
    ], top_offset=0.45)

    add_notes(s15, """Slide 15 membedah anatomi kesalahan sistem secara transparan:
Kasus False Positive pada JD-12 membuktikan kelemahan aturan kata kunci yang 'buta' terhadap negasi sintaksis ('tidak diwajibkan memahami Docker').
Sebaliknya, kasus False Negative pada JD-11, JD-14, dan JD-15 membuktikan kelemahan aturan terhadap kalimat parafrase fungsional tanpa nama merek.
Pembedahan ini menunjukkan secara jujur batasan sistem dan membuktikan pemahaman mendalam kami terhadap perilaku algoritma NLP.""")

    # =========================================================================
    # SLIDE 16: TATA KELOLA PRIVASI (UU PDP) & KEAMANAN SANDI
    # =========================================================================
    s16 = prs.slides.add_slide(blank_layout)
    bg(s16)
    header(s16, "Keamanan & Privasi Data", "Tata Kelola Privasi Data (UU PDP No. 27/2022) & Keamanan Kriptografi", "Penerapan standar OWASP/NIST dan kepatuhan hukum hak privasi digital pengguna", 16)

    c_sec1 = card(s16, Inches(0.8), Inches(1.8), Inches(5.7), Inches(5.2), "Kriptografi Sandi Baku & Minimalisasi Data", ACCENT_CYAN, CARD_BG, ACCENT_CYAN)
    add_card_text(s16, c_sec1, [
        ("1. Hashing PBKDF2-HMAC-SHA256:", "Kredensial pengguna di-hash menggunakan algoritma PBKDF2 dengan 100.000 iterasi dan garam kriptografis acak 16-byte (secrets.token_hex(16)).", ACCENT_CYAN),
        ("2. Keunggulan Zero-Dependency:", "Menggunakan pustaka standar Python (hashlib) murni tanpa modul kompilasi biner C eksternal (seperti bcrypt) yang rentan rusak di lintas OS.", ACCENT_CYAN),
        ("3. Proteksi Timing Attack:", "Verifikasi kata sandi menggunakan secrets.compare_digest untuk menangkal serangan pengukuran waktu konstan.", ACCENT_CYAN),
        ("4. Standar Autentikasi JWT HS256:", "OAuth2 Password Bearer menerbitkan token JWT dengan masa berlaku 24 jam lengkap dengan claims issuer, audience, dan exp.", ACCENT_CYAN),
        ("5. Prinsip Minimalisasi Data:", "Sistem TIDAK PERNAH meminta atau mengunggah berkas CV/Resume lengkap milik pengguna, menjaga privasi data sensitif mahasiswa.", ACCENT_EMERALD)
    ], top_offset=0.45)

    c_sec2 = card(s16, Inches(6.8), Inches(1.8), Inches(5.7), Inches(5.2), "Hak untuk Dihapus (Right to be Forgotten - UU PDP)", ACCENT_EMERALD, CARD_BG, ACCENT_EMERALD)
    add_card_text(s16, c_sec2, [
        ("Landasan Hukum Regulasi:", "Memenuhi amanat Pasal 8 & 43 UU No. 27 Tahun 2022 tentang Pelindungan Data Pribadi (UU PDP) serta GDPR Pasal 17.", ACCENT_AMBER),
        ("Implementasi Teknis (DELETE /api/auth/me):", "Pengguna berhak menghapus akunnya kapan saja secara permanen melalui satu klik tombol di pengaturan akun.", ACCENT_AMBER),
        ("Penghapusan Kaskade Atomik (Hard-Delete):", "Berkat konfigurasi relasional cascade='all, delete-orphan' pada SQLAlchemy, penghapusan akun otomatis menghapus permanen:\n- Data portofolio keahlian di user_skills\n- Riwayat komputasi di analysis_runs & analysis_results\n- Rencana belajar di learning_plans & plan_items", TEXT_WHITE),
        ("Verifikasi Pengujian:", "Teruji 100% pada skenario test_right_to_be_forgotten di test suite.", ACCENT_EMERALD)
    ], top_offset=0.45)

    add_notes(s16, """Slide 16 memaparkan pilar kepatuhan hukum dan tata kelola keamanan informasi:
1. Enkripsi sandi PBKDF2-HMAC-SHA256 dengan 100.000 putaran iterasi dan salt 16-byte sesuai pedoman NIST SP 800-132.
2. Otentikasi berbasis token JWT standar OAuth2.
3. Hak penghapusan permanen (Right to be Forgotten) sesuai UU PDP No. 27 Tahun 2022 Pasal 8 dan 43 melalui cascading deletion menyeluruh lintas 12 tabel.""")

    # =========================================================================
    # SLIDE 17: ANTARMUKA WEB SPA & LAPORAN AKADEMIK SIAP CETAK
    # =========================================================================
    s17 = prs.slides.add_slide(blank_layout)
    bg(s17)
    header(s17, "Antarmuka Pengguna (Web SPA)", "Antarmuka Web SPA Responsif & Laporan Kesiapan Akademik", "Pengalaman pengguna yang cepat, tanpa kompilasi berat, dan menghasilkan laporan cetak formal", 17)

    c_ui1 = card(s17, Inches(0.8), Inches(1.8), Inches(5.7), Inches(5.2), "Arsitektur Web Single Page Application (SPA)", ACCENT_CYAN, CARD_BG, ACCENT_CYAN)
    add_card_text(s17, c_ui1, [
        ("Teknologi Ringan & Cepat:", "Dibangun menggunakan Vanilla JavaScript ES6+ murni dan utility styling Tailwind CSS tanpa dependensi bundler atau framework kompilasi yang rumit.", ACCENT_CYAN),
        ("Struktur 5 Tab Fungsional:", "1. Tab Profil: Manajemen keahlian, live normalizer, audit GitHub repo.\n2. Tab Acuan: Katalog posisi, filter bobot, pantau lowongan live API.\n3. Tab Analisis: Kartu skor Simple & Weighted, explainability breakdown.\n4. Tab Roadmap: Timeline remedial 4 minggu, checklist progres, tutorial Dev.to.\n5. Tab Neo4j: Penjelajah kueri Cypher interaktif, pratinjau tabel hasil.", TEXT_WHITE),
        ("Responsivitas Lintas Perangkat:", "Mendukung tampilan optimal di Desktop, Tablet, dan Mobile dengan focus ring navigasi keyboard ramah aksesibilitas WCAG 2.1 Level AA.", ACCENT_EMERALD)
    ], top_offset=0.45)

    c_ui2 = card(s17, Inches(6.8), Inches(1.8), Inches(5.7), Inches(5.2), "Academic Readiness Report (@media print)", ACCENT_EMERALD, CARD_BG, ACCENT_EMERALD)
    add_card_text(s17, c_ui2, [
        ("Kebutuhan Khusus Perguruan Tinggi:", "Dosen pembimbing, penguji, dan asesor kampus memerlukan dokumen cetak fisik formal untuk portofolio kemajuan mahasiswa.", ACCENT_AMBER),
        ("Stylesheet Cetak Khusus (@media print):", "Menekan tombol 'Cetak Laporan Akademik' otomatis menghilangkan elemen web (navbar, tombol aksi, filter modal).", ACCENT_AMBER),
        ("Struktur Tata Letak Formal A4:", "- Kop resmi dokumen Capstone & identitas mahasiswa (Nama, NIM, Jurusan)\n- Ringkasan eksekutif skor Simple & Weighted Coverage\n- Tabel inventarisasi kompetensi lengkap beserta status verifikasi bukti GitHub\n- Rincian rencana aksi remediasi 4 minggu", TEXT_WHITE),
        ("Kolom Tanda Tangan Ganda Legal:", "Menyediakan lembar pengesahan tanda tangan ganda untuk Mahasiswa Yang Dinilai dan Dosen Pembimbing / Kaprodi.", ACCENT_CYAN)
    ], top_offset=0.45)

    add_notes(s17, """Slide 17 mendemonstrasikan antarmuka web SPA dan fitur Academic Readiness Report.
Aplikasi web kami sangat ringan karena menggunakan Vanilla JS dan Tailwind CSS, terbagi ke dalam 5 tab fungsional.
Keunggulan unik yang kami hadirkan adalah fitur cetak resmi (@media print) yang memformat halaman menjadi dokumen formal A4 lengkap dengan kop surat, tabel audit kompetensi, dan kolom tanda tangan dosen pembimbing.""")

    # =========================================================================
    # SLIDE 18: APLIKASI MOBILE MULTI-PLATFORM (EXPO SDK 58)
    # =========================================================================
    s18 = prs.slides.add_slide(blank_layout)
    bg(s18)
    header(s18, "Antarmuka Pengguna (Mobile)", "Aplikasi Mobile Multi-Platform (React Native / Expo SDK 58)", "Akses analisis kesenjangan dan peta jalan karir dalam genggaman mahasiswa di Android & iOS", 18)

    stat_badge(s18, Inches(0.8), Inches(1.8), Inches(2.7), Inches(1.5), "Expo SDK 58", "Framework Modern", "React Native 0.88 & React 19", ACCENT_CYAN)
    stat_badge(s18, Inches(3.8), Inches(1.8), Inches(2.7), Inches(1.5), "4 Tab Layar", "Struktur Navigasi", "Profil, Acuan, Analisis, Roadmap", ACCENT_EMERALD)
    stat_badge(s18, Inches(6.8), Inches(1.8), Inches(2.7), Inches(1.5), "Cockpit Dial", "Visualisasi Analisis", "Gauge Score Dial Interaktif", ACCENT_AMBER)
    stat_badge(s18, Inches(9.8), Inches(1.8), Inches(2.7), Inches(1.5), "Dynamic Host", "Pengujian Instan", "Switch IP Laptop/Emulator/Live", ACCENT_PURPLE)

    c_mob = card(s18, Inches(0.8), Inches(3.5), Inches(11.73), Inches(3.5), "Fitur Unggulan Arsitektur Aplikasi Mobile (mobile/)", ACCENT_CYAN, CARD_BG, ACCENT_CYAN)
    add_card_text(s18, c_mob, [
        ("1. Layar Analisis Kesenjangan (AnalysisScreen):", "Menampilkan visualisasi Cockpit Gauge Dial persentase cakupan, perbandingan side-by-side standar posisi vs kemampuan pengguna, serta tombol aksi cepat '+ Tambah ke Rencana Belajar'.", ACCENT_CYAN),
        ("2. Layar Profil Keterampilan (ProfileScreen):", "Menyediakan 12 Quick Selection Chips teknologi backend, pemilih level kemahiran (1-4), kolom bukti repositori, dan live normalizer feedback.", ACCENT_CYAN),
        ("3. Layar Roadmap Belajar (RoadmapScreen):", "Menyajikan pelacak progres kurikulum mingguan bertahap yang dapat diubah statusnya (Belum Mulai, Berjalan, Selesai) lengkap dengan tautan dokumentasi.", ACCENT_EMERALD),
        ("4. Modal Konfigurasi Host Dinamis (HostModal.js):", "Memungkinkan penguji atau dosen mengubah alamat IP server backend secara instan langsung dari aplikasi (preset: Wi-Fi Laptop HP fisik, Emulator 10.0.2.2:8000, atau Localhost) tanpa kompilasi ulang.", ACCENT_AMBER),
        ("5. In-App Error Boundary Terintegrasi:", "Menangani kesalahan jaringan atau render komponen secara elegan tanpa memunculkan layar crash biru Expo Go.", TEXT_WHITE)
    ], top_offset=0.45)

    add_notes(s18, """Slide 18 mempresentasikan implementasi aplikasi mobile berbasis React Native dan Expo SDK 58.
Aplikasi mobile ini siap dijalankan secara instan di smartphone Android atau iPhone penguji via Expo Go.
Aplikasi memiliki 4 layar navigasi tab yang konsisten dengan web, dilengkapi cockpit gauge dial, serta fitur HostModal yang memudahkan pengujian koneksi ke alamat IP laptop tanpa perlu rebuild kode.""")

    # =========================================================================
    # SLIDE 19: HASIL PENGUJIAN OTOMATIS & DEPLOYMENT
    # =========================================================================
    s19 = prs.slides.add_slide(blank_layout)
    bg(s19)
    header(s19, "Penjaminan Kualitas (QA) & Rilis", "Hasil Pengujian Otomatis (PyTest) & Kontainerisasi Docker", "Verifikasi stabilitas perangkat lunak melalui pengujian komprehensif 100% kelulusan", 19)

    headers_qa = ["Berkas Pengujian PyTest", "Modul yang Diuji", "Jml Test", "Status Eksekusi", "Cakupan Skenario"]
    rows_qa = [
        ["test_api_integrations.py", "Integrasi GitHub v3, Live Jobs, Dev.to", "5 Tests", "PASSED (100%)", "Regex owner/repo, audit status, live API sync"],
        ["test_api_workflow.py", "Alur Kerja End-to-End API FastAPI", "5 Tests", "PASSED (100%)", "Katalog, normalizer, profile CRUD, analysis run"],
        ["test_fase7_scenarios.py", "Keamanan, Privasi & Explainability", "7 Tests", "PASSED (100%)", "PBKDF2 hash, Right to be Forgotten, sanitasi injeksi"],
        ["test_gap_analyzer.py", "Kalkulasi Matematis Engine Coverage", "2 Tests", "PASSED (100%)", "Simple & Weighted coverage, division by zero, prioritas"],
        ["test_minggu1_scenarios.py", "JWT Auth, Kredensial, Multi-Peran", "11 Tests", "PASSED (100%)", "OAuth2 Bearer token, tampered token, 3 katalog peran"],
        ["test_neo4j_queries.py", "Kueri Cypher Neo4j & Skrip Export", "3 Tests", "PASSED (100%)", "Cypher syntax, nodes/edges data, export attachment"],
        ["test_normalizer.py", "Normalisasi Leksikal & Word Boundary", "6 Tests", "PASSED (100%)", "Slash handling, concept collision guards, alias lookup"],
        ["test_semantic_matcher.py", "Pencocokan Semantik TF-IDF Max-P", "2 Tests", "PASSED (100%)", "Explicit recognition & functional paraphrase tests"]
    ]
    col_w_qa = [Inches(2.5), Inches(3.2), Inches(1.1), Inches(1.7), Inches(3.23)]
    table(s19, Inches(0.8), Inches(1.8), Inches(11.73), Inches(3.8), headers_qa, rows_qa, col_w_qa)

    # 3 Summary Badges at Bottom
    stat_badge(s19, Inches(0.8), Inches(5.8), Inches(3.65), Inches(1.2), "41 / 41 Tests", "Tingkat Kelulusan", "100% Passed (0 Gagal) dalam 18.9s", ACCENT_EMERALD)
    stat_badge(s19, Inches(4.84), Inches(5.8), Inches(3.65), Inches(1.2), "Multi-Stage Docker", "Kontainerisasi", "Python 3.11-slim Builder & Nginx Alpine", ACCENT_CYAN)
    stat_badge(s19, Inches(8.88), Inches(5.8), Inches(3.65), Inches(1.2), "Production-Ready", "Status Rilis", "FastAPI + Uvicorn + SQLite/Postgres Ready", ACCENT_PURPLE)

    add_notes(s19, """Slide 19 memaparkan hasil pengujian otomatis perangkat lunak (QA).
Seluruh 41 unit dan integration test yang tersebar di 8 file pengujian PyTest berhasil lulus 100% tanpa kegagalan.
Pengujian memvalidasi seluruh fungsionalitas kritis: otentikasi JWT, hashing sandi, pemenuhan UU PDP, logika matematika gap, dan integrasi API eksternal.
Sistem juga telah dikontainerisasi menggunakan multi-stage Dockerfile dan docker-compose siap produksi.""")

    # =========================================================================
    # SLIDE 20: KESIMPULAN CAPSTONE & RENCANA MASA DEPAN
    # =========================================================================
    s20 = prs.slides.add_slide(blank_layout)
    bg(s20)
    header(s20, "Kesimpulan & Rencana Lanjutan", "Kesimpulan Capstone, Kontribusi Ilmiah & Future Work", "Rangkuman capaian rekayasa sistem dan peta jalan pengembangan platform ke depan", 20)

    c_con1 = card(s20, Inches(0.8), Inches(1.8), Inches(5.7), Inches(5.2), "Kesimpulan Capstone & Kontribusi Ilmiah", ACCENT_EMERALD, CARD_BG, ACCENT_EMERALD)
    add_card_text(s20, c_con1, [
        ("1. Solusi Konkret Asimetri Informasi:", "SkillGap Analyzer sukses membuktikan bahwa sistem evaluasi deterministik berbasis bukti mampu memetakan kesenjangan kompetensi lulusan IT secara objektif, presisi (98.63%), dan transparan.", ACCENT_EMERALD),
        ("2. Kontribusi Ontologi IT Indonesia:", "Penyusunan taksonomi master 29 keterampilan kanonis dan 173 alias yang disesuaikan dengan fenomena code-mixing pasar kerja teknologi di Indonesia.", ACCENT_CYAN),
        ("3. Kontribusi Dataset Teranotasi:", "Kurasi korpus empiris 15 lowongan kerja riil (180 titik keputusan) dengan tingkat kesepakatan penilai Cohen's Kappa 0.9887.", ACCENT_CYAN),
        ("4. Bukti Empiris Trade-off NLP:", "Memberikan temuan ilmiah bahwa Sentence-Level Max-P meningkatkan recall (+5.06%) namun menurunkan presisi (-17.78%), membuktikan keunggulan arsitektur hibrida bertingkat.", ACCENT_CYAN)
    ], top_offset=0.45)

    c_con2 = card(s20, Inches(6.8), Inches(1.8), Inches(5.7), Inches(5.2), "Rencana Pengembangan Masa Depan (Future Work)", ACCENT_CYAN, CARD_BG, ACCENT_CYAN)
    add_card_text(s20, c_con2, [
        ("1. Parser Dokumen CV/Resume Otomatis (PDF):", "Mengintegrasikan pustaka ekstraksi dokumen (PyMuPDF) yang langsung memetakan teks CV mahasiswa ke 29 keahlian kanonis dalam 1-klik.", ACCENT_CYAN),
        ("2. Hybrid AI Narator Terpagar (Guardrailed LLM):", "Mempertahankan kalkulasi skor pada GapAnalyzer deterministik, namun menggunakan LLM (Claude/Gemini) HANYA untuk menyusun narasi feedback personal tanpa halusinasi numerik.", ACCENT_CYAN),
        ("3. Arsitektur Cloud Skala Tinggi:", "Migrasi database ke PostgreSQL 16 terkelola (Supabase/RDS) dan antrean tugas asinkron Redis + Celery untuk sinkronisasi lowongan berkala.", ACCENT_AMBER),
        ("4. Dasbor Career Center Institusi:", "Menambahkan panel khusus pimpinan kampus/kaprodi untuk memantau agregat kesiapan karir angkatan mahasiswa dan evaluasi kurikulum.", ACCENT_PURPLE)
    ], top_offset=0.45)

    add_notes(s20, """Slide 20 menutup presentasi dengan kesimpulan capaian Capstone Project kami dan rencana pengembangan ke depan:
Proyek ini membuktikan bahwa pendekatan deterministik berbasis bukti mampu menyelesaikan masalah asimetri kompetensi lulusan IT secara presisi dan transparan.
Ke depan, platform ini dapat ditingkatkan dengan resume PDF parser, narasi feedback LLM terpagar ontologi, serta dasbor agregat institusi perguruan tinggi.
Terima kasih atas perhatian Bapak/Ibu Dewan Penguji. Kami membuka sesi tanya jawab dan demonstrasi sistem.""")

    # Save presentation
    output_path = "PRESENTASI_CAPSTONE_PROJECT_SKILLGAP_ANALYZER.pptx"
    prs.save(output_path)
    print(f"Presentation generated successfully: {output_path} (20 Slides)")

if __name__ == "__main__":
    build_capstone_presentation()
