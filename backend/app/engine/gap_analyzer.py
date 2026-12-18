from dataclasses import dataclass
from typing import List, Dict, Any, Optional
from backend.app.engine.semantic_matcher import SemanticSkillMatcher

@dataclass
class GapAnalysisDetail:
    skill_id: str
    canonical_name: str
    category: str
    result_status: str       # 'Matched' | 'Missing Gap' | 'Needs Verification'
    user_level: int
    required_importance: str # 'Mandatory' | 'Preferred'
    weight: int
    priority_level: str      # 'High' | 'Medium' | 'Low' | 'None'
    explanation: str
    evidence_url: Optional[str] = None
    verification_status: Optional[str] = None
    claimed_level: Optional[int] = None
    tested_level: Optional[int] = None

    @property
    def status(self) -> str:
        return self.result_status

@dataclass
class GapAnalysisResult:
    simple_coverage: float
    weighted_coverage: float
    total_matched: int
    total_gaps: int
    method_used: str
    details: List[GapAnalysisDetail]
    matched_weight: int = 0
    total_weight: int = 0
    mandatory_count: int = 0
    preferred_count: int = 0
    coverage_breakdown: Optional[Dict[str, Any]] = None

def evaluate_skill_gap(
    required_skills: List[Dict[str, Any]], 
    user_skills: List[Dict[str, Any]],
    method_name: str = "Rule-Based Baseline"
) -> GapAnalysisResult:
    """
    Menghitung kesenjangan kompetensi secara deterministik dan transparan.
    Mendukung perbandingan metode:
    1. 'Rule-Based Baseline' (Kamus aturan & normalisasi)
    2. 'Semantic Similarity' (Sentence-Level Max-P Embeddings sebagai petunjuk semantik)
    3. 'Hybrid Matching' (Aturan presisi tinggi + Semantic hint fallback)
    """
    user_map = {us["skill_id"]: us for us in user_skills}

    # Jika mode Semantic / Hybrid dipilih dan user memiliki catatan pengalaman, ekstrak petunjuk semantik
    semantic_hints = set()
    if method_name in ("Semantic Similarity", "Hybrid Matching"):
        combined_notes = " . ".join(
            us.get("experience_notes", "").strip()
            for us in user_skills
            if us.get("experience_notes") and us.get("experience_notes").strip()
        )
        if combined_notes:
            matcher = SemanticSkillMatcher()
            semantic_hints = matcher.extract_skills_semantic(combined_notes)
    
    total_required = len(required_skills)
    matched_count = 0
    total_weight = 0
    matched_weight = 0
    details: List[GapAnalysisDetail] = []
    
    for req in required_skills:
        s_id = req["skill_id"]
        c_name = req["canonical_name"]
        cat = req.get("category", "General")
        importance = req["importance_type"] # 'Mandatory' atau 'Preferred'
        weight = req.get("weight", 2 if importance == "Mandatory" else 1)
        total_weight += weight
        
        user_data = user_map.get(s_id)
        claimed_level = user_data["self_assessed_level"] if user_data else 0
        tested_level = user_data.get("tested_level") if user_data else None
        # Opsi 2: Jika sudah ada hasil Tes Verifikasi, gunakan tested_level sebagai level efektif
        user_level = tested_level if (user_data and tested_level is not None) else claimed_level
        evidence_url = user_data.get("evidence_url") if user_data else None
        has_evidence = bool(evidence_url and evidence_url.strip())
        raw_verif = user_data.get("verification_status") if user_data else None
        verification_status = raw_verif or ("Evidence-Backed" if has_evidence else ("Self-Reported" if user_data else "None"))
        
        # Evaluasi Status & Prioritas Berdasarkan Matriks Baku
        if user_level >= 2:
            result_status = "Matched"
            priority_level = "None"
            matched_count += 1
            matched_weight += weight
            if verification_status == "Verified":
                evidence_str = " (terverifikasi bukti GitHub)"
            elif has_evidence or verification_status == "Evidence-Backed":
                evidence_str = " (dengan bukti portofolio)"
            else:
                evidence_str = " (klaim mandiri)"

            if tested_level is not None:
                if tested_level < claimed_level:
                    explanation = (
                        f"Klaim awal Anda Level {claimed_level}, hasil tes pemahaman terverifikasi di Level {tested_level}. "
                        f"Memenuhi standar minimal praktisi untuk {c_name}."
                    )
                elif claimed_level < 2 <= tested_level:
                    explanation = (
                        f"Klaim awal Level {claimed_level} untuk {c_name} berhasil ditingkatkan melalui Tes Verifikasi "
                        f"menjadi Level {tested_level} (Terverifikasi Tes)."
                    )
                else:
                    explanation = (
                        f"Keahlian {c_name} terverifikasi melalui Tes Pemahaman pada Level {tested_level}{evidence_str}."
                    )
            else:
                explanation = f"Keahlian {c_name} telah dikuasai pada Level {user_level}{evidence_str}."
        elif user_level == 1:
            result_status = "Needs Verification"
            priority_level = "High" if importance == "Mandatory" else "Medium"
            if tested_level is not None and claimed_level >= 2:
                explanation = (
                    f"Anda mengklaim Level {claimed_level} untuk {c_name}, namun hasil Tes Verifikasi menunjukkan Level 1 "
                    f"(hanya konsep). Pelajari modul di Tab 4 lalu lakukan Uji Verifikasi ulang."
                )
            elif tested_level is not None:
                explanation = (
                    f"Hasil Tes Verifikasi menunjukkan Level 1 untuk {c_name}. Perlu pendalaman materi di Tab 4 "
                    f"dan uji ulang untuk mencapai level praktisi."
                )
            else:
                explanation = f"Anda mencatat Level 1 (hanya konsep) untuk {c_name}. Perlu latihan mandiri atau mini proyek untuk mencapai level praktisi."
        else: # user_level == 0 (Belum tercatat)
            result_status = "Missing Gap"
            priority_level = "High" if importance == "Mandatory" else "Medium"
            explanation = f"Kompetensi {importance.lower()} {c_name} belum tercatat dalam profil Anda."
            if s_id in semantic_hints:
                explanation += " [Petunjuk Semantik: terdeteksi indikasi relevan pada catatan pengalaman Anda.]"
            
        details.append(GapAnalysisDetail(
            skill_id=s_id,
            canonical_name=c_name,
            category=cat,
            result_status=result_status,
            user_level=user_level,
            required_importance=importance,
            weight=weight,
            priority_level=priority_level,
            explanation=explanation,
            evidence_url=evidence_url,
            verification_status=verification_status,
            claimed_level=claimed_level if user_data else None,
            tested_level=tested_level,
        ))
        
    # Perhitungan Skor Cakupan Transparan (Mencegah Division by Zero)
    simple_coverage = (matched_count / total_required * 100.0) if total_required > 0 else 0.0
    weighted_coverage = (matched_weight / total_weight * 100.0) if total_weight > 0 else 0.0
    
    mandatory_total = sum(1 for req in required_skills if req.get("importance_type") == "Mandatory")
    preferred_total = total_required - mandatory_total
    mandatory_matched = sum(1 for d in details if d.result_status == "Matched" and d.required_importance == "Mandatory")
    preferred_matched = sum(1 for d in details if d.result_status == "Matched" and d.required_importance == "Preferred")
    verified_matched = sum(1 for d in details if d.result_status == "Matched" and d.verification_status == "Verified")
    evidence_backed_matched = sum(
        1 for d in details
        if d.result_status == "Matched" and d.verification_status in ("Verified", "Evidence-Backed")
    )

    breakdown = {
        "simple_formula": "Simple Coverage = (Matched Skills / Total Required Skills) x 100%",
        "simple_calculation": f"({matched_count} / {total_required}) x 100% = {round(simple_coverage, 2)}%",
        "weighted_formula": "Weighted Coverage = (Total Bobot Matched / Total Bobot Kebutuhan) x 100%",
        "weighted_calculation": f"({matched_weight} / {total_weight}) x 100% = {round(weighted_coverage, 2)}%",
        "weight_rules": "Mandatory: bobot w=2 | Preferred: bobot w=1",
        "total_required_skills": total_required,
        "total_matched_skills": matched_count,
        "total_gap_skills": total_required - matched_count,
        "verified_matched_skills": verified_matched,
        "evidence_backed_matched_skills": evidence_backed_matched,
        "matched_weight": matched_weight,
        "total_weight": total_weight,
        "mandatory_count": mandatory_total,
        "preferred_count": preferred_total,
        "simple": {
            "matched_count": matched_count,
            "total_requirements": total_required,
            "score": round(simple_coverage, 2)
        },
        "weighted": {
            "matched_weight": matched_weight,
            "total_weight": total_weight,
            "mandatory_weight_each": 2,
            "preferred_weight_each": 1,
            "mandatory_total": mandatory_total,
            "preferred_total": preferred_total,
            "mandatory_matched": mandatory_matched,
            "preferred_matched": preferred_matched,
            "score": round(weighted_coverage, 2)
        },
        "disclaimer": "Skor ini merefleksikan cakupan kompetensi teridentifikasi secara transparan, bukan jaminan penerimaan kerja."
    }

    return GapAnalysisResult(
        simple_coverage=round(simple_coverage, 2),
        weighted_coverage=round(weighted_coverage, 2),
        total_matched=matched_count,
        total_gaps=total_required - matched_count,
        method_used=method_name,
        details=details,
        matched_weight=matched_weight,
        total_weight=total_weight,
        mandatory_count=mandatory_total,
        preferred_count=preferred_total,
        coverage_breakdown=breakdown
    )
