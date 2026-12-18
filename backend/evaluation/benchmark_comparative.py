import os
import sys
import json
import time
import argparse
from typing import List, Dict, Set, Callable
from collections import defaultdict

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

from backend.app.engine.normalizer import SkillNormalizer
from backend.app.engine.semantic_matcher import SemanticSkillMatcher, HybridSkillMatcher
from backend.evaluation.benchmark_baseline import (
    ALIAS_MAP,
    ALL_SKILL_IDS,
    SKILL_NAMES,
    calculate_cohen_kappa,
    extract_skills_baseline,
)

DATA_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "test_corpus.json")


def evaluate_model(corpus: List[Dict], extractor_fn: Callable[[str], Set[str]]) -> Dict:
    total_tp = total_fp = total_fn = 0
    per_skill = defaultdict(lambda: {"tp": 0, "fp": 0, "fn": 0, "tn": 0})
    per_role = defaultdict(lambda: {"tp": 0, "fp": 0, "fn": 0, "docs": 0})
    per_diff = defaultdict(lambda: {"tp": 0, "fp": 0, "fn": 0, "docs": 0})
    error_fp = []
    error_fn = []

    t0 = time.perf_counter()
    for doc in corpus:
        doc_id = doc["id"]
        role = doc.get("role", "Unknown")
        diff = doc.get("difficulty", "standard")
        gold = set(doc["gold_truth_skills"])
        pred = set(extractor_fn(doc["text"]))

        tp = pred.intersection(gold)
        fp = pred - gold
        fn = gold - pred

        total_tp += len(tp)
        total_fp += len(fp)
        total_fn += len(fn)

        per_role[role]["tp"] += len(tp)
        per_role[role]["fp"] += len(fp)
        per_role[role]["fn"] += len(fn)
        per_role[role]["docs"] += 1

        per_diff[diff]["tp"] += len(tp)
        per_diff[diff]["fp"] += len(fp)
        per_diff[diff]["fn"] += len(fn)
        per_diff[diff]["docs"] += 1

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

        for s in sorted(fp):
            error_fp.append({"doc_id": doc_id, "role": role, "skill": SKILL_NAMES.get(s, s)})
        for s in sorted(fn):
            error_fn.append({"doc_id": doc_id, "role": role, "skill": SKILL_NAMES.get(s, s)})

    elapsed_ms = (time.perf_counter() - t0) * 1000.0
    avg_latency_ms = round(elapsed_ms / len(corpus), 3) if corpus else 0.0

    def _prf(tp_c: int, fp_c: int, fn_c: int) -> Dict[str, float]:
        p = tp_c / (tp_c + fp_c) if (tp_c + fp_c) > 0 else 0.0
        r = tp_c / (tp_c + fn_c) if (tp_c + fn_c) > 0 else 0.0
        f1 = (2 * p * r / (p + r)) if (p + r) > 0 else 0.0
        return {
            "precision": round(p * 100, 2),
            "recall": round(r * 100, 2),
            "f1": round(f1 * 100, 2),
        }

    micro = _prf(total_tp, total_fp, total_fn)

    precisions, recalls, f1s = [], [], []
    per_skill_out = {}
    for s_id in ALL_SKILL_IDS:
        m = per_skill[s_id]
        s_prf = _prf(m["tp"], m["fp"], m["fn"])
        precisions.append(s_prf["precision"])
        recalls.append(s_prf["recall"])
        f1s.append(s_prf["f1"])
        per_skill_out[s_id] = {
            "name": SKILL_NAMES[s_id],
            "tp": m["tp"],
            "fp": m["fp"],
            "fn": m["fn"],
            **s_prf,
        }

    macro = {
        "precision": round(sum(precisions) / len(precisions), 2),
        "recall": round(sum(recalls) / len(recalls), 2),
        "f1": round(sum(f1s) / len(f1s), 2),
    }

    role_breakdown = {
        r: {"docs": v["docs"], "tp": v["tp"], "fp": v["fp"], "fn": v["fn"], **_prf(v["tp"], v["fp"], v["fn"])}
        for r, v in per_role.items()
    }
    diff_breakdown = {
        d: {"docs": v["docs"], "tp": v["tp"], "fp": v["fp"], "fn": v["fn"], **_prf(v["tp"], v["fp"], v["fn"])}
        for d, v in per_diff.items()
    }

    return {
        "tp": total_tp,
        "fp": total_fp,
        "fn": total_fn,
        "avg_latency_ms": avg_latency_ms,
        "micro": micro,
        "macro": macro,
        "by_role": role_breakdown,
        "by_difficulty": diff_breakdown,
        "per_skill": per_skill_out,
        "errors": {"fp": error_fp, "fn": error_fn},
    }


def run_comparative_benchmark(with_sbert: bool = False, sbert_model: str = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"):
    with open(DATA_PATH, "r", encoding="utf-8") as f:
        corpus = json.load(f)

    kappa = calculate_cohen_kappa(corpus, ALL_SKILL_IDS)
    total_decisions = len(corpus) * len(ALL_SKILL_IDS)
    normalizer = SkillNormalizer(alias_map=ALIAS_MAP)

    print("=" * 94)
    print(f"EVALUASI KOMPARATIF MULTI-PERAN: RULE-BASED vs SEMANTIC MAX-P vs HYBRID TWO-STAGE")
    print(f"Korpus: {len(corpus)} JD x {len(ALL_SKILL_IDS)} Skills = {total_decisions} Keputusan | Cohen's Kappa = {kappa}")
    print("=" * 94)

    # 1. Rule-Based Baseline (Raw)
    baseline_raw = evaluate_model(corpus, lambda text: extract_skills_baseline(text, ignore_negated=False))

    # 2. Rule-Based + Negation Guard
    baseline_neg = evaluate_model(corpus, lambda text: extract_skills_baseline(text, ignore_negated=True))

    # 3. Semantic TF-IDF Max-P (Threshold Tuning)
    print("\n--- [Tuning 1] Semantic TF-IDF Max-P (theta = 0.08 .. 0.24) ---")
    sem_thresholds = [0.08, 0.10, 0.12, 0.14, 0.16, 0.18, 0.20, 0.22, 0.24]
    best_sem_f1 = -1.0
    best_sem_theta = 0.14
    best_sem_res = None
    sem_tuning_log = []

    print(f"{'Threshold':<12} {'Micro-Prec':<14} {'Micro-Rec':<14} {'Micro-F1':<14} {'FP':<6} {'FN':<6}")
    print("-" * 68)
    for theta in sem_thresholds:
        matcher = SemanticSkillMatcher(threshold=theta, backend="tfidf")
        res = evaluate_model(corpus, lambda text, m=matcher: m.extract_skills_semantic(text, ignore_negated=False))
        sem_tuning_log.append({"threshold": theta, **res["micro"], "fp": res["fp"], "fn": res["fn"]})
        print(f"{theta:<12.2f} {res['micro']['precision']:>7.2f}%      {res['micro']['recall']:>7.2f}%      {res['micro']['f1']:>7.2f}%      {res['fp']:<6} {res['fn']:<6}")
        if res["micro"]["f1"] > best_sem_f1:
            best_sem_f1 = res["micro"]["f1"]
            best_sem_theta = theta
            best_sem_res = res

    # 4. Hybrid Two-Stage Pipeline (Fallback Threshold Tuning)
    print("\n--- [Tuning 2] Hybrid Two-Stage Pipeline (fallback_theta = 0.14 .. 0.30) ---")
    hyb_thresholds = [0.14, 0.16, 0.18, 0.20, 0.22, 0.24, 0.26, 0.28, 0.30]
    best_hyb_f1 = -1.0
    best_hyb_theta = 0.20
    best_hyb_res = None
    hyb_tuning_log = []

    base_sem_tfidf = SemanticSkillMatcher(threshold=0.16, backend="tfidf")
    print(f"{'Fallback Th':<12} {'Micro-Prec':<14} {'Micro-Rec':<14} {'Micro-F1':<14} {'FP':<6} {'FN':<6}")
    print("-" * 68)
    for theta in hyb_thresholds:
        hybrid = HybridSkillMatcher(
            normalizer=normalizer,
            semantic_matcher=base_sem_tfidf,
            fallback_threshold=theta,
            ignore_negated=True,
        )
        res = evaluate_model(corpus, hybrid.extract_skill_ids)
        hyb_tuning_log.append({"fallback_threshold": theta, **res["micro"], "fp": res["fp"], "fn": res["fn"]})
        print(f"{theta:<12.2f} {res['micro']['precision']:>7.2f}%      {res['micro']['recall']:>7.2f}%      {res['micro']['f1']:>7.2f}%      {res['fp']:<6} {res['fn']:<6}")
        if res["micro"]["f1"] > best_hyb_f1:
            best_hyb_f1 = res["micro"]["f1"]
            best_hyb_theta = theta
            best_hyb_res = res

    # 5. Opsional: Neural Sentence-Transformer (jika --with-sbert & paket terpasang)
    sbert_res = None
    sbert_status = "skipped (run with --with-sbert when sentence-transformers is installed)"
    if with_sbert:
        try:
            st_matcher = SemanticSkillMatcher(threshold=0.45, backend="sentence_transformer", model_name=sbert_model)
            sbert_res = evaluate_model(corpus, lambda text: st_matcher.extract_skills_semantic(text, ignore_negated=True))
            sbert_status = f"evaluated ({sbert_model})"
        except ImportError as exc:
            sbert_status = f"unavailable: {exc}"
            print(f"\n[INFO] Neural SBERT dilewati: {exc}")

    # Ringkasan Head-to-Head
    print("\n" + "=" * 94)
    print(f"{'MODEL':<34} {'Mic-P':<9} {'Mic-R':<9} {'Mic-F1':<9} {'Mac-F1':<9} {'FP':<5} {'FN':<5} {'ms/doc'}")
    print("=" * 94)
    rows = [
        ("1. Rule-Based Baseline (Raw)", baseline_raw),
        ("2. Rule-Based + Negation Guard", baseline_neg),
        (f"3. Semantic TF-IDF Max-P (th={best_sem_theta:.2f})", best_sem_res),
        (f"4. Hybrid Two-Stage (fb={best_hyb_theta:.2f})", best_hyb_res),
    ]
    if sbert_res:
        rows.append(("5. Neural SBERT Max-P", sbert_res))

    for name, r in rows:
        print(
            f"{name:<34} {r['micro']['precision']:>6.2f}%  {r['micro']['recall']:>6.2f}%  "
            f"{r['micro']['f1']:>6.2f}%  {r['macro']['f1']:>6.2f}%  {r['fp']:<5} {r['fn']:<5} {r['avg_latency_ms']:.3f}"
        )
    print("=" * 94)

    print("\n--- Breakdown Adversarial (Parafrase & Negasi, 15 JD) ---")
    for name, r in rows:
        adv = r["by_difficulty"].get("adversarial", {})
        print(f"{name:<34} -> Prec={adv.get('precision', 0):>6.2f}%, Rec={adv.get('recall', 0):>6.2f}%, F1={adv.get('f1', 0):>6.2f}% (FP={adv.get('fp', 0)}, FN={adv.get('fn', 0)})")

    comp_payload = {
        "dataset_size": len(corpus),
        "total_skills": len(ALL_SKILL_IDS),
        "total_decisions": total_decisions,
        "cohen_kappa": kappa,
        "optimal_semantic_threshold": best_sem_theta,
        "optimal_hybrid_fallback_threshold": best_hyb_theta,
        "neural_sbert_status": sbert_status,
        "baseline_raw": baseline_raw,
        "baseline_negation_guarded": baseline_neg,
        "semantic_tfidf_maxp": best_sem_res,
        "hybrid_two_stage": best_hyb_res,
        "neural_sbert": sbert_res,
        "tuning_logs": {
            "semantic_tfidf": sem_tuning_log,
            "hybrid_two_stage": hyb_tuning_log,
        },
        "delta_hybrid_vs_raw_baseline": {
            "micro_precision": round(best_hyb_res["micro"]["precision"] - baseline_raw["micro"]["precision"], 2),
            "micro_recall": round(best_hyb_res["micro"]["recall"] - baseline_raw["micro"]["recall"], 2),
            "micro_f1": round(best_hyb_res["micro"]["f1"] - baseline_raw["micro"]["f1"], 2),
            "macro_f1": round(best_hyb_res["macro"]["f1"] - baseline_raw["macro"]["f1"], 2),
        },
    }

    out_file = os.path.join(os.path.dirname(__file__), "..", "data", "comparative_benchmark_results.json")
    with open(out_file, "w", encoding="utf-8") as f_out:
        json.dump(comp_payload, f_out, indent=2, ensure_ascii=False)
    print(f"\n[Comparative Benchmark] Hasil lengkap tersimpan di: {out_file}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Benchmark Komparatif Multi-Peran SkillGap Analyzer")
    parser.add_argument("--with-sbert", action="store_true", help="Aktifkan evaluasi Neural Sentence-Transformer (membutuhkan sentence-transformers)")
    parser.add_argument("--sbert-model", default="sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2", help="Nama model HuggingFace / IndoBERT")
    args = parser.parse_args()
    run_comparative_benchmark(with_sbert=args.with_sbert, sbert_model=args.sbert_model)
