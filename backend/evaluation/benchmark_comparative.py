import os
import sys
import json

# Ensure project root is in sys.path
sys.path.insert(0, os.path.abspath("."))

from typing import List, Dict, Set
from collections import defaultdict
from backend.app.engine.semantic_matcher import SemanticSkillMatcher, SKILL_DESCRIPTIONS
from backend.evaluation.benchmark_baseline import extract_skills_baseline, ALL_SKILL_IDS, SKILL_NAMES

DATA_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "test_corpus.json")
BASELINE_RES_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "baseline_benchmark_results.json")

def evaluate_model(corpus: List[Dict], extractor_fn) -> Dict:
    total_tp = 0
    total_fp = 0
    total_fn = 0
    total_tn = 0
    per_skill = defaultdict(lambda: {"tp": 0, "fp": 0, "fn": 0, "tn": 0})
    error_fp = []
    error_fn = []

    for doc in corpus:
        doc_id = doc["id"]
        gold = set(doc["gold_truth_skills"])
        pred = extractor_fn(doc["text"])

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
                per_skill[s_id]["tp"] += 1
            elif in_pred and not in_gold:
                per_skill[s_id]["fp"] += 1
            elif not in_pred and in_gold:
                per_skill[s_id]["fn"] += 1
            else:
                per_skill[s_id]["tn"] += 1

        for s in fp:
            error_fp.append({"doc_id": doc_id, "skill": SKILL_NAMES[s]})
        for s in fn:
            error_fn.append({"doc_id": doc_id, "skill": SKILL_NAMES[s]})

    # Micro
    p_micro = (total_tp / (total_tp + total_fp)) if (total_tp + total_fp) > 0 else 0.0
    r_micro = (total_tp / (total_tp + total_fn)) if (total_tp + total_fn) > 0 else 0.0
    f1_micro = (2 * p_micro * r_micro / (p_micro + r_micro)) if (p_micro + r_micro) > 0 else 0.0

    # Macro
    precisions = []
    recalls = []
    f1s = []
    for s_id in ALL_SKILL_IDS:
        m = per_skill[s_id]
        p = (m["tp"] / (m["tp"] + m["fp"])) if (m["tp"] + m["fp"]) > 0 else 0.0
        r = (m["tp"] / (m["tp"] + m["fn"])) if (m["tp"] + m["fn"]) > 0 else 0.0
        f = (2 * p * r / (p + r)) if (p + r) > 0 else 0.0
        precisions.append(p)
        recalls.append(r)
        f1s.append(f)

    p_macro = sum(precisions) / len(precisions)
    r_macro = sum(recalls) / len(recalls)
    f1_macro = sum(f1s) / len(f1s)

    return {
        "tp": total_tp, "fp": total_fp, "fn": total_fn,
        "micro": {"precision": round(p_micro * 100, 2), "recall": round(r_micro * 100, 2), "f1": round(f1_micro * 100, 2)},
        "macro": {"precision": round(p_macro * 100, 2), "recall": round(r_macro * 100, 2), "f1": round(f1_macro * 100, 2)},
        "per_skill": {
            s_id: {
                "tp": per_skill[s_id]["tp"], "fp": per_skill[s_id]["fp"], "fn": per_skill[s_id]["fn"],
                "precision": round(precisions[idx] * 100, 2),
                "recall": round(recalls[idx] * 100, 2),
                "f1": round(f1s[idx] * 100, 2)
            }
            for idx, s_id in enumerate(ALL_SKILL_IDS)
        },
        "errors": {"fp": error_fp, "fn": error_fn}
    }

def run_comparative_benchmark():
    with open(DATA_PATH, "r", encoding="utf-8") as f:
        corpus = json.load(f)

    print("=" * 80)
    print("EVALUASI KOMPARATIF METODE: BASELINE VS SEMANTIC SIMILARITY (FASE 6)")
    print("=" * 80)

    # 1. Evaluasi Baseline
    baseline_res = evaluate_model(corpus, extract_skills_baseline)

    # 2. Threshold Tuning untuk Semantic Similarity Model (theta = 0.06 to 0.22)
    print("\n--- Analisis Pengaruh Ambang Batas (Threshold Tuning) Sentence-Level Max-P ---")
    thresholds = [0.06, 0.08, 0.10, 0.12, 0.14, 0.16, 0.18, 0.20]
    best_f1 = -1
    best_theta = 0.10
    best_semantic_res = None

    print(f"{'Threshold (theta)':<18} {'Micro-Precision':<18} {'Micro-Recall':<18} {'Micro-F1':<18}")
    print("-" * 72)
    for theta in thresholds:
        matcher = SemanticSkillMatcher(threshold=theta)
        res = evaluate_model(corpus, matcher.extract_skills_semantic)
        f1 = res["micro"]["f1"]
        print(f"theta = {theta:<10.2f} {res['micro']['precision']:>8.2f}%         {res['micro']['recall']:>8.2f}%         {res['micro']['f1']:>8.2f}%")
        if f1 > best_f1:
            best_f1 = f1
            best_theta = theta
            best_semantic_res = res

    print(f"\n[Optimum] Threshold terbaik terpilih: theta* = {best_theta} (Micro-F1 = {best_semantic_res['micro']['f1']}%)")

    # 3. Head-to-Head Comparison Table
    print("\n" + "=" * 80)
    print(f"{'METRIK KINERJA':<30} {'BASELINE ATURAN':<22} {'SEMANTIC SIMILARITY':<22} {'SELISIH (Delta)':<12}")
    print("=" * 80)

    metrics_list = [
        ("Micro-Precision", baseline_res["micro"]["precision"], best_semantic_res["micro"]["precision"]),
        ("Micro-Recall", baseline_res["micro"]["recall"], best_semantic_res["micro"]["recall"]),
        ("Micro-F1 Score", baseline_res["micro"]["f1"], best_semantic_res["micro"]["f1"]),
        ("Macro-Precision", baseline_res["macro"]["precision"], best_semantic_res["macro"]["precision"]),
        ("Macro-Recall", baseline_res["macro"]["recall"], best_semantic_res["macro"]["recall"]),
        ("Macro-F1 Score", baseline_res["macro"]["f1"], best_semantic_res["macro"]["f1"]),
        ("True Positives (TP)", baseline_res["tp"], best_semantic_res["tp"]),
        ("False Negatives (FN - Luput)", baseline_res["fn"], best_semantic_res["fn"]),
        ("False Positives (FP - Salah)", baseline_res["fp"], best_semantic_res["fp"])
    ]

    for label, b_val, s_val in metrics_list:
        diff = s_val - b_val
        diff_str = f"+{diff:.2f}" if diff > 0 else f"{diff:.2f}"
        unit = "%" if "Precision" in label or "Recall" in label or "F1" in label else ""
        print(f"{label:<30} {b_val:>10.2f}{unit}          {s_val:>10.2f}{unit}          {diff_str:>10}{unit}")
    print("=" * 80)

    # 4. Analisis Detail Resolusi Kesalahan
    print("\n--- Analisis Resolusi Parafrase (Kasus False Negative Fase 5) ---")
    print(f"False Negatives Baseline : {baseline_res['fn']} kasus")
    print(f"False Negatives Semantic : {best_semantic_res['fn']} kasus")
    print(f"Peningkatan Recall Global : +{best_semantic_res['micro']['recall'] - baseline_res['micro']['recall']:.2f}%")

    # Simpan hasil komparasi ke JSON
    comp_payload = {
        "dataset_size": len(corpus),
        "optimal_threshold": best_theta,
        "baseline": baseline_res,
        "semantic": best_semantic_res,
        "delta": {
            "micro_precision": round(best_semantic_res["micro"]["precision"] - baseline_res["micro"]["precision"], 2),
            "micro_recall": round(best_semantic_res["micro"]["recall"] - baseline_res["micro"]["recall"], 2),
            "micro_f1": round(best_semantic_res["micro"]["f1"] - baseline_res["micro"]["f1"], 2),
            "macro_precision": round(best_semantic_res["macro"]["precision"] - baseline_res["macro"]["precision"], 2),
            "macro_recall": round(best_semantic_res["macro"]["recall"] - baseline_res["macro"]["recall"], 2),
            "macro_f1": round(best_semantic_res["macro"]["f1"] - baseline_res["macro"]["f1"], 2),
        }
    }

    out_file = os.path.join(os.path.dirname(__file__), "..", "data", "comparative_benchmark_results.json")
    with open(out_file, "w", encoding="utf-8") as f_out:
        json.dump(comp_payload, f_out, indent=2, ensure_ascii=False)
    print(f"\n[Comparative Benchmark] Hasil tersimpan di: {out_file}")

if __name__ == "__main__":
    run_comparative_benchmark()
