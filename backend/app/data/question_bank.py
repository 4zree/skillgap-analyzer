"""Aggregator bank soal standar lokal (29 skill kanonis) & generator varian berparameter.

Menyediakan 232 soal terkurasi (8 soal per skill, Level 1-4) serta template soal
dinamis berparameter untuk soal logika kode/query agar saat mengulang tes
pengguna mendapatkan nilai variabel dan kunci jawaban baru.
"""

import random
from typing import Dict, Any, List, Optional
from backend.app.data.questions_backend import BACKEND_QUESTIONS
from backend.app.data.questions_frontend import FRONTEND_QUESTIONS
from backend.app.data.questions_data import DATA_QUESTIONS

CURATED_QUESTIONS: List[Dict[str, Any]] = (
    BACKEND_QUESTIONS + FRONTEND_QUESTIONS + DATA_QUESTIONS
)


def _gen_python_comprehension_variant(rng: random.Random) -> Dict[str, Any]:
    base_nums = sorted(rng.sample([2, 3, 4, 5, 6, 7, 8, 9, 10], 4))
    threshold = base_nums[1]
    mult = rng.choice([2, 3, 4])
    expected = [x * mult for x in base_nums if x > threshold]
    wrong_all = [x * mult for x in base_nums]
    wrong_nofilter_mult = [x for x in base_nums if x > threshold]
    wrong_single = [expected[-1]] if expected else [base_nums[-1] * mult]
    options = [str(expected), str(wrong_all), str(wrong_nofilter_mult), str(wrong_single)]
    # Pastikan semua opsi unik
    if len(set(options)) < 4:
        options[3] = str([x + mult for x in base_nums if x > threshold])

    return {
        "id": f"DYN-SKL-01-L2-{threshold}-{mult}",
        "skill_id": "SKL-01",
        "difficulty_level": 2,
        "question_type": "code_debug",
        "question_text": "Apa hasil output yang dicetak oleh potongan kode Python berikut?",
        "code_snippet": f"nums = {base_nums}\nres = [x * {mult} for x in nums if x > {threshold}]\nprint(res)",
        "options": options,
        "correct_option_index": 0,
        "hint": f"Perhatikan syarat filter 'if x > {threshold}' dievaluasi sebelum perkalian 'x * {mult}'.",
        "explanation": f"List comprehension menyaring elemen lebih besar dari {threshold} ({[x for x in base_nums if x > threshold]}), lalu mengalikan masing-masing dengan {mult} menjadi {expected}.",
        "source": "Dynamic Variant",
    }


def _gen_js_filter_map_variant(rng: random.Random) -> Dict[str, Any]:
    scores = sorted(rng.sample([35, 45, 55, 65, 72, 78, 84, 90], 3))
    cutoff = rng.choice([60, 70])
    bonus = rng.choice([5, 10])
    passed = [s + bonus for s in scores if s >= cutoff]
    if not passed:
        scores[-1] = 85
        passed = [s + bonus for s in scores if s >= cutoff]
    wrong_all = [s + bonus for s in scores]
    wrong_nomap = [s for s in scores if s >= cutoff]
    wrong_sub = [s - bonus for s in scores if s >= cutoff]
    options = [str(passed), str(wrong_all), str(wrong_nomap), str(wrong_sub)]
    if len(set(options)) < 4:
        options[3] = str([passed[0]])

    return {
        "id": f"DYN-SKL-15-L2-{cutoff}-{bonus}",
        "skill_id": "SKL-15",
        "difficulty_level": 2,
        "question_type": "code_debug",
        "question_text": "Apa hasil output yang dicetak ke console oleh kode array JavaScript berikut?",
        "code_snippet": f"const scores = {scores};\nconst passed = scores.filter(s => s >= {cutoff}).map(s => s + {bonus});\nconsole.log(passed);",
        "options": options,
        "correct_option_index": 0,
        "hint": f"`.filter()` menyaring nilai >= {cutoff} dulu, lalu `.map()` menambah {bonus} ke elemen tersisa.",
        "explanation": f"`filter` menyisakan {[s for s in scores if s >= cutoff]}, kemudian `map` menambah {bonus} sehingga menjadi {passed}.",
        "source": "Dynamic Variant",
    }


def _gen_numpy_axis_variant(rng: random.Random) -> Dict[str, Any]:
    a, b, c, d = rng.sample([5, 10, 15, 20, 25, 30, 35, 40], 4)
    axis = rng.choice([0, 1])
    if axis == 0:
        ans = f"[{a + c} {b + d}]"
        other = f"[{a + b} {c + d}]"
        desc = f"kolom 0: {a}+{c}={a + c}, kolom 1: {b}+{d}={b + d}"
    else:
        ans = f"[{a + b} {c + d}]"
        other = f"[{a + c} {b + d}]"
        desc = f"baris 0: {a}+{b}={a + b}, baris 1: {c}+{d}={c + d}"
    total_all = str(a + b + c + d)
    wrong_row0 = f"[{a} {b}]"

    return {
        "id": f"DYN-SKL-27-L2-{axis}-{a}-{d}",
        "skill_id": "SKL-27",
        "difficulty_level": 2,
        "question_type": "code_debug",
        "question_text": f"Apa hasil dari operasi NumPy dengan parameter `axis={axis}` pada matriks `m` berikut?",
        "code_snippet": f"import numpy as np\nm = np.array([[{a}, {b}],\n              [{c}, {d}]])\nprint(m.sum(axis={axis}))",
        "options": [ans, other, total_all, wrong_row0],
        "correct_option_index": 0,
        "hint": "`axis=0` menjumlahkan ke bawah per kolom; `axis=1` menjumlahkan ke samping per baris.",
        "explanation": f"Pada matriks 2D, `axis={axis}` menghasilkan {ans} ({desc}).",
        "source": "Dynamic Variant",
    }


def _gen_sql_rank_variant(rng: random.Random) -> Dict[str, Any]:
    top = rng.choice([95, 92, 90])
    mid = top - rng.choice([5, 8])
    func = rng.choice(["RANK()", "DENSE_RANK()"])
    if func == "RANK()":
        ans = "1, 1, 3"
        other = "1, 1, 2"
        detail = "`RANK()` melompati peringkat setelah angka seri sehingga urutan menjadi 1, 1, 3."
    else:
        ans = "1, 1, 2"
        other = "1, 1, 3"
        detail = "`DENSE_RANK()` tidak menyisakan celah nomor peringkat setelah seri sehingga urutan menjadi 1, 1, 2."

    return {
        "id": f"DYN-SKL-22-L3-{func}-{top}",
        "skill_id": "SKL-22",
        "difficulty_level": 3,
        "question_type": "code_debug",
        "question_text": f"Jika tiga mahasiswa memperoleh skor `({top}, {top}, {mid})`, hasil urutan apa yang dikembalikan oleh `{func} OVER (ORDER BY score DESC)`?",
        "code_snippet": None,
        "options": [ans, other, "1, 2, 3", "1, 2, 2"],
        "correct_option_index": 0,
        "hint": "`RANK()` menyisakan celah nomor setelah nilai kembar, sedangkan `DENSE_RANK()` berurutan rapat tanpa celah.",
        "explanation": detail,
        "source": "Dynamic Variant",
    }


def _gen_fastapi_route_variant(rng: random.Random) -> Dict[str, Any]:
    resource = rng.choice(["projects", "courses", "modules"])
    param = rng.choice(["record_id", "module_id", "course_id"])
    qname = rng.choice(["limit", "offset", "page_size"])
    qdefault = rng.choice([10, 20, 25])
    return {
        "id": f"DYN-SKL-02-L2-{resource}-{qdefault}",
        "skill_id": "SKL-02",
        "difficulty_level": 2,
        "question_type": "scenario",
        "question_text": f"Pada endpoint FastAPI berikut, bagaimana cara FastAPI membaca parameter `{param}` dan `{qname}`?",
        "code_snippet": f"@app.get('/{resource}/{{{param}}}')\ndef get_detail({param}: int, {qname}: int = {qdefault}):\n    return {{'{param}': {param}, '{qname}': {qname}}}",
        "options": [
            f"`{param}` adalah path parameter wajib bertipe integer, sedangkan `{qname}` adalah query parameter opsional dengan default {qdefault}",
            f"Keduanya dibaca dari request body JSON",
            f"`{param}` adalah query parameter dan `{qname}` adalah HTTP header wajib",
            "Keduanya wajib dikirim melalui form-data multipart",
        ],
        "correct_option_index": 0,
        "hint": "Cocokkan nama parameter fungsi dengan placeholder `{...}` pada path decorator.",
        "explanation": f"Karena `{{{param}}}` ada di path URL, FastAPI memperlakukannya sebagai path parameter, sedangkan `{qname}` menjadi query parameter opsional (`?{qname}={qdefault}`).",
        "source": "Dynamic Variant",
    }


def _gen_postgres_limit_offset_variant(rng: random.Random) -> Dict[str, Any]:
    page_size = rng.choice([5, 10, 15, 20])
    page_num = rng.choice([2, 3, 4])
    offset = (page_num - 1) * page_size
    wrong_1 = page_num * page_size
    wrong_2 = max(1, offset - page_size)
    wrong_3 = offset + 1
    return {
        "id": f"DYN-SKL-03-L2-{page_size}-{page_num}",
        "skill_id": "SKL-03",
        "difficulty_level": 2,
        "question_type": "scenario",
        "question_text": f"Pada pagination PostgreSQL dengan ukuran {page_size} baris per halaman, nilai `OFFSET` yang tepat untuk mengambil halaman ke-{page_num} adalah...",
        "code_snippet": f"SELECT id, canonical_name FROM skills\nORDER BY id ASC\nLIMIT {page_size} OFFSET ____;",
        "options": [
            str(offset),
            str(wrong_1),
            str(wrong_2),
            str(wrong_3),
        ],
        "correct_option_index": 0,
        "hint": "Halaman 1 memiliki OFFSET 0. Gunakan rumus `(halaman - 1) * ukuran_halaman`.",
        "explanation": f"Halaman ke-{page_num} melewati {page_num - 1} halaman sebelumnya ({page_num - 1} × {page_size} = {offset} baris), sehingga `OFFSET {offset}` tepat.",
        "source": "Dynamic Variant",
    }


def _gen_rest_status_code_variant(rng: random.Random) -> Dict[str, Any]:
    scenarios = [
        (
            "POST /api/user-skills berhasil menambahkan record skill baru ke database",
            "201 Created",
            ["204 No Content", "403 Forbidden", "304 Not Modified"],
            "Pembuatan resource baru melalui POST secara konvensi REST mengembalikan 201 Created.",
        ),
        (
            "DELETE /api/user-skills/SKL-02 berhasil menghapus skill dan tidak mengembalikan body JSON",
            "204 No Content",
            ["201 Created", "401 Unauthorized", "422 Unprocessable Entity"],
            "Penghapusan resource tanpa payload respons umumnya mengembalikan 204 No Content.",
        ),
        (
            "Pengguna sudah login dengan JWT valid, namun mencoba menghapus item milik pengguna lain sehingga ditolak otorisasi",
            "403 Forbidden",
            ["401 Unauthorized", "201 Created", "502 Bad Gateway"],
            "Identitas sudah terautentikasi tetapi tidak punya hak akses pada resource tersebut -> 403 Forbidden.",
        ),
    ]
    desc, correct, wrongs, expl = rng.choice(scenarios)
    return {
        "id": f"DYN-SKL-04-L2-{correct.split()[0]}",
        "skill_id": "SKL-04",
        "difficulty_level": 2,
        "question_type": "scenario",
        "question_text": f"Dalam perancangan RESTful API, status kode HTTP mana yang paling tepat dikembalikan ketika: {desc}?",
        "code_snippet": None,
        "options": [correct, *wrongs],
        "correct_option_index": 0,
        "hint": "Cocokkan konteksnya: pembuatan resource (2xx), sukses tanpa body (2xx), atau penolakan otorisasi (4xx).",
        "explanation": expl,
        "source": "Dynamic Variant",
    }


def _gen_react_batching_variant(rng: random.Random) -> Dict[str, Any]:
    start = rng.choice([0, 5, 10])
    step = rng.choice([1, 2, 3])
    calls = rng.choice([2, 3])
    use_functional = rng.choice([True, False])
    if use_functional:
        lines = "\n  ".join([f"setCount(prev => prev + {step});" for _ in range(calls)])
        ans = str(start + step * calls)
        wrong_snap = str(start + step)
        expl = f"Functional updater `prev => prev + {step}` mengantrekan {calls} pembaruan berurutan di React sehingga nilai akhir menjadi {start} + {calls}×{step} = {ans}."
    else:
        lines = "\n  ".join([f"setCount(count + {step});" for _ in range(calls)])
        ans = str(start + step)
        wrong_snap = str(start + step * calls)
        expl = f"Tanpa updater function, seluruh panggilan membaca snapshot `count` yang sama ({start}) pada render saat itu, sehingga nilai akhir hanya menjadi {ans}."

    wrong_zero = str(start)
    wrong_extra = str(start + step * (calls + 1))
    return {
        "id": f"DYN-SKL-16-L3-{start}-{step}-{calls}-{int(use_functional)}",
        "skill_id": "SKL-16",
        "difficulty_level": 3,
        "question_type": "code_debug",
        "question_text": f"Jika nilai state awal `count` adalah `{start}` dan handler `handleClick` dipanggil sekali, berapa nilai `count` setelah render selesai?",
        "code_snippet": f"function handleClick() {{\n  {lines}\n}}",
        "options": [ans, wrong_snap, wrong_zero, wrong_extra],
        "correct_option_index": 0,
        "hint": "Perhatikan apakah setter menerima nilai snapshot `count` langsung atau callback `prev => ...`.",
        "explanation": expl,
        "source": "Dynamic Variant",
    }


def _gen_pandas_filter_count_variant(rng: random.Random) -> Dict[str, Any]:
    levels = [rng.randint(1, 4) for _ in range(5)]
    cutoff = rng.choice([2, 3])
    matched_count = sum(1 for v in levels if v >= cutoff)
    options = [str(matched_count)]
    for candidate in [len(levels), sum(1 for v in levels if v > cutoff), sum(1 for v in levels if v < cutoff), 0, 1, 2, 3, 4, 5]:
        s = str(candidate)
        if s not in options:
            options.append(s)
        if len(options) == 4:
            break

    return {
        "id": f"DYN-SKL-23-L2-{cutoff}-{'-'.join(map(str, levels))}",
        "skill_id": "SKL-23",
        "difficulty_level": 2,
        "question_type": "code_debug",
        "question_text": "Berapa jumlah baris yang dicetak oleh potongan kode Pandas berikut?",
        "code_snippet": f"import pandas as pd\ndf = pd.DataFrame({{'level': {levels}}})\nprint(len(df[df['level'] >= {cutoff}]))",
        "options": options,
        "correct_option_index": 0,
        "hint": f"Hitung berapa banyak angka pada list {levels} yang bernilai lebih besar atau sama dengan {cutoff}.",
        "explanation": f"Boolean mask `df['level'] >= {cutoff}` bernilai True pada {matched_count} elemen dari {levels}, sehingga `len(...)` mencetak {matched_count}.",
        "source": "Dynamic Variant",
    }


def _gen_stats_pvalue_variant(rng: random.Random) -> Dict[str, Any]:
    alpha = rng.choice([0.05, 0.01])
    significant = rng.choice([True, False])
    if significant:
        pval = round(alpha * rng.uniform(0.2, 0.7), 3)
        ans = f"Tolak H0 karena p-value ({pval}) <= alpha ({alpha}); perbedaan signifikan secara statistik"
        wrong1 = f"Terima H0 karena p-value ({pval}) lebih kecil dari alpha ({alpha})"
        expl = f"Karena p-value ({pval}) <= alpha ({alpha}), bukti statistik cukup kuat untuk menolak H0."
    else:
        pval = round(alpha + rng.uniform(0.04, 0.25), 3)
        ans = f"Gagal menolak H0 karena p-value ({pval}) > alpha ({alpha}); belum ada bukti cukup untuk perbedaan signifikan"
        wrong1 = f"Tolak H0 karena p-value ({pval}) lebih besar dari alpha ({alpha})"
        expl = f"Karena p-value ({pval}) > alpha ({alpha}), peluang hasil terjadi secara kebetulan masih tinggi sehingga gagal menolak H0."

    return {
        "id": f"DYN-SKL-25-L2-{alpha}-{pval}",
        "skill_id": "SKL-25",
        "difficulty_level": 2,
        "question_type": "scenario",
        "question_text": f"Dalam uji A/B testing dengan tingkat signifikansi alpha = {alpha}, diperoleh `p-value = {pval}`. Keputusan statistik yang benar adalah...",
        "code_snippet": None,
        "options": [
            ans,
            wrong1,
            "Pasti terjadi bug karena p-value harus bernilai tepat 1.0",
            "Desain baru otomatis menaikkan konversi sebesar 100%",
        ],
        "correct_option_index": 0,
        "hint": "Aturan keputusan uji hipotesis: tolak H0 hanya jika `p-value <= alpha`.",
        "explanation": expl,
        "source": "Dynamic Variant",
    }


PARAMETERIZED_GENERATORS = {
    ("SKL-01", 2): _gen_python_comprehension_variant,
    ("SKL-02", 2): _gen_fastapi_route_variant,
    ("SKL-03", 2): _gen_postgres_limit_offset_variant,
    ("SKL-04", 2): _gen_rest_status_code_variant,
    ("SKL-15", 2): _gen_js_filter_map_variant,
    ("SKL-16", 3): _gen_react_batching_variant,
    ("SKL-22", 3): _gen_sql_rank_variant,
    ("SKL-23", 2): _gen_pandas_filter_count_variant,
    ("SKL-25", 2): _gen_stats_pvalue_variant,
    ("SKL-27", 2): _gen_numpy_axis_variant,
}


def maybe_generate_parameterized_variant(
    skill_id: str,
    difficulty_level: int,
    rng: Optional[random.Random] = None,
) -> Optional[Dict[str, Any]]:
    """Menghasilkan soal berparameter dinamis jika tersedia untuk (skill_id, difficulty_level)."""
    gen = PARAMETERIZED_GENERATORS.get((skill_id, difficulty_level))
    if not gen:
        return None
    return gen(rng or random.Random())
