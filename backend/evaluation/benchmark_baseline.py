import os
import sys
import json
import time
from typing import List, Dict, Set
from collections import defaultdict

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

from backend.app.engine.normalizer import SkillNormalizer

DATA_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "test_corpus.json")

ALL_SKILL_IDS = [f"SKL-{i:02d}" for i in range(1, 30)]

SKILL_NAMES = {
    "SKL-01": "Python",
    "SKL-02": "FastAPI",
    "SKL-03": "PostgreSQL",
    "SKL-04": "RESTful API",
    "SKL-05": "Git",
    "SKL-06": "OOP",
    "SKL-07": "Authentication (JWT/Bcrypt)",
    "SKL-08": "Docker",
    "SKL-09": "Redis",
    "SKL-10": "Unit Testing (PyTest)",
    "SKL-11": "Database Migration (ORM)",
    "SKL-12": "Linux / Bash",
    "SKL-13": "HTML5",
    "SKL-14": "CSS3",
    "SKL-15": "JavaScript",
    "SKL-16": "React.js",
    "SKL-17": "REST API Client",
    "SKL-18": "Responsive Web Design",
    "SKL-19": "Tailwind CSS",
    "SKL-20": "Unit Testing (Jest)",
    "SKL-21": "State Management",
    "SKL-22": "SQL",
    "SKL-23": "Pandas",
    "SKL-24": "Data Cleaning",
    "SKL-25": "Statistics",
    "SKL-26": "Data Visualization",
    "SKL-27": "NumPy",
    "SKL-28": "Jupyter Notebook",
    "SKL-29": "ETL Basics",
}

# Kamus alias 29 keterampilan kanonis (selaras dengan backend/app/seed.py)
ALIAS_MAP = {
    # Backend (SKL-01 s/d SKL-12)
    "python": "SKL-01", "python3": "SKL-01", "py": "SKL-01", "python programming": "SKL-01", "pemrograman python": "SKL-01", "bahasa python": "SKL-01",
    "fastapi": "SKL-02", "fast api": "SKL-02", "fast-api": "SKL-02", "framework fastapi": "SKL-02",
    "postgresql": "SKL-03", "postgres": "SKL-03", "psql": "SKL-03", "postgre sql": "SKL-03", "pgsql": "SKL-03", "basis data postgres": "SKL-03", "database postgresql": "SKL-03",
    "restful api": "SKL-04", "rest api": "SKL-04", "rest": "SKL-04", "restful web services": "SKL-04", "restful apis": "SKL-04", "rest apis": "SKL-04", "web api": "SKL-04", "web services": "SKL-04",
    "git": "SKL-05", "github": "SKL-05", "gitlab": "SKL-05", "git vcs": "SKL-05", "git version control": "SKL-05", "version control git": "SKL-05", "git repository": "SKL-05",
    "oop": "SKL-06", "object-oriented programming": "SKL-06", "object oriented programming": "SKL-06", "pemrograman berorientasi objek": "SKL-06", "pbo": "SKL-06", "object oriented": "SKL-06",
    "jwt": "SKL-07", "json web token": "SKL-07", "authentication": "SKL-07", "autentikasi": "SKL-07", "oauth2": "SKL-07", "jwt auth": "SKL-07", "password hashing": "SKL-07", "bcrypt": "SKL-07", "otorisasi": "SKL-07", "auth jwt": "SKL-07",
    "docker": "SKL-08", "docker container": "SKL-08", "dockerfile": "SKL-08", "docker-compose": "SKL-08", "containerization": "SKL-08", "kontainerisasi": "SKL-08", "container": "SKL-08",
    "redis": "SKL-09", "redis cache": "SKL-09", "redis caching": "SKL-09", "in-memory database": "SKL-09", "in-memory cache": "SKL-09", "redis database": "SKL-09",
    "pytest": "SKL-10", "unit testing": "SKL-10", "automated testing": "SKL-10", "unit test": "SKL-10", "pengujian unit": "SKL-10", "py-test": "SKL-10", "python unittest": "SKL-10",
    "orm": "SKL-11", "sqlalchemy": "SKL-11", "alembic": "SKL-11", "database migration": "SKL-11", "migrasi database": "SKL-11", "sql alchemy": "SKL-11", "schema migration": "SKL-11",
    "linux": "SKL-12", "bash": "SKL-12", "shell scripting": "SKL-12", "perintah linux": "SKL-12", "unix": "SKL-12", "cli linux": "SKL-12", "terminal linux": "SKL-12", "linux command line": "SKL-12",
    # Frontend (SKL-13 s/d SKL-21)
    "html": "SKL-13", "html5": "SKL-13", "html 5": "SKL-13", "markup html": "SKL-13", "hypertext markup language": "SKL-13",
    "css": "SKL-14", "css3": "SKL-14", "css 3": "SKL-14", "styling css": "SKL-14", "cascading style sheets": "SKL-14",
    "javascript": "SKL-15", "js": "SKL-15", "ecmascript": "SKL-15", "vanilla js": "SKL-15", "es6": "SKL-15", "pemrograman javascript": "SKL-15",
    "react": "SKL-16", "reactjs": "SKL-16", "react.js": "SKL-16", "react js": "SKL-16", "library react": "SKL-16",
    "rest client": "SKL-17", "rest api client": "SKL-17", "fetch api": "SKL-17", "axios": "SKL-17", "api client": "SKL-17", "http client": "SKL-17", "konsumsi api": "SKL-17",
    "responsive web": "SKL-18", "responsive design": "SKL-18", "mobile first": "SKL-18", "rwd": "SKL-18", "responsive web design": "SKL-18", "desain responsif": "SKL-18",
    "tailwind": "SKL-19", "tailwindcss": "SKL-19", "tailwind css": "SKL-19", "framework tailwind": "SKL-19",
    "jest": "SKL-20", "unit testing jest": "SKL-20", "jest testing": "SKL-20", "pengujian jest": "SKL-20", "react testing": "SKL-20",
    "state management": "SKL-21", "redux": "SKL-21", "zustand": "SKL-21", "context api": "SKL-21", "manajemen state": "SKL-21", "redux toolkit": "SKL-21",
    # Data Analyst (SKL-22 s/d SKL-29)
    "sql": "SKL-22", "structured query language": "SKL-22", "sql query": "SKL-22", "query sql": "SKL-22", "sintaks sql": "SKL-22",
    "pandas": "SKL-23", "python pandas": "SKL-23", "dataframe pandas": "SKL-23", "library pandas": "SKL-23",
    "data cleaning": "SKL-24", "pembersihan data": "SKL-24", "data preprocessing": "SKL-24", "data cleansing": "SKL-24", "cleaning data": "SKL-24",
    "statistics": "SKL-25", "statistika": "SKL-25", "descriptive statistics": "SKL-25", "inferential statistics": "SKL-25", "analisis statistik": "SKL-25", "statistik dasar": "SKL-25", "statistik deskriptif": "SKL-25",
    "data visualization": "SKL-26", "visualisasi data": "SKL-26", "seaborn": "SKL-26", "matplotlib": "SKL-26", "tableau": "SKL-26", "power bi": "SKL-26", "chart visual": "SKL-26",
    "numpy": "SKL-27", "python numpy": "SKL-27", "numerical python": "SKL-27", "library numpy": "SKL-27",
    "jupyter": "SKL-28", "jupyter notebook": "SKL-28", "ipynb": "SKL-28", "google colab": "SKL-28", "colab": "SKL-28",
    "etl": "SKL-29", "etl basics": "SKL-29", "extract transform load": "SKL-29", "data pipeline": "SKL-29", "alur etl": "SKL-29",
}

_NORMALIZER = SkillNormalizer(alias_map=ALIAS_MAP)


def extract_skills_baseline(text: str, ignore_negated: bool = False) -> Set[str]:
    """
    Ekstraksi keahlian menggunakan Rule-Based Dictionary Matching.
    - ignore_negated=False: baseline leksikal murni (raw).
    - ignore_negated=True : baseline dengan negation-window guard.
    """
    return set(_NORMALIZER.extract_skills_from_text(text, ignore_negated=ignore_negated))


def calculate_cohen_kappa(corpus: List[Dict], skill_ids: List[str] = ALL_SKILL_IDS) -> float:
    """Menghitung koefisien kesepakatan anotator (Cohen's Kappa) lintas seluruh keputusan biner."""
    agreements = 0
    total = 0
    a_yes = 0
    b_yes = 0

    for item in corpus:
        set_a = set(item["annotator_a_skills"])
        set_b = set(item["annotator_b_skills"])
        for s_id in skill_ids:
            in_a = s_id in set_a
            in_b = s_id in set_b
            if in_a == in_b:
                agreements += 1
            if in_a:
                a_yes += 1
            if in_b:
                b_yes += 1
            total += 1

    po = agreements / total
    p_a_yes = a_yes / total
    p_b_yes = b_yes / total
    pe = (p_a_yes * p_b_yes) + ((1.0 - p_a_yes) * (1.0 - p_b_yes))
    kappa = (po - pe) / (1.0 - pe) if (1.0 - pe) != 0 else 1.0
    return round(kappa, 4)


def run_evaluation(ignore_negated: bool = False):
    with open(DATA_PATH, "r", encoding="utf-8") as f:
        corpus = json.load(f)

    kappa = calculate_cohen_kappa(corpus, ALL_SKILL_IDS)
    total_decisions = len(corpus) * len(ALL_SKILL_IDS)

    print("=" * 84)
    print(f"EVALUASI BASELINE SKILL IDENTIFICATION ({len(corpus)} JD x {len(ALL_SKILL_IDS)} Skills = {total_decisions} Keputusan)")
    print(f"Mode Negation Guard: {'ON' if ignore_negated else 'OFF (Raw Baseline)'}")
    print(f"Inter-Annotator Agreement (Cohen's Kappa): {kappa} (>= 0.75 Target)")
    print("=" * 84)

    total_tp = total_fp = total_fn = 0
    per_skill_metrics = defaultdict(lambda: {"tp": 0, "fp": 0, "fn": 0, "tn": 0})
    error_analysis_fp = []
    error_analysis_fn = []

    t0 = time.perf_counter()
    for doc in corpus:
        doc_id = doc["id"]
        gold = set(doc["gold_truth_skills"])
        pred = extract_skills_baseline(doc["text"], ignore_negated=ignore_negated)

        tp = pred.intersection(gold)
        fp = pred - gold
        fn = gold - pred

        total_tp += len(tp)
        total_fp += len(fp)
        total_fn += len(fn)

        for s_id in ALL_SKILL_IDS:
            in_pred = s_id in pred
            in_gold = s_id in gold
            if in_pred and in_gold:
                per_skill_metrics[s_id]["tp"] += 1
            elif in_pred and not in_gold:
                per_skill_metrics[s_id]["fp"] += 1
            elif not in_pred and in_gold:
                per_skill_metrics[s_id]["fn"] += 1
            else:
                per_skill_metrics[s_id]["tn"] += 1

        for s in sorted(fp):
            error_analysis_fp.append({"doc_id": doc_id, "role": doc.get("role", ""), "skill": SKILL_NAMES[s]})
        for s in sorted(fn):
            error_analysis_fn.append({"doc_id": doc_id, "role": doc.get("role", ""), "skill": SKILL_NAMES[s]})

    elapsed_ms = (time.perf_counter() - t0) * 1000.0
    avg_latency_ms = round(elapsed_ms / len(corpus), 3)

    precision_micro = total_tp / (total_tp + total_fp) if (total_tp + total_fp) > 0 else 0.0
    recall_micro = total_tp / (total_tp + total_fn) if (total_tp + total_fn) > 0 else 0.0
    f1_micro = (2 * precision_micro * recall_micro / (precision_micro + recall_micro)) if (precision_micro + recall_micro) > 0 else 0.0

    precisions, recalls, f1s = [], [], []
    print(f"\n{'ID':<8} {'Nama Keterampilan':<28} {'TP':<4} {'FP':<4} {'FN':<4} {'Precision':<10} {'Recall':<10} {'F1-Score':<10}")
    print("-" * 84)
    for s_id in ALL_SKILL_IDS:
        m = per_skill_metrics[s_id]
        p = m["tp"] / (m["tp"] + m["fp"]) if (m["tp"] + m["fp"]) > 0 else 0.0
        r = m["tp"] / (m["tp"] + m["fn"]) if (m["tp"] + m["fn"]) > 0 else 0.0
        f1 = (2 * p * r / (p + r)) if (p + r) > 0 else 0.0
        precisions.append(p)
        recalls.append(r)
        f1s.append(f1)
        print(f"{s_id:<8} {SKILL_NAMES[s_id]:<28} {m['tp']:<4} {m['fp']:<4} {m['fn']:<4} {p*100:>6.1f}%    {r*100:>6.1f}%    {f1*100:>6.1f}%")

    precision_macro = sum(precisions) / len(precisions)
    recall_macro = sum(recalls) / len(recalls)
    f1_macro = sum(f1s) / len(f1s)

    print("=" * 84)
    print(f"Micro-Average: Precision = {precision_micro*100:.2f}%, Recall = {recall_micro*100:.2f}%, F1-Score = {f1_micro*100:.2f}%")
    print(f"Macro-Average: Precision = {precision_macro*100:.2f}%, Recall = {recall_macro*100:.2f}%, F1-Score = {f1_macro*100:.2f}%")
    print(f"TP={total_tp}, FP={total_fp}, FN={total_fn} | Avg Latency: {avg_latency_ms} ms/doc")
    print("=" * 84)

    results_payload = {
        "method_name": "Rule-Based Baseline (Negation-Guarded)" if ignore_negated else "Rule-Based Baseline (Raw)",
        "total_documents": len(corpus),
        "total_skills": len(ALL_SKILL_IDS),
        "total_decisions": total_decisions,
        "cohen_kappa": kappa,
        "avg_latency_ms": avg_latency_ms,
        "tp": total_tp,
        "fp": total_fp,
        "fn": total_fn,
        "micro_average": {
            "precision": round(precision_micro * 100, 2),
            "recall": round(recall_micro * 100, 2),
            "f1_score": round(f1_micro * 100, 2),
        },
        "macro_average": {
            "precision": round(precision_macro * 100, 2),
            "recall": round(recall_macro * 100, 2),
            "f1_score": round(f1_macro * 100, 2),
        },
        "per_skill": {
            s_id: {
                "name": SKILL_NAMES[s_id],
                "tp": per_skill_metrics[s_id]["tp"],
                "fp": per_skill_metrics[s_id]["fp"],
                "fn": per_skill_metrics[s_id]["fn"],
                "precision": round(precisions[idx] * 100, 2),
                "recall": round(recalls[idx] * 100, 2),
                "f1_score": round(f1s[idx] * 100, 2),
            }
            for idx, s_id in enumerate(ALL_SKILL_IDS)
        },
        "error_analysis": {
            "total_false_positives": total_fp,
            "total_false_negatives": total_fn,
            "false_positives": error_analysis_fp,
            "false_negatives": error_analysis_fn,
        },
    }

    output_path = os.path.join(os.path.dirname(__file__), "..", "data", "baseline_benchmark_results.json")
    with open(output_path, "w", encoding="utf-8") as f_out:
        json.dump(results_payload, f_out, indent=2, ensure_ascii=False)
    print(f"[Benchmark] Hasil evaluasi disimpan di: {output_path}")
    return results_payload


if __name__ == "__main__":
    run_evaluation(ignore_negated=False)
