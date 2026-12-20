# Analisis Data: Hotel Booking Demand

Proyek analisis data *end-to-end* untuk studi kasus **"From Data to Insight: Exploratory Data Analysis for Decision Making"**, mulai dari pembersihan data (*data wrangling*), eksplorasi pola dan tren (EDA), visualisasi, pemodelan *Machine Learning* sederhana sebagai pendukung *insight*, hingga dashboard interaktif menggunakan Streamlit.

- **Nama:** M Farrel Rizqierli Fairuz
- **Notebook:** `ML_M Farrel Rizqierli Fairuz.ipynb`
- **Dashboard:** `dashboard.py`

## Dataset

- **Nama Dataset:** [Hotel Booking Demand](https://www.kaggle.com/datasets/jessemostipak/hotel-booking-demand) (`hotel_bookings.csv`)
- **Ukuran Awal:** 119.390 baris × 32 kolom
- **Ukuran Setelah Cleaning:** 87.214 baris (73,05% dari data awal), bebas *missing value*, duplikasi, booking tanpa tamu (`total_guests = 0`), dan nilai `adr` negatif/ekstrem (`< 0` atau `> 500`).

## Struktur Proyek

```text
.
├── ML_M Farrel Rizqierli Fairuz.ipynb   # Notebook analisis end-to-end
├── dashboard.py                         # Dashboard interaktif Streamlit
├── .streamlit/config.toml               # Konfigurasi tema dashboard
├── hotel_bookings.csv                   # Dataset (atau folder berisi hotel_bookings.csv)
├── requirements.txt                     # Daftar library Python
└── README.md                            # Dokumentasi proyek
```

## Cara Menjalankan

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Menjalankan Notebook

Buka file `ML_M Farrel Rizqierli Fairuz.ipynb` menggunakan Jupyter Notebook, JupyterLab, atau VS Code, lalu pilih **Restart & Run All** untuk menjalankan seluruh sel dari atas sampai bawah.

### 3. Menjalankan Dashboard Streamlit

```bash
streamlit run dashboard.py
```

Setelah perintah dijalankan, dashboard akan terbuka otomatis di browser (biasanya di `http://localhost:8501`).

## Ringkasan Insight Utama

1. **Tingkat pembatalan per hotel:** Tingkat pembatalan keseluruhan sebesar **27,52%** (24.004 dari 87.214 booking). **City Hotel** mencatat tingkat pembatalan **30,09%** (16.030 dari 53.266), lebih tinggi 6,60 poin persentase dibanding **Resort Hotel** sebesar **23,49%** (7.974 dari 33.948).
2. **Pengaruh `lead_time`:** Booking yang dibatalkan memiliki median `lead_time` **80 hari** (rata-rata 105,76 hari), dibanding **38 hari** (rata-rata 70,19 hari) pada booking yang tidak batal. Persentase pembatalan naik dari **8,40%** (`0–7 hari`) menjadi **40,78%** (`>365 hari`).
3. **Segmen pasar & deposit:** `Online TA` menyumbang volume terbesar (**59,11%**) sekaligus tingkat pembatalan tertinggi (**35,39%**), jauh di atas `Direct` (**14,74%**) dan `Corporate` (**12,13%**). Kategori deposit `Non Refund` menunjukkan anomali pembatalan **94,70%** (dari 1.037 booking / 1,19% total data).
4. **Pola musiman:** Puncak booking kedua hotel terjadi pada bulan **August** (6.572 di City Hotel dan 4.666 di Resort Hotel) dan terendah pada **January**. Rata-rata ADR **Resort Hotel** berfluktuasi tajam dari **€48,88** (November) hingga **€187,57** (August), sedangkan **City Hotel** lebih stabil (**€85,27**–**€127,98**).
5. **Validasi Machine Learning (tanpa *data leakage*):** Tanpa menyertakan `reservation_status` dan `reservation_status_date`, model **Logistic Regression** mencapai ROC-AUC **0,7952** (Accuracy **78,48%**) dan **Decision Tree (`max_depth=5`)** mencapai Accuracy **79,37%** (ROC-AUC **0,7843**), dengan fitur terpenting `lead_time`, `total_of_special_requests`, `market_segment_Online TA`, `deposit_type_Non Refund`, dan `required_car_parking_spaces`.

