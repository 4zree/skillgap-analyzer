import re
from typing import Optional, Dict, List, Set
from sqlalchemy.orm import Session
from backend.app.models import Skill, SkillAlias

# Pola negasi leksikal Bahasa Indonesia & Inggris untuk mencegah False Positive
NEGATION_CUE_PATTERN = re.compile(
    r"\b(?:"
    r"tidak\s+(?:diwajibkan|wajib|perlu|diharuskan|dibutuhkan|mensyaratkan|harus)|"
    r"bukan\s+(?:syarat|kewajiban|kebutuhan)|"
    r"tanpa\s+(?:perlu|harus|wajib)|"
    r"belum\s+(?:perlu|diwajibkan)|"
    r"not\s+(?:required|mandatory|necessary)|"
    r"no\s+need(?:\s+to|\s+for)?|"
    r"without\s+needing"
    r")\b",
    flags=re.IGNORECASE,
)


class SkillNormalizer:
    def __init__(self, alias_map: Optional[Dict[str, str]] = None):
        """
        alias_map: mapping of lowercase_cleaned_alias -> canonical_skill_id
        Example: {"postgres": "SKL-03", "psql": "SKL-03", "fastapi": "SKL-02"}
        """
        self.alias_map: Dict[str, str] = alias_map or {}

    @staticmethod
    def has_negation_cue(text: str) -> bool:
        """Memeriksa apakah segmen kalimat mengandung penanda negasi persyaratan."""
        if not text:
            return False
        return bool(NEGATION_CUE_PATTERN.search(text))

    def clean_text(self, text: str) -> str:
        """
        Sanitasi teks cerdas:
        1. Mengubah garis miring '/' menjadi spasi agar 'REST/API' -> 'rest api'.
        2. Lowercase dan konversi whitespace berlebih menjadi single space.
        3. Menjaga karakter relevan: alphanumeric, '.', '-', '#', '+'.
        """
        if not text:
            return ""
        # Pisahkan variasi seperti 'REST/API' atau 'Git/GitHub'
        normalized_slash = text.replace('/', ' ')
        cleaned = normalized_slash.strip().lower()
        cleaned = re.sub(r'[\t\n\r]+', ' ', cleaned)
        cleaned = re.sub(r'[^\w\s\.\-\#\+]', '', cleaned)
        return " ".join(cleaned.split())

    def normalize(self, raw_input: str) -> Optional[str]:
        """
        Mencocokkan teks inputan dengan kamus alias.
        Mengembalikan skill_id kanonis jika cocok, atau None jika tidak ditemukan.
        """
        cleaned = self.clean_text(raw_input)
        if not cleaned:
            return None
        
        # Exact lookup di alias map
        return self.alias_map.get(cleaned)

    def _extract_from_cleaned_segment(self, cleaned_segment: str, ignore_negated: bool) -> Set[str]:
        detected: Set[str] = set()
        sorted_aliases = sorted(self.alias_map.keys(), key=len, reverse=True)
        for alias in sorted_aliases:
            if len(alias) <= 1:
                continue
            pattern = r'(?:(?<!\w)|_)' + re.escape(alias) + r'(?:(?!\w)|_)'
            for match in re.finditer(pattern, cleaned_segment):
                if ignore_negated:
                    window_start = max(0, match.start() - 100)
                    prefix = cleaned_segment[window_start:match.start()]
                    if NEGATION_CUE_PATTERN.search(prefix):
                        continue
                detected.add(self.alias_map[alias])
                break
        return detected

    def extract_skills_from_text(self, text: str, ignore_negated: bool = True) -> List[str]:
        """
        Mengekstrak seluruh canonical skill_id yang aliasnya ditemukan di dalam teks panjang.
        Menggunakan word boundary matching untuk mencegah tabrakan leksikal serta
        opsional negation-window guard (ignore_negated=True) untuk menolak klausa negasi.
        """
        if not text:
            return []

        if not ignore_negated:
            cleaned = self.clean_text(text)
            return sorted(list(self._extract_from_cleaned_segment(cleaned, ignore_negated=False)))

        # Evaluasi per kalimat agar negasi tidak membocori kalimat lain
        raw_sentences = re.split(r'[\.\n;]+', text)
        detected: Set[str] = set()
        for sent in raw_sentences:
            cleaned_sent = self.clean_text(sent)
            if not cleaned_sent:
                continue
            detected.update(self._extract_from_cleaned_segment(cleaned_sent, ignore_negated=True))
        return sorted(list(detected))

    @classmethod
    def from_database(cls, db: Session) -> "SkillNormalizer":
        """
        Memuat seluruh data skills dan skill_aliases dari basis data ke memori.
        """
        alias_map: Dict[str, str] = {}
        normalizer_inst = cls()

        # 1. Masukkan canonical names sebagai alias direct
        skills = db.query(Skill).all()
        for s in skills:
            cleaned_canon = normalizer_inst.clean_text(s.canonical_name)
            if cleaned_canon:
                alias_map[cleaned_canon] = s.id
                alias_map[s.id.lower()] = s.id

        # 2. Masukkan semua alias terdaftar
        aliases = db.query(SkillAlias).all()
        for a in aliases:
            cleaned_alias = normalizer_inst.clean_text(a.alias_text)
            if cleaned_alias:
                alias_map[cleaned_alias] = a.skill_id

        return cls(alias_map=alias_map)
