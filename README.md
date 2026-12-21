# My Portfolio with Streamlit

Portofolio interaktif: About Me, My Projects, Prediction (upload CSV + pipeline), dan Visualizations.
Model memakai dataset Kaggle *House Prices: Advanced Regression Techniques*.

## Struktur
```
Home.py                 # Home (judul + deskripsi)
pages/                  # 1_About_Me, 2_My_Projects, 3_Prediction, 4_Visualizations
src/config.py           # profil, daftar proyek (PROJECTS, CATEGORIES), path  <- edit di sini
src/preprocessing.py    # feature engineering + ColumnTransformer
src/modeling.py         # definisi model (Ridge, Random Forest, Gradient Boosting)
src/train.py            # latih model, simpan models/*.joblib + metrics.json
src/predict.py, viz.py, ui.py
data/  models/  assets/
```

## Menjalankan lokal
```bash
pip install -r requirements.txt
python -m src.train        # opsional: model sudah disertakan
streamlit run Home.py
```

## Deploy ke Streamlit Community Cloud
1. Push folder ini ke repo GitHub (publik).
2. Buka https://share.streamlit.io, klik **New app**, pilih repo, branch, dan file utama `Home.py`.
3. Deploy. Pastikan `models/` dan `data/` ikut ter-commit (ukurannya kecil, ~3 MB).

Catatan: versi `scikit-learn` di `requirements.txt` dikunci sama dengan versi saat model dilatih
agar file `.joblib` bisa dimuat. Jika mengganti versi, jalankan ulang `python -m src.train`.
