"""Konfigurasi terpusat: path, profil, dan daftar proyek.

Edit file ini untuk mengganti isi portofolio tanpa menyentuh kode halaman.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
MODEL_DIR = ROOT / "models"
ASSETS_DIR = ROOT / "assets"

TRAIN_PATH = DATA_DIR / "train.csv"
TEST_PATH = DATA_DIR / "test.csv"
METRICS_PATH = MODEL_DIR / "metrics.json"

TARGET = "SalePrice"
RANDOM_STATE = 42

APP_TITLE = "My Portfolio with Streamlit"

PROFILE = {
    "name": "Laudza Atalla Harsono",
    "headline": "Aspiring Machine Learning / Data Analyst",
    "location": "Jakarta, Indonesia",
    "summary": (
        "Lulusan S1 dan S2 Computer Science BINUS yang sedang memperdalam "
        "Data Science dan AI/ML melalui bootcamp Dibimbing. Saya suka membangun "
        "pipeline end-to-end: dari eksplorasi data, pelatihan model, sampai "
        "deployment sebagai aplikasi yang bisa dipakai."
    ),
    "education": [
        ("Bootcamp Data Science & AI/Machine Learning", "Dibimbing", "2025 - sekarang"),
        ("Magister Komputer (Teknik Informatika)", "BINUS University", "Lulus 9 September 2025"),
        ("S1 Computer Science", "BINUS University", "2017 - 2021"),
    ],
    "experience": [
        ("IT Support Intern", "PT First Jakarta International", "Apr - Sep 2020"),
    ],
    "skills": {
        "Bahasa Pemrograman": ["Python", "Java", "C++"],
        "Database": ["MySQL", "SQL Server"],
        "Machine Learning": ["CNN", "LSTM", "Ultralytics YOLO"],
    },
    # Isi dengan tautan milikmu sendiri; entri kosong tidak akan ditampilkan.
        "links": {
        "GitHub": "https://github.com/laudzaatalla",
        "LinkedIn": "https://www.linkedin.com/in/laudza-atalla-harsono-0573b6195/",
        "Email": "azzaatalla08@gmail.com",
    },
}

# Gambar proyek ada di assets/. Ganti dengan screenshot/visualisasi asli milikmu.
PROJECTS = [
    {
        "title": "Forecasting Saham BCA: LSTM vs ARIMA",
        "image": "project_lstm_arima.png",
        "description": "Membandingkan LSTM (single-step dan multi-step) dengan ARIMA(2,1,0) "
                       "dan baseline Naive untuk peramalan harga saham BBCA.JK.",
        "details": "Data harian BBCA.JK 2019-2026, split kronologis 80/10/10, scaler hanya di-fit "
                   "pada data train, 7 konfigurasi LSTM. Pada test set, RMSE single-step LSTM "
                   "sekitar 154 vs ARIMA sekitar 140 dan Naive sekitar 138: tidak ada model yang "
                   "mengalahkan baseline Naive, sesuai sifat harga saham yang mendekati random walk. "
                   "Mengubah target menjadi selisih terhadap harga terakhir menurunkan RMSE "
                   "multi-step dari sekitar 899 menjadi sekitar 248.",
        "link": "https://github.com/laudzaatalla/ML-Project/blob/9cdc67becaf3c2a29e17bc9b107c9fb902cdec90/LSTM%20vs%20ARIMA%20Forecasting%20Harga%20Saham%20BCA/Assignment_Day_Extra_Class_2_LSTM_for_Time_Series_Forecasting.ipynb",
        "tags": ["Time Series", "LSTM", "ARIMA"],
    },
    {
        "title": "Hybrid Recommender System (MovieLens)",
        "image": "project_recommender.png",
        "description": "Sistem rekomendasi film yang menggabungkan model explicit (SVD, NMF) "
                       "dan implicit (ALS), dievaluasi dengan precision@10, recall@10, dan NDCG@10.",
        "details": "MovieLens ml-latest-small: 610 user, 9.724 film, 100.836 rating (sparsity 98,3%). "
                   "ALS setelah tuning mencapai NDCG@10 0,2627, jauh di atas Popularity (0,1577) "
                   "dan SVD (0,0629). SVD punya RMSE terbaik (0,879) tetapi ranking-nya buruk, "
                   "sehingga RMSE bukan penunjuk kualitas ranking. Hybrid NMF+ALS mencapai 0,2659, "
                   "namun selisihnya dari ALS tidak signifikan secara statistik.",
        "link": "https://github.com/laudzaatalla/ML-Project/blob/edda14a54378666e868f636b6f2712e4e2c7845a/Hybrid%20Recommender%20System%20(MovieLens)/Assignment_Day_Extra_Class_9_Building_Recommender_Systems_with_Matrix_Factorization.ipynb",
        "tags": ["Recommender System", "Matrix Factorization", "ALS"],
    },
    {
        "title": "Vector Databases for Production RAG",
        "image": "project_vector_db.png",
        "description": "Asisten tanya-jawab berbasis RAG atas dokumentasi Hugging Face datasets, "
                       "memakai Chroma dan membandingkan pencarian dense, BM25, dan hybrid.",
        "details": "62 halaman dokumentasi dipecah menjadi 763 chunk (800 karakter, overlap 100), "
                   "di-embed dengan all-MiniLM-L6-v2 dan disimpan di Chroma beserta metadata. "
                   "Pada 12 pertanyaan uji, dense terbaik (hit@5 1,000; MRR 0,778), sedangkan "
                   "hybrid alpha 0,5 mendapat 0,917 dan 0,674, dan BM25 saja 0,833 dan 0,510: "
                   "hybrid tidak memperbaiki dense pada data ini. Notebook juga membandingkan "
                   "indeks Flat, HNSW, dan IVF (FAISS) serta memuat rencana production dan monitoring.",
        "link": "https://github.com/laudzaatalla/ML-Project/blob/638d46de536d936530ed19570ba205757333ed48/Vector%20Databases%20for%20Production%20RAG/Assignment_Day_Extra_Class_8_Vector_Databases_for_Production.ipynb",
        "tags": ["RAG", "Vector Database", "Chroma", "Hybrid Search"],
    },
]
