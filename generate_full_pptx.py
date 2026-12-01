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

    # Theme Palette: Modern Dark Slate & Deep Navy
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

    def bg(slide):
        s = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height)
        s.fill.solid()
        s.fill.fore_color.rgb = BG_COLOR
        s.line.fill.background()
        return s

    def header(slide, badge, title, subtitle=None, num=None):
        # Badge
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
        tb = slide.shapes.add_textbox(Inches(0.8), Inches(0.72), Inches(10.5), Inches(0.8))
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

    def code_box(slide, left, top, width, height, code_text):
        c = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, left, top, width, height)
        c.fill.solid()
        c.fill.fore_color.rgb = CODE_BG
        c.line.color.rgb = CODE_BORDER
        c.line.width = Pt(1)

        tb = slide.shapes.add_textbox(left + Inches(0.18), top + Inches(0.12), width - Inches(0.36), height - Inches(0.24))
        tf = tb.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0

        lines = code_text.strip().split("\n")
        for i, line in enumerate(lines):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            p.space_after = Pt(1.5)
            r = p.add_run()
            r.text = line
            r.font.name = "Consolas"
            r.font.size = Pt(8.5)
            
            trimmed = line.strip()
            if trimmed.startswith("//"):
                r.font.color.rgb = RGBColor(100, 116, 139)
            elif any(trimmed.startswith(kw) for kw in ["MATCH", "WHERE", "RETURN", "WITH", "OPTIONAL", "MERGE", "SET", "ORDER", "CREATE", "SHOW", "DETACH"]):
                r.font.color.rgb = ACCENT_EMERALD
                r.font.bold = True
            elif "r.weight" in trimmed or "p.level" in trimmed or "p.evidence_url" in trimmed:
                r.font.color.rgb = ACCENT_AMBER
            else:
                r.font.color.rgb = TEXT_LIGHT

    def table(slide, left, top, width, height, headers, rows, col_widths=None):
        num_rows = len(rows) + 1
        num_cols = len(headers)
        tbl_shape = slide.shapes.add_table(num_rows, num_cols, left, top, width, height)
        tbl = tbl_shape.table

        if col_widths and len(col_widths) == num_cols:
            for j, w in enumerate(col_widths):
                tbl.columns[j].width = w

        # Header Row
        for j, h in enumerate(headers):
            cell = tbl.cell(0, j)
            cell.fill.solid()
            cell.fill.fore_color.rgb = RGBColor(30, 48, 85)
            tf = cell.text_frame
            tf.word_wrap = True
            p = tf.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT
            r = p.add_run()
            r.text = str(h)
            r.font.bold = True
            r.font.size = Pt(9.5)
            r.font.color.rgb = ACCENT_CYAN
            r.font.name = "Segoe UI"

        # Data Rows
        for i, row in enumerate(rows):
            row_bg = RGBColor(18, 28, 52) if i % 2 == 0 else RGBColor(23, 37, 65)
            for j, val in enumerate(row):
                cell = tbl.cell(i + 1, j)
                cell.fill.solid()
                cell.fill.fore_color.rgb = row_bg
                tf = cell.text_frame
                tf.word_wrap = True
                p = tf.paragraphs[0]
                p.alignment = PP_ALIGN.LEFT
                r = p.add_run()
                r.text = str(val)
                r.font.size = Pt(8.5)
                r.font.color.rgb = TEXT_LIGHT
                r.font.name = "Segoe UI"

    def bullet_card(slide, left, top, width, height, title, items, border_color=CARD_BORDER, title_color=ACCENT_CYAN):
        card(slide, left, top, width, height, title=title, border_color=border_color, title_color=title_color)
        tb = slide.shapes.add_textbox(left + Inches(0.2), top + Inches(0.48), width - Inches(0.4), height - Inches(0.55))
        tf = tb.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0

        for i, it in enumerate(items):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            p.space_after = Pt(4)
            p.level = 0
            
            # Check if bold prefix
            if ":" in it and not it.startswith("http"):
                parts = it.split(":", 1)
                r1 = p.add_run()
                r1.text = parts[0] + ":"
                r1.font.bold = True
                r1.font.size = Pt(9.5)
                r1.font.color.rgb = TEXT_WHITE
                r1.font.name = "Segoe UI"

                r2 = p.add_run()
                r2.text = parts[1]
                r2.font.size = Pt(9)
                r2.font.color.rgb = TEXT_LIGHT
                r2.font.name = "Segoe UI"
            else:
                r = p.add_run()
                r.text = it
                r.font.size = Pt(9)
                r.font.color.rgb = TEXT_LIGHT
                r.font.name = "Segoe UI"

    def notes(slide, text):
        slide.notes_slide.notes_text_frame.text = text.strip()

    print("Helper functions initialized. Generating slides...")

    # ==========================================
    # SLIDE 1: JUDUL & IDENTITAS PRESENTASI
    # ==========================================
    s1 = prs.slides.add_slide(blank_layout)
    bg(s1)
    
    # Hero Badge
    hb = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(1.5), Inches(1.1), Inches(5.2), Inches(0.4))
    hb.fill.solid()
    hb.fill.fore_color.rgb = RGBColor(20, 30, 55)
    hb.line.color.rgb = ACCENT_CYAN
    tf = hb.text_frame
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = "PROYEK BASIS DATA GRAF (GRAPH DATABASE) - NEO4J 5.X"
    r.font.bold = True
    r.font.size = Pt(11)
    r.font.color.rgb = ACCENT_CYAN
    r.font.name = "Segoe UI"

    # Title
    tb = s1.shapes.add_textbox(Inches(1.5), Inches(1.7), Inches(10.3), Inches(2.3))
    tf = tb.text_frame
    tf.word_wrap = True
    p1 = tf.paragraphs[0]
    r1 = p1.add_run()
    r1.text = "Analisis Kesenjangan Keterampilan (Skill Gap)\nMenggunakan Basis Data Graf Neo4j"
    r1.font.size = Pt(32)
    r1.font.bold = True
    r1.font.color.rgb = TEXT_WHITE
    r1.font.name = "Segoe UI"

    p2 = tf.add_paragraph()
    p2.space_before = Pt(12)
    r2 = p2.add_run()
    r2.text = "Pemodelan Labeled Property Graph (LPG), Traversal Multi-Hop O(k), dan Bedah Kueri Cypher Deterministik"
    r2.font.size = Pt(15)
    r2.font.color.rgb = ACCENT_CYAN
    r2.font.name = "Segoe UI"

    # 3 Pillars Cards
    c_data = [
        ("Labeled Property Graph (LPG)", "Ontologi 5 Simpul (User, JobRole, Skill, SkillAlias, Resource)\n4 Relasi Berbobot (POSSESSES, REQUIRES, HAS_RESOURCE, HAS_ALIAS)", ACCENT_PURPLE),
        ("Index-Free Adjacency O(k)", "Kecepatan traversal sub-milidetik (<8 ms)\nBebas dari penalti multi-join O(N log N) basis data relasional", ACCENT_EMERALD),
        ("Kueri Cypher Deterministik", "9 Kueri Inti & 5 Kueri Lanjutan di Backend\nGap Wajib, Irisan Bukti GitHub, Jaccard & Dual-Coverage", ACCENT_AMBER)
    ]
    for i, (ctitle, cdesc, ccolor) in enumerate(c_data):
        cx = Inches(1.5) + i * Inches(3.55)
        cshape = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, cx, Inches(4.3), Inches(3.3), Inches(1.85))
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

    # Footer
    tb_foot = s1.shapes.add_textbox(Inches(1.5), Inches(6.45), Inches(10.3), Inches(0.5))
    p_f = tb_foot.text_frame.paragraphs[0]
    r_f = p_f.add_run()
    r_f.text = "Studi Kasus: Platform SkillGap Analyzer  |  Presenter: Tim Pengembang  |  Edisi Sidang Akademik & Dokumentasi Resmi"
    r_f.font.size = Pt(11)
    r_f.font.color.rgb = TEXT_MUTED
    r_f.font.name = "Segoe UI"

    notes(s1, """Selamat pagi/siang Bapak/Ibu Dosen penguji dan rekan-rekan mahasiswa.
Pada kesempatan kali ini, kami mempresentasikan penerapan teknologi Basis Data Graf—khususnya Neo4j dengan bahasa kueri deklaratif Cypher—dalam platform 'SkillGap Analyzer'.
Sebelum membedah sintaks kueri, kami akan memaparkan latar belakang masalah asimetri kompetensi kurikulum vs industri, mengapa pemodelan relasional SQL gagal menyelesaikannya secara efisien, serta bagaimana arsitektur Labeled Property Graph (LPG) dan Index-Free Adjacency O(k) Neo4j menjadi solusi yang paling tepat, elegan, dan terukur.""")

    # ==========================================
    # SLIDE 2: LATAR BELAKANG MASALAH
    # ==========================================
    s2 = prs.slides.add_slide(blank_layout)
    bg(s2)
    header(s2, "Bagian 1: Latar Belakang & Urgensi", "Jurang Asimetri Kurikulum vs Kebutuhan Industri IT", "Tantangan nyata mahasiswa informatika saat bertransisi ke dunia kerja profesional", 2)

    bullet_card(s2, Inches(0.8), Inches(1.65), Inches(5.7), Inches(5.2), "4 Masalah Pokok (Pain Points)", [
        "1. Asimetri Informasi Kurikulum vs Industri: Kampus mengajarkan mata kuliah umum konseptual ('Basis Data', 'PBO', 'Jaringan'), sedangkan industri menuntut keahlian spesifik konkret ('PostgreSQL Indexing', 'FastAPI Async', 'Docker', 'RESTful API').",
        "2. Bias Klaim Resume (Self-Assessment Bias): CV pelamar kerja sering diisi tumpukan kata kunci tanpa verifikasi dan tanpa bukti artefak koding konkret.",
        "3. Algoritma ATS Komersial yang 'Black-Box': Platform perekrutan komersial dominan menggunakan model AI generatif yang rentan halusinasi dan formulasinya tidak transparan/tidak dapat diaudit.",
        "4. Kebingungan Menentukan Prioritas Belajar: Mahasiswa bingung membedakan mana syarat wajib mutlak (Mandatory) vs nilai tambah (Preferred), serta materi remedial apa yang harus dipelajari lebih dulu."
    ], border_color=ACCENT_ROSE, title_color=ACCENT_ROSE)

    bullet_card(s2, Inches(6.8), Inches(1.65), Inches(5.7), Inches(5.2), "Persona Target & Studi Kasus", [
        "Profil Persona: 'Rian' (Mahasiswa Informatika Semester 7).",
        "Target Karir: Junior Backend Developer di industri teknologi.",
        "Kondisi Portofolio Awal: Memiliki pemahaman sintaks dasar Python, FastAPI sederhana, dan akun GitHub pribadi.",
        "Kendala Utama: Tidak mengetahui secara objektif kekurangan teknisnya terhadap standar posisi Junior Backend Developer.",
        "Kebutuhan Mendesak: Evaluasi kompetensi deterministik berbasis bukti (evidence-backed) yang transparan, lengkap dengan rekomendasi bahan ajar terkurasi.",
        "Prinsip Anti-Black-Box: Sistem menolak skor persentase acak; setiap angka kecocokan harus dapat dibuktikan hingga ke simpul graf dan repositori kode riil."
    ], border_color=ACCENT_CYAN, title_color=ACCENT_CYAN)

    notes(s2, """Mari kita tinjau latar belakang masalahnya. Di dunia nyata, hampir seluruh mahasiswa tingkat akhir rumpun informatika menghadapi masalah 'jurang asimetri informasi'.
Di kampus, kita diajarkan konsep teoritis seperti Basis Data atau PBO. Namun ketika membuka lowongan Junior Backend Developer, syaratnya sangat spesifik: FastAPI, PostgreSQL Indexing, Docker, JWT Auth, dan RESTful API.
Masalah diperparah karena platform pencocokan kerja komersial sering menggunakan AI black-box yang tidak transparan formulanya dan rentan halusinasi. Pelamar juga sering sekadar mengklaim keyword di CV tanpa bukti portofolio.
Melalui persona 'Rian', SkillGap Analyzer hadir memberikan evaluasi deterministik berbasis bukti portofolio GitHub nyata.""")

    # ==========================================
    # SLIDE 3: MENGAPA HARUS GRAF (THE WHY GRAPH BRIDGE)
    # ==========================================
    s3 = prs.slides.add_slide(blank_layout)
    bg(s3)
    header(s3, "Bagian 1: Landasan Arsitektural", "Solusi Proyek & Mengapa Harus Basis Data Graf (Neo4j)", "Komparasi ilmiah paradigma Labeled Property Graph vs Basis Data Relasional SQL", 3)

    bullet_card(s3, Inches(0.8), Inches(1.65), Inches(5.7), Inches(5.2), "Keterbatasan Fatal Basis Data Relasional (SQL)", [
        "Hubungan Kompleks N:M:N: Mahasiswa memiliki banyak skill, posisi membutuhkan banyak skill dengan bobot berbeda, skill terhubung ke banyak bahan ajar.",
        "'Relational Tax' (Pajak Relasi): Untuk menelusuri dari mahasiswa ke materi remedial, SQL terpaksa melakukan 5 hingga 6 operasi JOIN tabel asosiatif (junction tables).",
        "Kompleksitas Anjlok O(N log N): Setiap operasi JOIN mengharuskan mesin database memindai indeks B-Tree. Semakin besar data, performa menurun secara eksponensial.",
        "Relasi Bukan Entitas Nyata: Dalam SQL, foreign key tidak dapat menyimpan atribut langsung (bobot, level, link GitHub) tanpa membuat tabel perantara baru."
    ], border_color=ACCENT_ROSE, title_color=ACCENT_ROSE)

    bullet_card(s3, Inches(6.8), Inches(1.65), Inches(5.7), Inches(5.2), "Keunggulan Hakiki Basis Data Graf (Neo4j)", [
        "Relasi Sebagai First-Class Citizen: Sisi (Relationship/Edge) memiliki identitas dan dapat menyimpan kumpulan atribut kunci-nilai secara langsung (importance, weight, evidence_url).",
        "Index-Free Adjacency (IFA): Setiap simpul menyimpan pointer memori fisik langsung ke simpul tetangganya. Traversal tidak membutuhkan pencarian indeks global.",
        "Kompleksitas Traversal O(k): Waktu traversal konstan hanya bergantung pada derajat simpul lokal (k), bukan total jutaan data di database (N). Eksekusi sub-milidetik (<8 ms)!",
        "Kueri Cypher Sangat Deklaratif: Menulis kueri seperti menggambar diagram visual: (User)-[:POSSESSES]->(Skill)<-[:REQUIRES]-(JobRole)."
    ], border_color=ACCENT_EMERALD, title_color=ACCENT_EMERALD)

    notes(s3, """Pertanyaan mendasar bagi kelas Basis Data Graf adalah: 'Mengapa tidak memakai MySQL atau PostgreSQL biasa? Mengapa harus Neo4j?'
Jawabannya: Karena domain kompetensi pada hakikatnya adalah JARINGAN (Network), bukan tabel baris-kolom.
Jika menggunakan SQL, untuk mencari materi belajar remedial bagi skill yang belum dikuasai seorang mahasiswa, sistem harus melakukan 5-6 JOIN tabel junction. Kompleksitasnya O(N log N) per join.
Sebaliknya di Neo4j, relasi adalah First-Class Citizen yang bisa menyimpan atribut bobot dan link repositori GitHub. Menelusuri jalur di Neo4j menggunakan Index-Free Adjacency dengan kompleksitas O(k), membaca pointer fisik di RAM secara sub-milidetik.""")

    # ==========================================
    # SLIDE 4: MODEL DATA LABELED PROPERTY GRAPH (LPG)
    # ==========================================
    s4 = prs.slides.add_slide(blank_layout)
    bg(s4)
    header(s4, "Bagian 2: Pemodelan Data & Ontologi", "Model Labeled Property Graph (LPG) & Ontologi 5 Simpul + 4 Relasi", "Desain struktur simpul, relasi berarah, dan atribut berproperti First-Class Citizen", 4)

    bullet_card(s4, Inches(0.8), Inches(1.65), Inches(5.7), Inches(5.2), "5 Label Simpul (Nodes)", [
        "1. (:User): Entitas mahasiswa/pencari kerja. Atribut: id (int, unik), name, email, target_career, created_at.",
        "2. (:JobRole): Profil lowongan industri standar. Atribut: id (int, unik), title, seniority, sector, description.",
        "3. (:Skill): Master keahlian kanonis. Atribut: id (str, unik 'SKL-01'), canonical_name, category, description.",
        "4. (:SkillAlias): Variasi leksikal/singkatan untuk NLP normalizer. Atribut: alias_text (str, unik 'psql', 'jwt'), language.",
        "5. (:LearningResource): Modul kurikulum remedial. Atribut: id (int, unik), title, resource_url, resource_type, difficulty, estimated_hours."
    ], border_color=ACCENT_PURPLE, title_color=ACCENT_PURPLE)

    bullet_card(s4, Inches(6.8), Inches(1.65), Inches(5.7), Inches(5.2), "4 Relasi Berproperti (Edges with Properties)", [
        "1. (:User)-[:POSSESSES]->(:Skill): Membawa tingkat kemahiran level (0-4), status verifikasi (Self-Reported, Evidence-Backed, Verified), dan atribut krusial evidence_url (URL GitHub).",
        "2. (:JobRole)-[:REQUIRES]->(:Skill): Membawa klasifikasi kepentingan importance ('Mandatory' | 'Preferred') dan bobot numerik weight (2 atau 1).",
        "3. (:Skill)-[:HAS_RESOURCE]->(:LearningResource): Menghubungkan keahlian dengan materi modul belajar pendukung.",
        "4. (:Skill)-[:HAS_ALIAS]->(:SkillAlias): Menghubungkan keahlian resmi dengan variasi kata/singkatan leksikal.",
        "Diagram Topologi: (:User)-[:POSSESSES]->(:Skill)<-[:REQUIRES]-(:JobRole) | (:Skill)-[:HAS_RESOURCE]->(:LearningResource)"
    ], border_color=ACCENT_CYAN, title_color=ACCENT_CYAN)

    notes(s4, """Berikut adalah model Labeled Property Graph (LPG) yang kami bangun. Ontologi ini terdiri dari 5 simpul dan 4 relasi berproperti.
Perhatikan bahwa relasi [:REQUIRES] tidak sekadar garis penghubung, melainkan menyimpan atribut 'importance' bernilai 'Mandatory' atau 'Preferred', dan 'weight' bernilai 2 atau 1.
Relasi [:POSSESSES] menyimpan kemahiran 'level', status verifikasi, dan atribut 'evidence_url' yang menampung link GitHub mahasiswa.
Dengan menyimpan atribut langsung pada relasi, kueri traversal Cypher dapat langsung memfilter jalur tanpa memerlukan tabel perantara sama sekali.""")

    # ==========================================
    # SLIDE 5: KAMUS DATA TEKNIS (DATA DICTIONARY)
    # ==========================================
    s5 = prs.slides.add_slide(blank_layout)
    bg(s5)
    header(s5, "Bagian 2: Spesifikasi Teknis", "Matriks Kamus Data Lengkap (Data Dictionary)", "Spesifikasi tipe data, status integritas, batasan nilai, dan peran fungsional", 5)

    headers_d = ["Entitas / Relasi", "Nama Properti", "Tipe Data", "Status", "Keterangan & Domain Nilai Valid"]
    rows_d = [
        ["(:User)", "id / name / email / target_career", "Int / Str", "Mandatory / Opt", "ID Unik, nama lengkap, surel aktif, target karir"],
        ["(:JobRole)", "id / title / seniority / sector", "Int / Str", "Mandatory", "ID Unik, judul lowongan, level (Junior), sektor IT"],
        ["(:Skill)", "id / canonical_name / category", "Str / Str", "Mandatory", "ID Unik 'SKL-01', nama resmi 'Python', kategori"],
        ["(:SkillAlias)", "alias_text / language", "Str / Str", "Mandatory / Opt", "Teks variasi 'py', bahasa ('id', 'en', 'mixed')"],
        ["(:LearningResource)", "id / title / url / difficulty / hours", "Int / Str / Int", "Mandatory", "ID Unik, link belajar, kesulitan, durasi jam (1-40)"],
        ["[:POSSESSES]", "level / verification_status / evidence_url", "Int / Str / Str", "Mandatory / Opt", "Level (0-4), 'Evidence-Backed', URL repositori GitHub"],
        ["[:REQUIRES]", "importance / weight", "Str / Int", "Mandatory", "'Mandatory' (w=2) atau 'Preferred' (w=1)"]
    ]
    col_w_d = [Inches(1.8), Inches(2.6), Inches(1.1), Inches(1.4), Inches(4.8)]
    table(s5, Inches(0.8), Inches(1.65), Inches(11.7), Inches(5.2), headers_d, rows_d, col_w_d)

    notes(s5, """Slide ini menyajikan kamus data teknis dari Knowledge Graph kami.
Semua entitas memiliki batasan integritas yang ketat. Nilai 'importance' pada relasi [:REQUIRES] dibatasi hanya bernilai 'Mandatory' dengan bobot 2, atau 'Preferred' dengan bobot 1.
Nilai 'verification_status' pada [:POSSESSES] membedakan apakah sebuah skill hanya diklaim sepihak ('Self-Reported') atau telah diverifikasi oleh artefak kode riil ('Evidence-Backed').
Spesifikasi ini memastikan konsistensi skema saat data di-ingest dari SQLite maupun saat kueri analitik dijalankan.""")

    # ==========================================
    # SLIDE 6: SKEMA DDL: CONSTRAINTS & INDEXES
    # ==========================================
    s6 = prs.slides.add_slide(blank_layout)
    bg(s6)
    header(s6, "Bagian 2: Integritas & Pengindeksan", "Skema DDL: Batasan Keunikan & Indeks B-Tree Cypher", "Menjamin integritas data referensial dan Anchor Node Lookup berkecepatan O(1)", 6)

    ddl_code = """// [1] Batasan Keunikan Simpul (Unique Constraints)
CREATE CONSTRAINT user_id_unique IF NOT EXISTS
FOR (u:User) REQUIRE u.id IS UNIQUE;

CREATE CONSTRAINT skill_id_unique IF NOT EXISTS
FOR (s:Skill) REQUIRE s.id IS UNIQUE;

CREATE CONSTRAINT job_role_id_unique IF NOT EXISTS
FOR (jr:JobRole) REQUIRE jr.id IS UNIQUE;

CREATE CONSTRAINT resource_id_unique IF NOT EXISTS
FOR (r:LearningResource) REQUIRE r.id IS UNIQUE;

// [2] Indeks Pencarian Nilai Properti (B-Tree & Text Indexes)
CREATE INDEX skill_category_idx IF NOT EXISTS
FOR (s:Skill) ON (s.category);

CREATE INDEX skill_canonical_name_idx IF NOT EXISTS
FOR (s:Skill) ON (s.canonical_name);

CREATE INDEX alias_text_idx IF NOT EXISTS
FOR (a:SkillAlias) ON (a.alias_text);"""

    code_box(s6, Inches(0.8), Inches(1.65), Inches(5.7), Inches(5.2), ddl_code)

    bullet_card(s6, Inches(6.8), Inches(1.65), Inches(5.7), Inches(5.2), "Mengapa DDL Mutlak Diperlukan?", [
        "1. Mencegah Anomali Duplikasi Data: Tanpa batasan keunikan, proses ETL berulang dapat menciptakan simpul ganda untuk user atau skill yang sama, menghasilkan duplicate edges yang merusak akurasi kalkulasi skor persentase.",
        "2. Anchor Node Lookup O(1): Sebelum mesin graf dapat menelusuri relasi via Index-Free Adjacency, mesin graf harus menemukan simpul awal (anchor node) seperti (:User {id: 1}). Constraint secara otomatis membangun indeks B-Tree internal sehingga anchor ditemukan instan O(1).",
        "3. Indeks Kategori & Alias Leksikal: Mempercepat penyaringan WHERE s.category = 'Relational Database' dan pencarian singkatan teks input bebas pengguna dalam hitungan mikrodetik.",
        "4. Kueri Verifikasi Status: SHOW CONSTRAINTS dan SHOW INDEXES menampilkan seluruh batasan berstatus 'ACTIVE' dan indeks berstatus 'ONLINE' (100% populationPercent)."
    ], border_color=ACCENT_EMERALD, title_color=ACCENT_EMERALD)

    notes(s6, """Di Neo4j, kami menetapkan skema DDL yang ketat: 4 Batasan Keunikan (Unique Constraints) dan 3 Indeks Pencarian.
Mengapa DDL mutlak diperlukan di basis data graf?
Pertama, untuk mencegah duplikasi simpul saat sinkronisasi data berulang.
Kedua, untuk performa. Ketika kueri dijalankan, mesin graf harus menemukan simpul awal atau anchor node terlebih dahulu—misalnya User id 1 atau JobRole id 1. Dengan adanya UNIQUE constraint, Neo4j otomatis membangun indeks B-Tree internal, sehingga pencarian anchor node selesai dalam waktu instan O(1).
Dari anchor node tersebut, penelusuran relasi berikutnya murni menggunakan pointer memori Index-Free Adjacency O(k).""")

    # ==========================================
    # SLIDE 7: DATA INGESTION IDEMPOTENSIAL (MERGE)
    # ==========================================
    s7 = prs.slides.add_slide(blank_layout)
    bg(s7)
    header(s7, "Bagian 2: Pipeline Data Ingestion", "Filosofi Idempotensi: Sintaks MERGE vs CREATE & UNWIND Pattern", "Pola sinkronisasi data aman tanpa duplikasi dan ekspor skrip knowledge graph", 7)

    ingest_code = """// [1] Ingestion Simpul Pengguna Secara Idempoten
MERGE (u:User {id: $user_id})
ON CREATE SET u.name = $user_name, u.target_career = $target_role, u.created_at = datetime()
ON MATCH SET u.name = $user_name, u.updated_at = datetime();

// [2] Ingestion Simpul Master Skill & Posisi
MERGE (s:Skill {id: 'SKL-01'})
SET s.canonical_name = 'Python', s.category = 'Programming Language';

MERGE (jr:JobRole {id: 1})
SET jr.title = 'Junior Backend Developer', jr.seniority = 'Junior';

// [3] Ingestion Relasi Berbobot Secara Idempoten
MATCH (jr:JobRole {id: 1}), (s:Skill {id: 'SKL-01'})
MERGE (jr)-[r:REQUIRES]->(s)
SET r.importance = 'Mandatory', r.weight = 2;

// [4] Batch Ingestion Skala Besar via UNWIND
UNWIND $batch_skills AS row
MERGE (s:Skill {id: row.id})
SET s.canonical_name = row.name, s.category = row.cat;"""

    code_box(s7, Inches(0.8), Inches(1.65), Inches(5.7), Inches(5.2), ingest_code)

    bullet_card(s7, Inches(6.8), Inches(1.65), Inches(5.7), Inches(5.2), "Prinsip Idempotensi & Batch Loading", [
        "Bahaya Sintaks CREATE: CREATE selalu menambahkan simpul/relasi baru secara membabi buta. Jika skrip dijalankan ulang, graf akan menduplikasi seluruh relasi, merusak akurasi pembagi (denominator) pada kalkulasi skor.",
        "Mekanisme Sintaks MERGE: Bekerja dengan logika MATCH + CREATE secara atomik: Jika pola SUDAH ADA di graf, gunakan simpul tersebut dan perbarui atribut via ON MATCH SET. Jika BELUM ADA, buat baru via ON CREATE SET.",
        "Pola UNWIND Berkinerja Tinggi: Untuk memasukkan ribuan data lowongan sekaligus, sistem memanfaatkan parameter array JSON yang di-unwind dalam satu transaksi atomik terkompilasi, menghasilkan throughput mencapai >50.000 simpul/detik.",
        "Ekspor Otomatis Skrip .cypher: Backend FastAPI menyediakan endpoint /neo4j/export-cypher yang mengekspor seluruh basis data ke dalam file skillgap_knowledge_graph.cypher siap pakai."
    ], border_color=ACCENT_AMBER, title_color=ACCENT_AMBER)

    notes(s7, """Dalam pipeline ETL graf, prinsip Idempotensi adalah harga mati.
Jika kita menggunakan sintaks CREATE, setiap kali sinkronisasi dijalankan, simpul dan relasi akan berlipat ganda, merusak total bobot dan skor persentase.
Oleh karena itu, kami 100% menggunakan sintaks MERGE yang menggabungkan operasi MATCH dan CREATE secara atomik.
Selain itu, untuk skala besar, kami mengimplementasikan pola UNWIND yang mengubah array objek JSON menjadi deretan baris stream data, dieksekusi dalam satu siklus transaksi dengan kecepatan lebih dari 50.000 simpul per detik.
Sistem kami juga menyediakan fitur unduh skrip .cypher utuh yang dapat langsung di-load ke Neo4j Browser atau cypher-shell.""")

    # ==========================================
    # SLIDE 8: ARSITEKTUR PIPELINE 6 TAHAP
    # ==========================================
    s8 = prs.slides.add_slide(blank_layout)
    bg(s8)
    header(s8, "Bagian 2: Arsitektur Pemrosesan", "Arsitektur Alur Flow Pipeline Traversal Graf End-to-End", "6 Tahap pemrosesan dari anchor binding hingga kalkulasi analitik dan rekomendasi", 8)

    steps = [
        ("Tahap 1: Ingestion & Schema Constraints", "Sinkronisasi data via MERGE dan aktivasi 4 Unique Constraints + 3 B-Tree Index untuk integritas referensial.", ACCENT_PURPLE),
        ("Tahap 2: Anchor Node Binding O(1)", "Kueri mengunci simpul sasaran (:User {id: $u}) dan (:JobRole {id: $r}) instan melalui indeks keunikan internal.", ACCENT_CYAN),
        ("Tahap 3: Set Difference Traversal (Kueri 1 & 2)", "Deteksi kesenjangan: Menemukan simpul (:Skill) yang ditunjuk JobRole namun NOT EXISTS ditunjuk User (Wajib w=2, Preferred w=1).", ACCENT_ROSE),
        ("Tahap 4: Path Intersection & Evidence Trace (Kueri 3)", "Pencocokan positif: Menemukan simpul (:Skill) yang ditunjuk bersama User dan JobRole, menarik URL repositori GitHub nyata.", ACCENT_EMERALD),
        ("Tahap 5: Multi-Hop Remediation Traversal (Kueri 4)", "Dari simpul Gap Skill, graf melompat 2-hop ke simpul (:LearningResource) menyusun modul bahan ajar terkurasi.", ACCENT_AMBER),
        ("Tahap 6: In-Graph Aggregation & Centrality (Kueri 5, 6, 7)", "Menghitung Dual-Coverage Score, In-Degree Centrality pasar, dan rekomendasi karir Jaccard langsung di memori RAM graf.", ACCENT_CYAN)
    ]
    for i, (stitle, sdesc, scolor) in enumerate(steps):
        sy = Inches(1.65) + i * Inches(0.85)
        cshape = s8.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), sy, Inches(11.7), Inches(0.75))
        cshape.fill.solid()
        cshape.fill.fore_color.rgb = CARD_BG
        cshape.line.color.rgb = scolor
        cshape.line.width = Pt(1.2)
        tf_s = cshape.text_frame
        tf_s.word_wrap = True
        tf_s.margin_left = tf_s.margin_top = tf_s.margin_right = tf_s.margin_bottom = Inches(0.12)
        p = tf_s.paragraphs[0]
        r1 = p.add_run()
        r1.text = stitle + "  ->  "
        r1.font.bold = True
        r1.font.size = Pt(11)
        r1.font.color.rgb = scolor
        r1.font.name = "Segoe UI"
        
        r2 = p.add_run()
        r2.text = sdesc
        r2.font.size = Pt(10)
        r2.font.color.rgb = TEXT_LIGHT
        r2.font.name = "Segoe UI"

    notes(s8, """Slide ini adalah diagram arsitektur pipeline graf kami dari hulu ke hilir.
Ketika sistem menerima permintaan evaluasi seorang mahasiswa untuk target posisi tertentu, pemrosesan mengalir melalui 6 tahap:
Pertama, Ingestion & DDL menjamin data bersih.
Kedua, Anchor Binding mengunci simpul target secara O(1).
Ketiga dan Keempat, traversal berjalan paralel: Set Difference untuk mendeteksi kesenjangan wajib & tambahan, serta Path Intersection untuk menarik bukti portofolio GitHub.
Kelima, dari titik gap, sistem melompat 2-hop ke pustaka materi remedial.
Dan Keenam, kalkulasi metrik Dual-Coverage serta sentralitas pasar dihitung langsung di memori Neo4j tanpa membebani CPU server backend.""")

    # ==========================================
    # SLIDE 9: KUERI 1: MANDATORY GAP
    # ==========================================
    s9 = prs.slides.add_slide(blank_layout)
    bg(s9)
    header(s9, "Bagian 3: Bedah Kueri Cypher Inti", "Kueri 1: Deteksi Kesenjangan Keterampilan Wajib (Mandatory Gap)", "Operasi Set Difference graf via klausa WHERE NOT EXISTS dengan Short-Circuit Pruning", 9)

    q1_code = """// [1] Temukan Keterampilan Wajib yang Belum Dikuasai
MATCH (jr:JobRole {id: $job_role_id})-[r:REQUIRES {importance: 'Mandatory'}]->(s:Skill)
WHERE NOT EXISTS {
    MATCH (u:User {id: $user_id})-[p:POSSESSES]->(s)
    WHERE p.level >= 1
}
RETURN s.id AS SkillID,
       s.canonical_name AS MissingSkill,
       s.category AS Category,
       r.weight AS Weight,
       'Mandatory Gap' AS GapType
ORDER BY r.weight DESC, s.canonical_name ASC;"""

    code_box(s9, Inches(0.8), Inches(1.65), Inches(5.7), Inches(5.2), q1_code)

    headers_q1 = ["Skill ID", "Keterampilan Hilang", "Kategori", "Bobot", "Tipe Gap"]
    rows_q1 = [
        ["SKL-03", "PostgreSQL", "Relational Database", "Bobot 2", "Mandatory Gap"],
        ["SKL-04", "RESTful API", "API Architecture", "Bobot 2", "Mandatory Gap"],
        ["SKL-07", "Authentication & Auth", "Security & Fundamentals", "Bobot 2", "Mandatory Gap"],
        ["SKL-11", "Database Migration", "Database & Tools", "Bobot 2", "Mandatory Gap"]
    ]
    col_w_q1 = [Inches(1.0), Inches(1.7), Inches(1.4), Inches(0.7), Inches(0.9)]
    table(s9, Inches(6.8), Inches(1.65), Inches(5.7), Inches(2.2), headers_q1, rows_q1, col_w_q1)

    bullet_card(s9, Inches(6.8), Inches(4.0), Inches(5.7), Inches(2.85), "Bedah Logika & Keunggulan Graf", [
        "Konsep Matematika Himpunan: Set Difference (Himpunan_Syarat_Wajib dikurangi Himpunan_Keahlian_Mahasiswa).",
        "Short-Circuit Pruning: Begitu engine Neo4j mendeteksi 1 relasi [:POSSESSES] yang cocok pada suatu simpul, evaluasi langsung berhenti dan melompat ke simpul berikutnya.",
        "Jauh Lebih Efisien dari SQL: Menghindari pemindaian tabel gabungan memori (hash table join) seperti pada LEFT JOIN WHERE NULL atau NOT IN SQL.",
        "Kompleksitas: O(k_jr + k_s), berjalan sub-milidetik (<5 ms)."
    ], border_color=ACCENT_ROSE, title_color=ACCENT_ROSE)

    notes(s9, """Kueri pertama adalah inti dari Gap Analysis: Deteksi Kesenjangan Keterampilan Wajib.
Secara logika matematika, kueri ini melakukan operasi Set Difference: Himpunan Kebutuhan Wajib dikurangi Himpunan Keahlian Mahasiswa.
Di Cypher, kita mengekspresikannya melalui klausa MATCH yang difilter dengan WHERE NOT EXISTS.
Engine Neo4j akan mengidentifikasi seluruh simpul Skill yang ditunjuk relasi [:REQUIRES {importance: 'Mandatory'}]. Lalu sub-kueri WHERE NOT EXISTS mengevaluasi apakah User memiliki relasi [:POSSESSES] ke simpul tersebut dengan level minimal 1.
Pola ini menerapkan short-circuit logic: begitu satu relasi kecocokan terdeteksi, evaluasi pada simpul tersebut langsung berhenti. Hasilnya, 4 gap wajib ditemukan secara presisi.""")

    # ==========================================
    # SLIDE 10: KUERI 2: PREFERRED GAP
    # ==========================================
    s10 = prs.slides.add_slide(blank_layout)
    bg(s10)
    header(s10, "Bagian 3: Bedah Kueri Cypher Inti", "Kueri 2: Deteksi Kesenjangan Tambahan (Preferred Gap)", "Penyaringan properti relasi berbobot sekunder untuk kurikulum belajar berfase", 10)

    q2_code = """// [2] Temukan Keterampilan Tambahan (Preferred) yang Belum Dikuasai
MATCH (jr:JobRole {id: $job_role_id})-[r:REQUIRES {importance: 'Preferred'}]->(s:Skill)
WHERE NOT EXISTS {
    MATCH (u:User {id: $user_id})-[p:POSSESSES]->(s)
    WHERE p.level >= 1
}
RETURN s.id AS SkillID,
       s.canonical_name AS PreferredSkill,
       s.category AS Category,
       r.weight AS Weight,
       'Preferred Gap' AS GapType
ORDER BY r.weight DESC, s.canonical_name ASC;"""

    code_box(s10, Inches(0.8), Inches(1.65), Inches(5.7), Inches(5.2), q2_code)

    headers_q2 = ["Skill ID", "Keterampilan Tambahan", "Kategori", "Bobot", "Tipe Gap"]
    rows_q2 = [
        ["SKL-08", "Docker", "DevOps & Container", "Bobot 1", "Preferred Gap"],
        ["SKL-09", "Redis", "NoSQL / In-Memory DB", "Bobot 1", "Preferred Gap"],
        ["SKL-10", "Unit Testing & PyTest", "Software Quality", "Bobot 1", "Preferred Gap"]
    ]
    col_w_q2 = [Inches(1.0), Inches(1.7), Inches(1.4), Inches(0.7), Inches(0.9)]
    table(s10, Inches(6.8), Inches(1.65), Inches(5.7), Inches(2.0), headers_q2, rows_q2, col_w_q2)

    bullet_card(s10, Inches(6.8), Inches(3.8), Inches(5.7), Inches(3.05), "Peran Strategis Pemisahan Hierarki Belajar", [
        "Filter Nilai Tambah: Menyaring relasi dengan atribut r.importance = 'Preferred' berbobot w=1.",
        "Mencegah 'Learning Fatigue': Di industri IT, pelamar magang/fresh graduate tidak diharapkan langsung menguasai seluruh teknologi tingkat lanjut seperti caching Redis atau kontainerisasi Docker. Keterampilan tersebut adalah faktor diferensiasi kompetitif, bukan syarat kelulusan mutlak.",
        "Kurikulum Remedial Berfase (Phased Roadmap): Sistem memprioritaskan mahasiswa untuk menuntaskan kesenjangan Mandatory (Kueri 1) terlebih dahulu pada Fase 1, baru kemudian mengambil kesenjangan Preferred pada Fase 2.",
        "Pemisahan di Level Graf: Bebas dari logika percabangan if-else rumit di layer aplikasi."
    ], border_color=ACCENT_AMBER, title_color=ACCENT_AMBER)

    notes(s10, """Kueri kedua menyasar relasi [:REQUIRES] dengan atribut 'Preferred'. Logikanya identik dengan Kueri 1, namun fokusnya adalah keterampilan nilai tambah berbobot 1.
Mengapa pemisahan kueri ini sangat krusial dalam sistem kami?
Banyak mahasiswa mengalami 'learning fatigue' karena merasa harus mempelajari puluhan teknologi sekaligus.
Dengan memisahkan kueri ini di tingkat graf, sistem dapat membagi rencana belajar menjadi dua fase:
Fase 1 menuntaskan Gap Wajib berbobot 2 (fondasi utama).
Fase 2 menuntaskan Gap Tambahan berbobot 1 (faktor diferensiasi nilai plus seperti Docker dan Redis). Ini memberikan peta jalan belajar yang realistis dan terstruktur.""")

    # ==========================================
    # SLIDE 11: KUERI 3: MATCHED SKILLS & GITHUB EVIDENCE
    # ==========================================
    s11 = prs.slides.add_slide(blank_layout)
    bg(s11)
    header(s11, "Bagian 3: Bedah Kueri Cypher Inti", "Kueri 3: Keterampilan Terpenuhi & Verifikasi Bukti Portofolio", "Graph Path Intersection: Titik temu dua jalur dan ekstraksi link repositori GitHub riil", 11)

    q3_code = """// [3] Keterampilan Terpenuhi & Jejak Bukti GitHub
MATCH (u:User {id: $user_id})-[p:POSSESSES]->(s:Skill)
MATCH (jr:JobRole {id: $job_role_id})-[r:REQUIRES]->(s)
RETURN s.id AS SkillID,
       s.canonical_name AS MatchedSkill,
       s.category AS Category,
       p.level AS UserLevel,
       p.verification_status AS VerificationStatus,
       p.evidence_url AS GitHubEvidence,
       r.importance AS RequirementImportance,
       r.weight AS Weight
ORDER BY r.importance DESC, p.level DESC;"""

    code_box(s11, Inches(0.8), Inches(1.65), Inches(5.7), Inches(5.2), q3_code)

    headers_q3 = ["Matched Skill", "Level", "Status Verifikasi", "Bukti GitHub", "Bobot"]
    rows_q3 = [
        ["Python", "Level 3", "Evidence-Backed", "github.com/rian-dev/python-dsa", "Bobot 2"],
        ["FastAPI", "Level 2", "Evidence-Backed", "github.com/rian-dev/fastapi-todo", "Bobot 2"],
        ["Git", "Level 3", "Verified", "github.com/rian-dev", "Bobot 2"],
        ["OOP", "Level 2", "Self-Reported", "(Self-Assessment)", "Bobot 2"],
        ["Linux Basics", "Level 2", "Self-Reported", "(Self-Assessment)", "Bobot 1"]
    ]
    col_w_q3 = [Inches(1.2), Inches(0.7), Inches(1.2), Inches(2.0), Inches(0.6)]
    table(s11, Inches(6.8), Inches(1.65), Inches(5.7), Inches(2.3), headers_q3, rows_q3, col_w_q3)

    bullet_card(s11, Inches(6.8), Inches(4.1), Inches(5.7), Inches(2.75), "Path Intersection & Provenance Trail", [
        "Graph Convergence: Dua pola MATCH bertemu pada satu simpul yang sama (:Skill), membuktikan irisan kompetensi aktual.",
        "First-Class Evidence: URL repositori GitHub tersimpan langsung sebagai atribut sisi [:POSSESSES]. Tidak butuh tabel pivot audit terpisah!",
        "Menghilangkan Bias Resume: Sistem menyediakan jejak audit artefak riil (provenance trail) yang dapat diklik langsung oleh recruiter untuk memverifikasi kode mahasiswa.",
        "Kepatuhan UU PDP No. 27/2022: Hanya artefak publik yang diakses dengan transparansi penuh."
    ], border_color=ACCENT_EMERALD, title_color=ACCENT_EMERALD)

    notes(s11, """Kueri ketiga mendemonstrasikan pencocokan positif atau Graph Intersection.
Perhatikan bahwa kedua klausa MATCH bertemu pada satu simpul yang sama, yaitu (s:Skill).
Di sinilah keunggulan relasi berproperti di Neo4j terlihat nyata.
Dari sisi [:POSSESSES], kita bisa langsung menarik atribut 'p.verification_status' dan 'p.evidence_url' yang berisi tautan repositori GitHub nyata milik mahasiswa Rian.
Artinya, sistem tidak sekadar menyatakan bahwa skill mahasiswa cocok di atas kertas, melainkan graf menyediakan jejak audit artefak riil (provenance trail) yang membuktikan keahlian tersebut. Ini menyelesaikan masalah klaim sepihak pada resume.""")

    # ==========================================
    # SLIDE 12: KUERI 4: MULTI-HOP REMEDIATION TRAVERSAL
    # ==========================================
    s12 = prs.slides.add_slide(blank_layout)
    bg(s12)
    header(s12, "Bagian 3: Bedah Kueri Cypher Inti", "Kueri 4: Traversal Remediasi Belajar Multi-Hop (2-Hop Path)", "Menghubungkan kesenjangan kompetensi langsung ke bahan ajar terkurasi secara otomatis", 12)

    q4_code = """// [4] Traversal Remediasi Belajar Multi-Hop 2-Langkah
MATCH (jr:JobRole {id: $job_role_id})-[r:REQUIRES]->(gap:Skill)
WHERE NOT EXISTS {
    MATCH (u:User {id: $user_id})-[p:POSSESSES]->(gap)
    WHERE p.level >= 1
}
// Hop ke-2: Melompat dari Gap Skill ke Modul Belajar
MATCH (gap)-[:HAS_RESOURCE]->(res:LearningResource)
RETURN gap.canonical_name AS TargetGapSkill,
       r.importance AS Priority,
       res.title AS ModuleTitle,
       res.resource_type AS ResourceType,
       res.difficulty AS DifficultyLevel,
       res.estimated_hours AS EstimatedHours,
       res.resource_url AS LearningURL
ORDER BY r.importance DESC, res.estimated_hours ASC;"""

    code_box(s12, Inches(0.8), Inches(1.65), Inches(5.7), Inches(5.2), q4_code)

    headers_q4 = ["Gap Skill", "Prioritas", "Judul Materi Belajar", "Tipe", "Durasi"]
    rows_q4 = [
        ["RESTful API", "Mandatory", "RESTful API Design Best Practices", "Official Docs", "5 Jam"],
        ["FastAPI Auth", "Mandatory", "FastAPI Security & JWT Token Guide", "Interactive", "6 Jam"],
        ["PostgreSQL", "Mandatory", "PostgreSQL Tutorial for Beginners", "Official Docs", "8 Jam"],
        ["Docker", "Preferred", "Docker Hands-On Guide for Backend", "Interactive", "6 Jam"],
        ["SQLAlchemy", "Mandatory", "SQLAlchemy 2.0 & Alembic Migrations", "Official Docs", "7 Jam"]
    ]
    col_w_q4 = [Inches(1.1), Inches(0.9), Inches(2.2), Inches(0.9), Inches(0.6)]
    table(s12, Inches(6.8), Inches(1.65), Inches(5.7), Inches(2.3), headers_q4, rows_q4, col_w_q4)

    bullet_card(s12, Inches(6.8), Inches(4.1), Inches(5.7), Inches(2.75), "Multi-Hop Traversal Tanpa SQL Join", [
        "Alur 2-Hop Berantai: Hop-1 (JobRole -> Gap Skill) langsung disambung Hop-2 (Gap Skill -> LearningResource) dalam satu pipeline kueri.",
        "Zero Intermediate Query: Mesin graf tidak perlu kembali ke aplikasi backend untuk melakukan kueri sekunder; pointer traversal melompat langsung di memori RAM.",
        "Kurikulum Otomatis: Hasil kueri langsung diurutkan berdasarkan prioritas industri (Mandatory terlebih dahulu) dan estimasi jam belajar terpendek (Quick Wins).",
        "Jika di SQL: Membutuhkan 5 tabel JOIN terpisah yang lambat dan rentan duplikasi baris."
    ], border_color=ACCENT_AMBER, title_color=ACCENT_AMBER)

    notes(s12, """Kueri keempat adalah bukti nyata keunggulan penelusuran graf multi-hop.
Perhatikan alurnya:
Pada Hop pertama, graf mencari simpul gap:Skill yang disyaratkan oleh JobRole namun belum dimiliki oleh User.
Lalu, tanpa perlu kembali ke aplikasi atau menjalankan kueri kedua, mesin graf langsung melanjutkan perjalanan pada Hop kedua melalui relasi [:HAS_RESOURCE] menuju simpul (:LearningResource).
Keluaran kueri langsung berisi kurikulum remedial belajar: judul modul, tingkat kesulitan, estimasi durasi belajar dalam satuan jam, dan URL materi.
Di SQL, hal ini membutuhkan 5 join beruntun. Di Neo4j, ini hanyalah lompatan pointer memori fisik berantai yang dieksekusi secara instan.""")

    # ==========================================
    # SLIDE 13: KUERI 5: DUAL-COVERAGE METRICS
    # ==========================================
    s13 = prs.slides.add_slide(blank_layout)
    bg(s13)
    header(s13, "Bagian 3: Bedah Kueri Cypher Inti", "Kueri 5: Kalkulasi Skor Cakupan Graf Deterministik (Dual-Coverage)", "Komputasi matematis dieksekusi 100% di dalam engine graf Neo4j via klausa WITH", 13)

    q5_code = """// [5] Kalkulasi Skor Cakupan Graf (Simple & Weighted Coverage)
MATCH (jr:JobRole {id: $job_role_id})-[r:REQUIRES]->(s:Skill)
WITH jr, count(s) AS total_skills, sum(r.weight) AS total_weight
OPTIONAL MATCH (u:User {id: $user_id})-[p:POSSESSES]->(matched:Skill)<-[r_matched:REQUIRES]-(jr)
WHERE p.level >= 1
WITH jr, total_skills, total_weight,
     count(matched) AS matched_skills,
     coalesce(sum(r_matched.weight), 0) AS matched_weight
RETURN jr.title AS TargetRole,
       matched_skills, total_skills,
       round((toFloat(matched_skills) / total_skills) * 100, 2) AS SimpleCoverageScore,
       matched_weight, total_weight,
       round((toFloat(matched_weight) / total_weight) * 100, 2) AS WeightedCoverageScore;"""

    code_box(s13, Inches(0.8), Inches(1.65), Inches(5.7), Inches(5.2), q5_code)

    headers_q5 = ["Target Role", "Matched", "Total", "Simple Coverage", "Weight", "Weighted Coverage"]
    rows_q5 = [
        ["Junior Backend Dev", "5 Skill", "12 Skill", "41.67%", "9 / 20 Poin", "45.00%"]
    ]
    col_w_q5 = [Inches(1.5), Inches(0.7), Inches(0.7), Inches(1.1), Inches(0.8), Inches(1.1)]
    table(s13, Inches(6.8), Inches(1.65), Inches(5.7), Inches(1.2), headers_q5, rows_q5, col_w_q5)

    bullet_card(s13, Inches(6.8), Inches(3.0), Inches(5.7), Inches(3.85), "Dua Formula Matematis di Memori Graf", [
        "1. Simple Coverage: (matched_skills / total_skills) * 100% = (5 / 12) * 100% = 41.67%. Mengukur kuantitas jumlah skill yang dimiliki.",
        "2. Weighted Coverage: (matched_weight / total_weight) * 100% = (9 / 20) * 100% = 45.00%. Mengukur kualitas pemenuhan syarat berdasarkan bobot prioritas industri (Mandatory w=2, Preferred w=1).",
        "Isolasi Agregasi via WITH: Klausa WITH mengunci nilai penyebut (total_skills & total_weight) terlebih dahulu sebelum membuka cabang penelusuran kedua. Menghilangkan risiko Cartesian Product 100%!",
        "Proteksi Cold-Start via OPTIONAL MATCH & coalesce(): Jika user belum memiliki satupun skill cocok (matched = 0), fungsi coalesce mengembalikan angka 0 dan bukan NULL, mencegah galat pembagian numerik."
    ], border_color=ACCENT_CYAN, title_color=ACCENT_CYAN)

    notes(s13, """Kueri kelima membuktikan bahwa Neo4j bukan sekadar penyimpan data, melainkan mesin analitik kuantitatif.
Kueri ini menghitung dua skor deterministik sekaligus:
Klausa WITH pertama menghitung penyebut: total syarat skill dan total bobot lowongan.
Kemudian klausa OPTIONAL MATCH digunakan agar kueri tidak mengembalikan nol baris jika mahasiswa belum memiliki kecocokan sama sekali (Cold Start).
Fungsi 'coalesce(sum(r_matched.weight), 0)' memastikan nilai tidak menjadi NULL.
Terakhir, mesin graf langsung menghitung persentase Simple Coverage (41.67%) dan Weighted Coverage (45.00%). Seluruh perhitungan selesai di tingkat basis data tanpa loop CPU di server backend.""")

    # ==========================================
    # SLIDE 14: KUERI 6: IN-DEGREE CENTRALITY PASAR
    # ==========================================
    s14 = prs.slides.add_slide(blank_layout)
    bg(s14)
    header(s14, "Bagian 3: Bedah Kueri Cypher Inti", "Kueri 6: Analisis Sentralitas Permintaan Pasar (In-Degree Centrality)", "Aplikasi Teori Graf murni untuk mendeteksi keahlian fondasional lintas sektor industri IT", 14)

    q6_code = """// [6] Analisis Sentralitas Keterampilan Pasar (In-Degree)
MATCH (s:Skill)<-[r:REQUIRES]-(jr:JobRole)
RETURN s.canonical_name AS Skill,
       s.category AS Category,
       count(jr) AS DemandedAcrossRoles,
       collect(DISTINCT jr.title) AS RolesRequiring,
       round(avg(r.weight), 2) AS AverageImportanceWeight
ORDER BY DemandedAcrossRoles DESC, AverageImportanceWeight DESC
LIMIT 10;"""

    code_box(s14, Inches(0.8), Inches(1.65), Inches(5.7), Inches(5.2), q6_code)

    headers_q6 = ["Skill", "Kategori", "In-Degree", "Posisi yang Menuntut", "Rata-rata Bobot"]
    rows_q6 = [
        ["Git", "Version Control", "3 Posisi", "Backend, Frontend, Data Analyst", "1.33"],
        ["RESTful API", "API Architecture", "2 Posisi", "Junior Backend, Junior Frontend", "2.00"],
        ["SQL", "Relational Database", "2 Posisi", "Junior Backend, Junior Data Analyst", "2.00"],
        ["Python", "Programming Lang", "2 Posisi", "Junior Backend, Junior Data Analyst", "2.00"]
    ]
    col_w_q6 = [Inches(1.0), Inches(1.3), Inches(0.8), Inches(2.0), Inches(0.6)]
    table(s14, Inches(6.8), Inches(1.65), Inches(5.7), Inches(2.2), headers_q6, rows_q6, col_w_q6)

    bullet_card(s14, Inches(6.8), Inches(4.0), Inches(5.7), Inches(2.85), "Wawasan Teori Graf: Transferable Core Skills", [
        "Arah Relasi Terbalik: Menghitung berapa banyak simpul JobRole yang mengarahkan panah [:REQUIRES] masuk ke suatu simpul Skill (In-Degree Centrality).",
        "Koleksi Array Graf: Fungsi collect(DISTINCT jr.title) mengumpulkan seluruh judul lowongan ke dalam struktur array tanpa duplikasi.",
        "Temuan Empiris Industri: Git, REST API, SQL, dan Python adalah simpul paling sentral di seluruh pasar teknologi informasi.",
        "Nilai Bimbingan Edukatif: Mengarahkan mahasiswa agar memperkuat skill fondasi transferable ini terlebih dahulu sebelum terjebak mempelajari framework tren musiman."
    ], border_color=ACCENT_EMERALD, title_color=ACCENT_EMERALD)

    notes(s14, """Kueri keenam mengaplikasikan teori sentralitas graf murni: In-Degree Centrality.
Dengan membalik arah relasi: 'MATCH (s:Skill)<-[r:REQUIRES]-(jr:JobRole)', kita menghitung berapa banyak simpul lowongan berbeda yang menuntut keahlian tersebut.
Fungsi agregasi 'collect(DISTINCT jr.title)' merangkum seluruh judul posisi ke dalam array graf.
Hasil kueri membuktikan bahwa Git, SQL, REST API, dan Python memiliki derajat masuk tertinggi di katalog industri.
Ini memberikan wawasan edukatif berharga bagi mahasiswa: kuasai keterampilan fondasi transferable ini terlebih dahulu sebelum mengejar framework baru yang bersifat tren musiman.""")

    # ==========================================
    # SLIDE 15: KUERI 7: JACCARD CAREER RECOMMENDATION
    # ==========================================
    s15 = prs.slides.add_slide(blank_layout)
    bg(s15)
    header(s15, "Bagian 3: Bedah Kueri Cypher Inti", "Kueri 7: Rekomendasi Karir Berbasis Kemiripan Graf (Jaccard)", "Graph Overlap Recommender System untuk menemukan alternatif posisi kerja paling kompatibel", 15)

    q7_code = """// [7] Rekomendasi Karir Berbasis Kemiripan Graf Jaccard
MATCH (u:User {id: $user_id})-[p:POSSESSES]->(s:Skill)
MATCH (jr:JobRole)-[r:REQUIRES]->(s)
WITH u, jr, count(DISTINCT s) AS matched_skills
MATCH (jr)-[:REQUIRES]->(all_req:Skill)
WITH u, jr, matched_skills, count(DISTINCT all_req) AS total_required
RETURN jr.id AS RoleID,
       jr.title AS RecommendedRole,
       jr.seniority AS Seniority,
       matched_skills, total_required,
       round((toFloat(matched_skills) / total_required) * 100, 2) AS CompatibilityPercentage
ORDER BY CompatibilityPercentage DESC;"""

    code_box(s15, Inches(0.8), Inches(1.65), Inches(5.7), Inches(5.2), q7_code)

    headers_q7 = ["ID", "Posisi Rekomendasi", "Senioritas", "Skill Cocok", "Kompabilitas Graf"]
    rows_q7 = [
        ["1", "Junior Backend Developer", "Junior", "5 / 12 Skill", "41.67% (Peringkat 1)"],
        ["3", "Junior Data Analyst", "Junior", "2 / 10 Skill", "20.00% (Peringkat 2)"],
        ["2", "Junior Frontend Developer", "Junior", "1 / 10 Skill", "10.00% (Peringkat 3)"]
    ]
    col_w_q7 = [Inches(0.5), Inches(2.0), Inches(0.9), Inches(1.1), Inches(1.2)]
    table(s15, Inches(6.8), Inches(1.65), Inches(5.7), Inches(1.8), headers_q7, rows_q7, col_w_q7)

    bullet_card(s15, Inches(6.8), Inches(3.6), Inches(5.7), Inches(3.25), "Sistem Rekomendasi & Career Safety Net", [
        "Koefisien Kemiripan Jaccard: Menghitung rasio irisan himpunan kompetensi mahasiswa terhadap total syarat setiap lowongan kerja di seluruh katalog graf.",
        "'Career Safety Net' (Jalur Penyelamat Karir): Sering kali mahasiswa hanya berfokus pada satu lowongan (Backend), padahal kombinasi skill yang dimilikinya mungkin memiliki irisan berharga untuk posisi lain (Data Analyst).",
        "Bebas Halusinasi (Explainable AI): Berbeda dengan rekomendasi AI generatif yang black-box, persentase graf ini dapat diaudit 100% hingga ke simpul skill individual.",
        "Peringkat Dinamis: Terurut otomatis berdasarkan CompatibilityPercentage DESC."
    ], border_color=ACCENT_CYAN, title_color=ACCENT_CYAN)

    notes(s15, """Kueri ketujuh memperluas fungsi analitik menjadi sistem pemberi rekomendasi karir (Recommender System).
Sering kali mahasiswa mengalami kebuntuan karena hanya terpaku pada satu lowongan kerja, padahal kombinasi skill yang mereka miliki memiliki potensi di lowongan lain.
Kueri ini menghitung koefisien kemiripan Jaccard antara User dengan SETIAP lowongan di database graf, lalu mengurutkan hasilnya secara menurun.
Hasilnya: mahasiswa mengetahui bahwa mereka memiliki kecocokan 41.67% di Backend, namun juga memiliki modal 20% di Data Analyst berkat penguasaan Python dan Git. Ini berfungsi sebagai 'Career Safety Net' yang sangat aplikatif.""")

    # ==========================================
    # SLIDE 16: KUERI LANJUTAN & OPERASIONAL SISTEM (KUERI 8-14)
    # ==========================================
    s16 = prs.slides.add_slide(blank_layout)
    bg(s16)
    header(s16, "Bagian 4: Kueri Lanjutan & Operasional", "Kueri Lanjutan: Normalisasi NLP, Roadmap, Audit & Pivot Karir", "Melengkapi kemampuan graf tingkat produksi: Leksikal alias, deteksi orphan, dan safe delete", 16)

    adv_items_left = [
        "Kueri 8: DDL Integrity Audit: SHOW CONSTRAINTS dan SHOW INDEXES untuk memvalidasi status active & online skema basis data.",
        "Kueri 9: Active Subgraph Seeding: Template pembuatan simpul User, JobRole terpilih, dan relasi lokal dalam transaksi atomik MERGE.",
        "Kueri 10: Lexical Alias Resolver (NLP): MATCH (a:SkillAlias) WHERE a.alias_text IN ['py', 'psql', 'jwt'] MATCH (s:Skill)-[:HAS_ALIAS]->(a) RETURN s. Mengonversi teks bebas informal pengguna menjadi entitas resmi kanonis tanpa regex rapuh di server."
    ]
    bullet_card(s16, Inches(0.8), Inches(1.65), Inches(5.7), Inches(5.2), "Kueri 8, 9 & 10 (Struktur & Normalisasi)", adv_items_left, border_color=ACCENT_PURPLE, title_color=ACCENT_PURPLE)

    adv_items_right = [
        "Kueri 11: Curriculum Roadmap Planner: Menyusun rencana belajar urut prioritas r.importance DESC dan durasi jam res.estimated_hours ASC.",
        "Kueri 12: Orphan Nodes Integrity Audit: MATCH (s:Skill) WHERE NOT (s)<-[:REQUIRES]-(:JobRole) RETURN s. Mendeteksi simpul sampah yang tidak terhubung ke relasi apapun.",
        "Kueri 13: Career Pivot Path Analysis: MATCH (jr1)-[r1]->(s)<-[r2]-(jr2) RETURN s. Menganalisis simpul jembatan emas saat seseorang ingin beralih karir dari Backend ke Data Analyst.",
        "Kueri 14: Safe Detach Delete: MATCH (u:User {id: $u}) DETACH DELETE u. Menghapus relasi terlebih dahulu sebelum simpul untuk mencegah dangling pointer."
    ]
    bullet_card(s16, Inches(6.8), Inches(1.65), Inches(5.7), Inches(5.2), "Kueri 11, 12, 13 & 14 (Manajemen & Pembersihan)", adv_items_right, border_color=ACCENT_EMERALD, title_color=ACCENT_EMERALD)

    notes(s16, """Platform SkillGap Analyzer tidak hanya memiliki 7 kueri analitik dasar, melainkan dilengkapi 7 kueri lanjutan untuk operasional produksi:
Kueri 10 adalah Lexical Alias Resolver: graf memanfaatkan simpul :SkillAlias untuk menormalkan input teks bebas seperti 'psql' atau 'py' menjadi nama resmi kanonis 'PostgreSQL' dan 'Python' tanpa regex di backend.
Kueri 12 melakukan audit integritas untuk mendeteksi simpul yatim atau orphan nodes.
Kueri 13 menganalisis Career Pivot: menemukan skill jembatan jika mahasiswa ingin berpindah dari Backend ke Data Analyst.
Dan Kueri 14 menerapkan DETACH DELETE yang aman dari memory leak pointer menggantung.""")

    # ==========================================
    # SLIDE 17: INTEGRASI SISTEM & ARSITEKTUR KODE
    # ==========================================
    s17 = prs.slides.add_slide(blank_layout)
    bg(s17)
    header(s17, "Bagian 5: Integrasi & Implementasi", "Arsitektur Sistem Terintegrasi: Backend, Bolt Protocol & Frontend", "Implementasi berkas backend/app/routes/neo4j_graph.py dan visualizer kanvas interaktif", 17)

    bullet_card(s17, Inches(0.8), Inches(1.65), Inches(5.7), Inches(5.2), "Backend FastAPI & Neo4j Service", [
        "Berkas Utama: backend/app/routes/neo4j_graph.py (872 baris kode, ukuran 41.1 KB).",
        "Endpoint 1 (/neo4j/queries): Menghasilkan kumpulan 9 kueri Cypher resmi lengkap dengan parameter, penjelasan klausanya, dan live preview tabel hasil eksekusi.",
        "Endpoint 2 (/neo4j/graph-data): Mengirim data JSON simpul dan relasi berproperti untuk di-render oleh Canvas visualizer di antarmuka web.",
        "Endpoint 3 (/neo4j/export-cypher): Menyediakan fitur unduh langsung berkas skillgap_knowledge_graph.cypher utuh.",
        "Python Driver (Bolt Protocol): Koneksi TCP biner berkecepatan tinggi via paket neo4j (GraphDatabase.driver) dengan parameterisasi aman ($param) anti-injeksi."
    ], border_color=ACCENT_CYAN, title_color=ACCENT_CYAN)

    bullet_card(s17, Inches(6.8), Inches(1.65), Inches(5.7), Inches(5.2), "Frontend Web SPA & Mobile App", [
        "Tab 5 Khusus: 'Eksplorasi Kueri Graf Neo4j (Cypher)' pada web Single Page Application (frontend/index.html & app.js).",
        "Kanvas Graf Interaktif: Menggunakan HTML5 Canvas API untuk visualisasi simpul lingkaran berwarna: User (Ungu), JobRole (Hijau), Skill Cocok (Biru), Skill Gap (Merah), Resource (Oranye).",
        "Panel Kontrol Fleksibel: Selector Target Karir, Filter Kategori Kueri (Gap & Bukti, Aksi & Metrik, Struktur DDL), dan 9 tombol preset kueri instan.",
        "Editor Kueri & Live Result: Menampilkan kode Cypher dengan sintaks rapi, tombol 'Salin Kueri', tombol 'Unduh Skrip .cypher', serta tabel pratinjau hasil kueri.",
        "Mobile App: Terintegrasi via Expo React Native."
    ], border_color=ACCENT_PURPLE, title_color=ACCENT_PURPLE)

    notes(s17, """Slide ini menunjukkan arsitektur integrasi kode riil proyek kami.
Di sisi backend, seluruh logika kueri dikemas dalam modul 'backend/app/routes/neo4j_graph.py' sepanjang 872 baris kode. Modul ini menyediakan 3 endpoint API utama untuk mengekspor skrip kueri, menyajikan live preview hasil database, dan serialisasi graf untuk kanvas visual.
Di sisi frontend, kami menyediakan Tab 5 'Eksplorasi Kueri Graf Neo4j' yang dilengkapi visualizer Canvas interaktif: simpul dapat ditarik, dilihat relasi berbobotnya, dan kueri Cypher dapat langsung disalin atau diuji secara langsung.""")

    # ==========================================
    # SLIDE 18: KOMPARASI ILMIAH & BENCHMARK
    # ==========================================
    s18 = prs.slides.add_slide(blank_layout)
    bg(s18)
    header(s18, "Bagian 6: Evaluasi Ilmiah & Benchmark", "Komparasi Ilmiah: Neo4j (Cypher) vs Relasional (SQL RDBMS)", "Analisis Execution Plan (EXPLAIN vs PROFILE), penggunaan memori, dan latensi eksekusi", 18)

    headers_cmp = ["Parameter Evaluasi", "Basis Data Relasional (SQL)", "Basis Data Graf (Neo4j)"]
    rows_cmp = [
        ["Paradigma Pemodelan", "Tabel 2D kaku, baris-kolom", "Labeled Property Graph (LPG) alami"],
        ["Kompleksitas Traversal", "O(N log N) per Join Table", "O(k) Index-Free Adjacency (IFA)"],
        ["Skalabilitas Multi-Hop", "Performa anjlok eksponensial", "Konstan, independen ukuran database"],
        ["Atribut pada Relasi", "Wajib membuat Junction Table", "Melekat langsung pada sisi (First-Class)"],
        ["Penelusuran Negasi (Gap)", "LEFT JOIN WHERE NULL / NOT IN", "MATCH WHERE NOT EXISTS (Prune)"],
        ["Eksekusi Matematika", "Nested subquery / Backend Loop", "In-Graph Pipeline Aggregation (WITH)"],
        ["Latensi Eksekusi", "Ratusan milidetik (100 - 350 ms)", "Sub-milidetik (< 8 ms)"]
    ]
    col_w_cmp = [Inches(2.5), Inches(4.5), Inches(4.7)]
    table(s18, Inches(0.8), Inches(1.65), Inches(11.7), Inches(3.2), headers_cmp, rows_cmp, col_w_cmp)

    bullet_card(s18, Inches(0.8), Inches(5.0), Inches(11.7), Inches(1.85), "Analisis Execution Plan (EXPLAIN vs PROFILE)", [
        "Operator NodeUniqueIndexSeek: Membuktikan bahwa titik awal traversal ditemukan seketika dalam waktu O(1) melalui indeks batasan keunikan.",
        "Operator Expand(All): Membuktikan pemanfaatan Index-Free Adjacency di mana traversal menelusuri pointer memori fisik langsung antar simpul.",
        "Nol Operator CartesianProduct: Membuktikan bahwa penggunaan klausa isolasi WITH berhasil mengeliminasi perkalian baris silang di memori.",
        "Efisiensi DbHits: Penggunaan WHERE NOT EXISTS menghemat lebih dari 60% DbHits dibandingkan OPTIONAL MATCH."
    ], border_color=ACCENT_EMERALD, title_color=ACCENT_EMERALD)

    notes(s18, """Bapak/Ibu Dosen penguji, slide ini adalah landasan komparasi ilmiah pembelaan proyek kami.
Tabel komparasi ini merangkum 7 parameter kunci.
Di SQL relasional, melakukan penelusuran berantai membutuhkan 5-6 JOIN tabel dengan kompleksitas O(N log N). Waktu responnya mencapai ratusan milidetik.
Di Neo4j, traversal berjalan via Index-Free Adjacency O(k) dalam skala sub-milidetik (<8 ms).
Selain itu, hasil PROFILE kueri kami membuktikan bahwa operator pertama adalah NodeUniqueIndexSeek O(1), dilanjutkan Expand(All) langsung di RAM, tanpa ada operator CartesianProduct yang membahayakan memori.""")

    # ==========================================
    # SLIDE 19: SESI TANYA JAWAB (10 PERTANYAAN DOSEN)
    # ==========================================
    s19 = prs.slides.add_slide(blank_layout)
    bg(s19)
    header(s19, "Bagian 7: Sidang Tanya Jawab", "Kesiapan Pertahanan Akademik: 10 Pertanyaan Kritis Ujian Dosen", "Strategi pembelaan argumentatif berbasis teori graf, performa memori, dan validitas data", 19)

    qa_left = [
        "1. Mengapa 'WHERE NOT EXISTS' vs 'OPTIONAL MATCH WHERE p IS NULL'? Short-circuit pruning menghentikan traversal begitu 1 match ditemukan, menghemat 60% DbHits memori.",
        "2. Mengapa bobot di relasi dan bukan di simpul Skill? Bobot bersifat kontekstual: Docker berstatus Mandatory (w=2) untuk DevOps, tapi Preferred (w=1) untuk Backend.",
        "3. Risiko Cartesian Product di Kueri 5? Dieliminasi 100% oleh klausa isolasi WITH yang merangkum penyebut menjadi skalar sebelum membuka cabang kedua.",
        "4. Bukti Kueri Sub-Milidetik? Unique constraint menciptakan B-Tree anchor O(1), disusul penelusuran pointer fisik Index-Free Adjacency O(k).",
        "5. Interpretasi In-Degree Centrality? Mengidentifikasi 'Transferable Core Skills' fondasional pasar: Git, SQL, dan REST API."
    ]
    bullet_card(s19, Inches(0.8), Inches(1.65), Inches(5.7), Inches(5.2), "Pertanyaan Kritis 1 s/d 5", qa_left, border_color=ACCENT_CYAN, title_color=ACCENT_CYAN)

    qa_right = [
        "6. Mengapa Simpul Terpisah :SkillAlias? Memungkinkan Text Index O(1) dan atribut bahasa untuk mendukung taksonomi multilingual di masa depan.",
        "7. Pencegahan Duplikasi Data? Menerapkan Idempotensi: UNIQUE constraints di skema dan penggunaan 100% sintaks MERGE menggantikan CREATE.",
        "8. Keunggulan Jaccard dibanding LLM? 100% Deterministik, bebas halusinasi, transparan, dan memenuhi standar Explainable AI (XAI).",
        "9. Penanganan Kasus 'Cold Start'? Klausa OPTIONAL MATCH dan fungsi coalesce() mengembalikan skor 0.0% secara aman tanpa error pembagian nol.",
        "10. Skalabilitas ke 10 Juta Data? Composite Index, pagination SKIP/LIMIT pada kueri pasar, dan sharding database via Neo4j Fabric."
    ]
    bullet_card(s19, Inches(6.8), Inches(1.65), Inches(5.7), Inches(5.2), "Pertanyaan Kritis 6 s/d 10", qa_right, border_color=ACCENT_AMBER, title_color=ACCENT_AMBER)

    notes(s19, """Slide ini adalah rangkuman kesiapan kami menghadapi sesi tanya jawab ujian.
Kami telah mengantisipasi 10 pertanyaan paling tajam yang biasa diujikan dosen pengampu Basis Data Graf:
Mulai dari justifikasi teknis mengapa WHERE NOT EXISTS lebih hemat memori dibanding OPTIONAL MATCH, mengapa bobot diletakkan pada relasi secara kontekstual, jaminan eliminasi Cartesian Product menggunakan klausa WITH, hingga penanganan kasus Cold-Start dan skalabilitas hingga 10 juta data menggunakan composite index dan Neo4j Fabric. Kami siap mempertahankan seluruh keputusan arsitektural ini.""")

    # ==========================================
    # SLIDE 20: KESIMPULAN & PENUTUP
    # ==========================================
    s20 = prs.slides.add_slide(blank_layout)
    bg(s20)
    header(s20, "Bagian 8: Kesimpulan & Penutup", "Kesimpulan Proyek, Dampak Nyata & Rencana Masa Depan", "Pencapaian platform SkillGap Analyzer dan arah pengembangan Knowledge Graph", 20)

    bullet_card(s20, Inches(0.8), Inches(1.65), Inches(5.7), Inches(5.2), "Kesimpulan & Dampak Proyek", [
        "Solusi Alami Berbasis Graf: Kasus skill gap analysis terbukti secara ilmiah merupakan problem Graph Traversal yang paling tepat dimodelkan menggunakan Labeled Property Graph (LPG) Neo4j.",
        "Performa Sub-Milidetik: Penerapan Index-Free Adjacency O(k) dan batasan keunikan DDL memangkas latensi eksekusi kueri hingga di bawah 8 milidetik.",
        "Transparansi Penuh (Anti-Black-Box): Menghadirkan penilaian kompetensi deterministik berbasis bukti nyata (GitHub repositori), menghilangkan bias klaim sepihak pada resume.",
        "Dampak Nyata Tripartit: Mahasiswa mendapat arah belajar objektif, perguruan tinggi mendapat data evaluasi kurikulum, dan industri memperoleh talenta yang kompetensinya terverifikasi."
    ], border_color=ACCENT_EMERALD, title_color=ACCENT_EMERALD)

    bullet_card(s20, Inches(6.8), Inches(1.65), Inches(5.7), Inches(5.2), "Rencana Masa Depan (Future Work)", [
        "1. Integrasi Graph Data Science (GDS): Menerapkan algoritma Node2Vec dan GraphSAGE untuk memprediksi kecocokan karir berbasis representasi vektor topologi graf.",
        "2. Sinkronisasi Real-Time Pasar Global: Mengintegrasikan crawler live job API (Himalayas, GitHub Jobs) secara kontinu ke dalam pipeline ingestion graf.",
        "3. Federasi Ontologi Lintas Perguruan Tinggi: Membangun ontologi standar kurikulum nasional berbasis graf yang dapat diakses antar kampus secara terdesentralisasi.",
        "Sesi Presentasi Selesai: Terima kasih atas perhatian Bapak/Ibu Dosen penguji dan rekan-rekan mahasiswa. Kami membuka sesi tanya jawab dan diskusi."
    ], border_color=ACCENT_CYAN, title_color=ACCENT_CYAN)

    notes(s20, """Sebagai penutup:
Proyek SkillGap Analyzer berhasil membuktikan bahwa Basis Data Graf Neo4j adalah teknologi yang paling unggul, alami, dan efisien untuk menyelesaikan masalah kesenjangan keterampilan kerja.
Dengan arsitektur Labeled Property Graph, Index-Free Adjacency O(k), serta 14 kueri Cypher deterministik, sistem ini memberikan transparansi penuh berbasis bukti portofolio nyata, bukan sekadar janji resume atau algoritma black-box.
Di masa depan, kami berencana memperluas sistem dengan Neo4j Graph Data Science (GDS) dan federasi ontologi kurikulum antar perguruan tinggi.
Terima kasih banyak atas perhatian Bapak/Ibu Dosen penguji dan rekan-rekan sekalian. Kami persilakan jika ada pertanyaan atau tanggapan.""")

    output_path = os.path.abspath("PRESENTASI_SKILLGAP_ANALYZER_NEO4J.pptx")
    prs.save(output_path)
    print(f"Presentation generated successfully: {output_path} (Total 20 Slides)")

if __name__ == "__main__":
    build_presentation()
