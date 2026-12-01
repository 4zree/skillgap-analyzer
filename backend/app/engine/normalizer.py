import re
from typing import Optional, Dict, List, Set
from sqlalchemy.orm import Session
from backend.app.models import Skill, SkillAlias

class SkillNormalizer:
    def __init__(self, alias_map: Optional[Dict[str, str]] = None):
        """
        alias_map: mapping of lowercase_cleaned_alias -> canonical_skill_id
        Example: {"postgres": "SKL-03", "psql": "SKL-03", "fastapi": "SKL-02"}
        """
        self.alias_map: Dict[str, str] = alias_map or {}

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

    def extract_skills_from_text(self, text: str) -> List[str]:
        """
        Mengekstrak seluruh canonical skill_id yang aliasnya ditemukan di dalam teks panjang.
        Menggunakan word boundary matching untuk mencegah tabrakan leksikal.
        """
        cleaned = self.clean_text(text)
        detected: Set[str] = set()
        # Urutkan alias dari yang paling panjang untuk prioritas frasa
        sorted_aliases = sorted(self.alias_map.keys(), key=len, reverse=True)
        for alias in sorted_aliases:
            # Lewati alias yang terlalu pendek (<= 1 karakter) agar tidak salah deteksi
            if len(alias) <= 1:
                continue
            pattern = r'(?:\b|_)' + re.escape(alias) + r'(?:\b|_)'
            if re.search(pattern, cleaned):
                detected.add(self.alias_map[alias])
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
