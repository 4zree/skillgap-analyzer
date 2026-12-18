import re
import numpy as np
from typing import List, Dict, Set, Tuple, Optional, Any
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from backend.app.engine.normalizer import SkillNormalizer

# Metadata Deskripsi Konseptual & Kontekstual 12 Keterampilan Kanonis
SKILL_DESCRIPTIONS = {
    "SKL-01": "Python bahasa pemrograman backend scripting sintaks data structure virtual environment dynamic programming",
    "SKL-02": "FastAPI framework web asynchronous routing request response pydantic dependency injection rest microservice",
    "SKL-03": "PostgreSQL postgres psql basis data relasional relational database query sql join table indexing transaksi acid",
    "SKL-04": "RESTful API rest web service endpoint arsitektur pertukaran data json protokol http komunikasi client server",
    "SKL-05": "Git github gitlab version control vcs branching merge pull request commit repositori kolaborasi kode",
    "SKL-06": "Object-Oriented Programming OOP PBO pemrograman berorientasi objek abstraksi enkapsulasi inheritansi polimorfisme clean code modular",
    "SKL-07": "Authentication authorization keamanan login jwt json web token password hashing bcrypt otentikasi otorisasi enkripsi proteksi token akses",
    "SKL-08": "Docker container containerization kontainerisasi dockerfile docker-compose wadah terisolasi deployment virtualisasi",
    "SKL-09": "Redis cache caching in-memory database penyimpanan sementara memori ram berkecepatan tinggi key value session",
    "SKL-10": "Unit Testing pytest pengujian unit otomatis automated testing assertion isolasi fungsi bebas regresi software quality",
    "SKL-11": "Database Migration ORM object relational mapping sqlalchemy alembic pemodelan skema database versioning migrasi tabel",
    "SKL-12": "Linux bash shell scripting perintah sistem operasi terminal konsol unix cli navigasi command line",
    
    # Frontend Skills (SKL-13 s/d SKL-21)
    "SKL-13": "HTML5 hypertext markup language struktur dokumen semantik form input validasi accessibility dom",
    "SKL-14": "CSS3 cascading style sheets flexbox grid layout transition animation media queries tampilan antarmuka",
    "SKL-15": "JavaScript JS pemrograman web es6 async await promise dom manipulation closures frontend scripting",
    "SKL-16": "React.js React framework library component hooks useState useEffect virtual dom ui web frontend",
    "SKL-17": "REST API Client fetch api axios konsumsi endpoint http request response asynchronous client data",
    "SKL-18": "Responsive Web Design desain responsif mobile first fluid layout viewport adaptive multi device",
    "SKL-19": "Tailwind CSS utility first styling framework responsive classes ui design layouting components",
    "SKL-20": "Unit Testing Jest testing framework pengujian komponen frontend assertion test mock functions",
    "SKL-21": "State Management pengelolaan state global redux toolkit zustand context api store dispatch reducer",

    # Data Analyst Skills (SKL-22 s/d SKL-29)
    "SKL-22": "SQL structured query language database relasional query agregasi join group by subquery data filter",
    "SKL-23": "Pandas dataframe series manipulasi data analisis grouping merge filtering missing values tabular",
    "SKL-24": "Data Cleaning pembersihan data preprocessing imputasi missing values deduplikasi deteksi outlier cleansing",
    "SKL-25": "Statistics statistika statistik deskriptif mean median deviasi korelasi distribusi data uji hipotesis",
    "SKL-26": "Data Visualization visualisasi data visual chart grafik dashboard seaborn matplotlib tableau insight",
    "SKL-27": "NumPy numerical python array multidimensi komputasi saintifik matriks aljabar linier vektor",
    "SKL-28": "Jupyter Notebook ipynb interactive computing data exploration markdown notebook visualisasi data",
    "SKL-29": "ETL Basics extract transform load pipeline data alur data ingest pemrosesan data gudang data"
}

class SemanticSkillMatcher:
    def __init__(
        self,
        threshold: float = 0.12,
        backend: str = "tfidf",
        model_name: str = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2",
    ):
        """
        threshold: ambang batas kemiripan kosinus (cosine similarity threshold)
        backend:
          - 'tfidf' (default): Sentence-Level Max-Pooling Word N-Gram (1-3) TF-IDF (ringan, tanpa GPU)
          - 'sentence_transformer': Dense Neural Sentence Embedding (Multilingual SBERT / IndoBERT)
            memerlukan paket opsional `sentence-transformers`.
        Menggunakan Sentence-Level Max Pooling (Max-P) untuk mencegah dilusi panjang teks.
        """
        self.threshold = threshold
        self.backend = backend
        self.model_name = model_name
        self.skill_ids = list(SKILL_DESCRIPTIONS.keys())
        self.skill_texts = [SKILL_DESCRIPTIONS[sid] for sid in self.skill_ids]
        self._st_model = None

        if self.backend == "sentence_transformer":
            try:
                from sentence_transformers import SentenceTransformer  # type: ignore
            except ImportError as exc:
                raise ImportError(
                    "Backend 'sentence_transformer' membutuhkan paket 'sentence-transformers'. "
                    "Jalankan `pip install sentence-transformers` (disarankan Python 3.10-3.12 / Colab) "
                    "atau gunakan backend='tfidf'."
                ) from exc
            self._st_model = SentenceTransformer(self.model_name)
            self.skill_vectors = self._st_model.encode(
                self.skill_texts,
                normalize_embeddings=True,
                show_progress_bar=False,
            )
            self.vectorizer = None
        elif self.backend == "tfidf":
            # Inisialisasi TfidfVectorizer dengan word n-gram (1-3)
            self.vectorizer = TfidfVectorizer(
                analyzer='word',
                ngram_range=(1, 3),
                min_df=1,
                sublinear_tf=True
            )
            self.skill_vectors = self.vectorizer.fit_transform(self.skill_texts)
        else:
            raise ValueError(f"Backend semantik tidak dikenal: {self.backend}")

    def clean_text(self, text: str) -> str:
        normalized_slash = text.replace('/', ' ')
        cleaned = normalized_slash.strip().lower()
        cleaned = re.sub(r'[\t\r]+', ' ', cleaned)
        cleaned = re.sub(r'[^\w\s\.\-\#\+\n]', ' ', cleaned)
        return cleaned

    def split_into_sentences(self, text: str) -> List[str]:
        cleaned = self.clean_text(text)
        raw_sentences = re.split(r'[\.\n;]+', cleaned)
        sentences = [s.strip() for s in raw_sentences if len(s.strip()) > 3]
        return sentences if sentences else ([cleaned] if cleaned else [])

    def match_document(self, doc_text: str, ignore_negated: bool = False) -> Dict[str, float]:
        """
        Menghitung kedekatan semantik menggunakan Sentence-Level Max-Pooling:
        Score(Skill_i, Doc) = max_{s in Sentences(Doc)} cosine_similarity(v_s, v_Skill_i)
        """
        sentences = self.split_into_sentences(doc_text)
        if ignore_negated:
            sentences = [s for s in sentences if not SkillNormalizer.has_negation_cue(s)]
        if not sentences:
            return {sid: 0.0 for sid in self.skill_ids}

        if self.backend == "sentence_transformer":
            sentence_vectors = self._st_model.encode(
                sentences,
                normalize_embeddings=True,
                show_progress_bar=False,
            )
            sim_matrix = np.matmul(sentence_vectors, self.skill_vectors.T)
        else:
            # Transform seluruh kalimat di dokumen
            sentence_vectors = self.vectorizer.transform(sentences)
            # Hitung kemiripan (num_sentences x num_skills)
            sim_matrix = cosine_similarity(sentence_vectors, self.skill_vectors)

        # Max-pooling melintasi kalimat
        max_scores_per_skill = np.max(sim_matrix, axis=0)

        score_map = {}
        for idx, sid in enumerate(self.skill_ids):
            score_map[sid] = round(float(max_scores_per_skill[idx]), 4)

        return score_map

    def extract_skills_semantic(self, doc_text: str, ignore_negated: bool = False) -> Set[str]:
        """
        Mengekstrak keahlian yang memiliki skor kemiripan di atas ambang batas (threshold).
        """
        score_map = self.match_document(doc_text, ignore_negated=ignore_negated)
        detected = {sid for sid, score in score_map.items() if score >= self.threshold}
        return detected


class HybridSkillMatcher:
    """
    Arsitektur Hybrid Two-Stage Matching (Rekomendasi Riset Skripsi):
    - Stage 1 (High-Precision Primary Filter): Rule-Based Normalization + Negation Guard.
    - Stage 2 (Conditional Semantic Fallback): Sentence-Level Max-P pada kalimat non-negasi
      dengan ambang batas konservatif (fallback_threshold) untuk menangkap parafrase fungsional
      tanpa memicu semantic bleeding.
    """

    def __init__(
        self,
        normalizer: SkillNormalizer,
        semantic_matcher: Optional[SemanticSkillMatcher] = None,
        fallback_threshold: float = 0.16,
        ignore_negated: bool = True,
    ):
        self.normalizer = normalizer
        self.fallback_threshold = fallback_threshold
        self.ignore_negated = ignore_negated
        self.semantic_matcher = semantic_matcher or SemanticSkillMatcher(threshold=fallback_threshold)

    def extract_skills_hybrid(self, doc_text: str) -> Dict[str, Any]:
        """Menjalankan ekstraksi dua tahap dan mengembalikan rincian sumber deteksi."""
        rule_ids = self.normalizer.extract_skills_from_text(
            doc_text,
            ignore_negated=self.ignore_negated,
        )
        rule_set = set(rule_ids)

        score_map = self.semantic_matcher.match_document(
            doc_text,
            ignore_negated=self.ignore_negated,
        )
        fallback_ids = sorted(
            sid for sid, score in score_map.items()
            if score >= self.fallback_threshold and sid not in rule_set
        )
        combined_ids = sorted(rule_set.union(fallback_ids))
        return {
            "skill_ids": combined_ids,
            "rule_skill_ids": rule_ids,
            "semantic_fallback_skill_ids": fallback_ids,
            "semantic_scores": {sid: score_map[sid] for sid in fallback_ids},
        }

    def extract_skill_ids(self, doc_text: str) -> Set[str]:
        """Mengembalikan himpunan skill_id terdeteksi untuk kebutuhan evaluasi benchmark."""
        return set(self.extract_skills_hybrid(doc_text)["skill_ids"])
