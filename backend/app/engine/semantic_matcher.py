import re
import numpy as np
from typing import List, Dict, Set, Tuple, Optional
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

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
    def __init__(self, threshold: float = 0.12):
        """
        threshold: ambang batas kemiripan kosinus (cosine similarity threshold)
        Menggunakan Sentence-Level Max Pooling (Max-P) untuk mencegah dilusi panjang teks.
        """
        self.threshold = threshold
        self.skill_ids = list(SKILL_DESCRIPTIONS.keys())
        self.skill_texts = [SKILL_DESCRIPTIONS[sid] for sid in self.skill_ids]
        
        # Inisialisasi TfidfVectorizer dengan word n-gram (1-3)
        self.vectorizer = TfidfVectorizer(
            analyzer='word',
            ngram_range=(1, 3),
            min_df=1,
            sublinear_tf=True
        )
        self.skill_vectors = self.vectorizer.fit_transform(self.skill_texts)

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
        return sentences if sentences else [cleaned]

    def match_document(self, doc_text: str) -> Dict[str, float]:
        """
        Menghitung kedekatan semantik menggunakan Sentence-Level Max-Pooling:
        Score(Skill_i, Doc) = max_{s in Sentences(Doc)} cosine_similarity(v_s, v_Skill_i)
        """
        sentences = self.split_into_sentences(doc_text)
        if not sentences:
            return {sid: 0.0 for sid in self.skill_ids}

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

    def extract_skills_semantic(self, doc_text: str) -> Set[str]:
        """
        Mengekstrak keahlian yang memiliki skor kemiripan di atas ambang batas (threshold).
        """
        score_map = self.match_document(doc_text)
        detected = {sid for sid, score in score_map.items() if score >= self.threshold}
        return detected
