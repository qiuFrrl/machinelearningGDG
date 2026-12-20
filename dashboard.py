import os
import pandas as pd
import altair as alt
import streamlit as st

# ------------------------------------------------------------
# Konfigurasi Halaman & Palet Monokrom
# ------------------------------------------------------------
st.set_page_config(
    page_title="Hotel Booking Demand — Dashboard",
    layout="wide",
    initial_sidebar_state="expanded",
)

INK = "#1A202C"
PRIMARY = "#2C5282"      # Biru slate kalem (aksen utama)
ACCENT = "#B85C4F"       # Terracotta lembut (penanda risiko/pembanding)
GRAY_DARK = "#4A5568"
GRAY_MID = "#64748B"
GRAY_LIGHT = "#CBD5E1"
GRAY_RULE = "#E2E8F0"
SURFACE = "#F4F6F8"
BG = "#FFFFFF"

MONTH_ORDER = [
    "January", "February", "March", "April", "May", "June",
    "July", "August", "September", "October", "November", "December",
]
MONTH_SHORT = {
    "January": "Jan", "February": "Feb", "March": "Mar", "April": "Apr",
    "May": "Mei", "June": "Jun", "July": "Jul", "August": "Agu",
    "September": "Sep", "October": "Okt", "November": "Nov", "December": "Des",
}

# Gaya minimalis bergaya Swiss (tanpa gradien, tanpa emoji, tanpa bayangan berlebih)
st.markdown(
    f"""
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Fira+Code:wght@400;500;600&family=Fira+Sans:wght@400;500;600&display=swap');

        html, body, [class*="css"] {{
            font-family: 'Fira Sans', -apple-system, BlinkMacSystemFont, sans-serif;
            color: {INK};
        }}

        .stApp {{
            background-color: {BG};
        }}

        /* Rapikan padding kontainer utama */
        .block-container {{
            padding-top: 2rem;
            padding-bottom: 3rem;
            max-width: 1180px;
        }}

        /* Sidebar flat & bersih (jangan timpa warna teks di dalam tag/chip filter) */
        section[data-testid="stSidebar"] {{
            background-color: {SURFACE};
            border-right: 1px solid {GRAY_RULE};
        }}
        /* Pastikan teks di dalam tag multiselect selalu kontras (putih di atas biru slate) */
        section[data-testid="stSidebar"] span[data-baseweb="tag"] {{
            background-color: {PRIMARY} !important;
            color: #FFFFFF !important;
            border-radius: 4px;
        }}
        section[data-testid="stSidebar"] span[data-baseweb="tag"] * {{
            color: #FFFFFF !important;
            fill: #FFFFFF !important;
        }}

        /* Header halaman */
        .page-title {{
            font-size: 1.75rem;
            font-weight: 600;
            letter-spacing: -0.02em;
            margin: 0;
            color: {INK};
        }}
        .page-subtitle {{
            font-size: 0.92rem;
            color: {GRAY_MID};
            margin: 0.25rem 0 1.25rem 0;
        }}
        .hairline {{
            border: 0;
            border-top: 1px solid {GRAY_RULE};
            margin: 0 0 1.5rem 0;
        }}

        /* Kartu KPI flat & monokrom */
        .kpi-grid {{
            display: grid;
            grid-template-columns: repeat(4, minmax(0, 1fr));
            gap: 1rem;
            margin-bottom: 1.75rem;
        }}
        .kpi-card {{
            border: 1px solid {GRAY_RULE};
            padding: 1rem 1.15rem;
            background: {BG};
        }}
        .kpi-label {{
            font-size: 0.72rem;
            font-weight: 500;
            text-transform: uppercase;
            letter-spacing: 0.07em;
            color: {GRAY_MID};
            margin-bottom: 0.4rem;
        }}
        .kpi-value {{
            font-family: 'Fira Code', monospace;
            font-size: 1.55rem;
            font-weight: 600;
            color: {INK};
            font-variant-numeric: tabular-nums;
            line-height: 1.2;
        }}
        .kpi-note {{
            font-size: 0.78rem;
            color: {GRAY_MID};
            margin-top: 0.35rem;
        }}

        /* Judul section & catatan insight */
        .section-title {{
            font-size: 1.02rem;
            font-weight: 600;
            color: {INK};
            margin: 0.5rem 0 0.2rem 0;
        }}
        .section-desc {{
            font-size: 0.85rem;
            color: {GRAY_MID};
            margin: 0 0 0.9rem 0;
        }}
        .insight-line {{
            border-left: 3px solid {PRIMARY};
            padding: 0.55rem 0.9rem;
            background: {SURFACE};
            font-size: 0.86rem;
            line-height: 1.5;
            color: {GRAY_DARK};
            margin-top: 0.4rem;
            margin-bottom: 1.5rem;
        }}

        /* Tabs minimalis */
        button[data-baseweb="tab"] {{
            font-size: 0.88rem;
            font-weight: 500;
            color: {GRAY_MID};
            padding-bottom: 0.6rem;
        }}
        button[data-baseweb="tab"][aria-selected="true"] {{
            color: {INK};
            font-weight: 600;
        }}

        /* Sembunyikan footer bawaan Streamlit */
        footer {{ visibility: hidden; }}

        @media (max-width: 900px) {{
            .kpi-grid {{
                grid-template-columns: repeat(2, minmax(0, 1fr));
            }}
        }}
        @media (max-width: 520px) {{
            .kpi-grid {{
                grid-template-columns: 1fr;
            }}
        }}
    </style>
    """,
    unsafe_allow_html=True,
)


# ------------------------------------------------------------
# Tema Altair Monokrom
# ------------------------------------------------------------
def style_chart(chart: alt.Chart) -> alt.Chart:
    return (
        chart.configure_view(strokeWidth=0)
        .configure_axis(
            labelFont="Fira Sans, sans-serif",
            titleFont="Fira Sans, sans-serif",
            labelFontSize=11,
            titleFontSize=11,
            titleFontWeight=500,
            titleColor=GRAY_DARK,
            labelColor=GRAY_MID,
            gridColor="#EDEDED",
            domainColor=GRAY_RULE,
            tickColor=GRAY_RULE,
        )
        .configure_legend(
            labelFont="Fira Sans, sans-serif",
            titleFont="Fira Sans, sans-serif",
            labelFontSize=11,
            titleFontSize=11,
            labelColor=GRAY_DARK,
            titleColor=INK,
            orient="top",
        )
    )


# ------------------------------------------------------------
# Load & Cleaning Data (konsisten dengan notebook)
# ------------------------------------------------------------
@st.cache_data(show_spinner=False)
def load_clean_data() -> tuple[pd.DataFrame, int]:
    if os.path.isdir("hotel_bookings.csv"):
        path = os.path.join("hotel_bookings.csv", "hotel_bookings.csv")
    else:
        path = "hotel_bookings.csv"

    df_raw = pd.read_csv(path)
    raw_count = len(df_raw)

    df = df_raw.copy()
    df["children"] = df["children"].fillna(0).astype(int)
    df["country"] = df["country"].fillna("Unknown")
    df["agent"] = df["agent"].fillna(0).astype(int)
    df = df.drop(columns=["company"])

    df = df.drop_duplicates().copy()
    df["total_guests"] = df["adults"] + df["children"] + df["babies"]
    df = df[df["total_guests"] > 0].copy()
    df = df[(df["adr"] >= 0) & (df["adr"] <= 500)].copy()

    df["meal"] = df["meal"].replace("Undefined", "SC")
    df = df[
        (df["market_segment"] != "Undefined")
        & (df["distribution_channel"] != "Undefined")
    ].copy()

    df["total_nights"] = df["stays_in_weekend_nights"] + df["stays_in_week_nights"]
    df["arrival_date_month"] = pd.Categorical(
        df["arrival_date_month"], categories=MONTH_ORDER, ordered=True
    )
    df["month_short"] = df["arrival_date_month"].map(MONTH_SHORT)

    lead_bins = [-1, 7, 30, 90, 180, 365, 1000]
    lead_labels = ["0-7", "8-30", "31-90", "91-180", "181-365", ">365"]
    df["lead_time_group"] = pd.cut(df["lead_time"], bins=lead_bins, labels=lead_labels)

    return df, raw_count


df, raw_rows = load_clean_data()

# ------------------------------------------------------------
# Sidebar Filter
# ------------------------------------------------------------
with st.sidebar:
    st.markdown("### Filter Data")
    st.caption("Semua grafik dan KPI diperbarui mengikuti filter di bawah.")

    hotel_options = sorted(df["hotel"].unique())
    selected_hotels = st.multiselect(
        "Tipe Hotel",
        options=hotel_options,
        default=hotel_options,
    )

    year_options = sorted(df["arrival_date_year"].unique())
    selected_years = st.multiselect(
        "Tahun Kedatangan",
        options=year_options,
        default=year_options,
    )

    segment_options = df["market_segment"].value_counts().index.tolist()
    selected_segments = st.multiselect(
        "Segmen Pasar",
        options=segment_options,
        default=segment_options,
    )

    st.markdown("---")
    st.caption(
        f"Data awal: {raw_rows:,} baris\n\n"
        f"Data bersih: {len(df):,} baris\n\n"
        "Sumber: Hotel Booking Demand"
    )

# Terapkan filter
filtered = df[
    df["hotel"].isin(selected_hotels)
    & df["arrival_date_year"].isin(selected_years)
    & df["market_segment"].isin(selected_segments)
].copy()

# ------------------------------------------------------------
# Header Utama
# ------------------------------------------------------------
st.markdown('<h1 class="page-title">Hotel Booking Demand</h1>', unsafe_allow_html=True)
st.markdown(
    '<p class="page-subtitle">Exploratory Data Analysis — Pola Pembatalan, Faktor Risiko, dan Tren Musiman</p>',
    unsafe_allow_html=True,
)
st.markdown('<hr class="hairline">', unsafe_allow_html=True)

if filtered.empty:
    st.warning("Tidak ada data untuk kombinasi filter ini. Pilih minimal satu opsi pada setiap filter.")
    st.stop()

# ------------------------------------------------------------
# KPI Strip
# ------------------------------------------------------------
total_booking = len(filtered)
cancel_count = int(filtered["is_canceled"].sum())
cancel_rate = filtered["is_canceled"].mean() * 100
avg_adr = filtered["adr"].mean()
median_lead = filtered["lead_time"].median()

st.markdown(
    f"""
    <div class="kpi-grid">
        <div class="kpi-card">
            <div class="kpi-label">Total Booking</div>
            <div class="kpi-value">{total_booking:,}</div>
            <div class="kpi-note">{total_booking / len(df) * 100:.1f}% dari data bersih</div>
        </div>
        <div class="kpi-card">
            <div class="kpi-label">Tingkat Pembatalan</div>
            <div class="kpi-value">{cancel_rate:.2f}%</div>
            <div class="kpi-note">{cancel_count:,} booking dibatalkan</div>
        </div>
        <div class="kpi-card">
            <div class="kpi-label">Rata-rata ADR</div>
            <div class="kpi-value">€{avg_adr:.2f}</div>
            <div class="kpi-note">Median €{filtered['adr'].median():.2f} / malam</div>
        </div>
        <div class="kpi-card">
            <div class="kpi-label">Median Lead Time</div>
            <div class="kpi-value">{median_lead:.0f} hr</div>
            <div class="kpi-note">Rata-rata {filtered['lead_time'].mean():.1f} hari</div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# ------------------------------------------------------------
# Tabs Utama
# ------------------------------------------------------------
tab_overview, tab_seasonal, tab_model = st.tabs(
    ["Pembatalan & Faktor", "Pola Musiman", "Insight & Model"]
)

# ===================== TAB 1 =====================
with tab_overview:
    col1, col2 = st.columns(2, gap="large")

    # 1. Tingkat pembatalan per hotel
    with col1:
        st.markdown('<div class="section-title">Tingkat Pembatalan per Tipe Hotel</div>', unsafe_allow_html=True)
        st.markdown('<div class="section-desc">Perbandingan persentase booking yang dibatalkan.</div>', unsafe_allow_html=True)

        hotel_df = (
            filtered.groupby("hotel", as_index=False)
            .agg(total=("is_canceled", "count"), rate=("is_canceled", lambda s: s.mean() * 100))
            .sort_values("rate", ascending=False)
        )
        base_h = alt.Chart(hotel_df).encode(
            x=alt.X("hotel:N", title=None, sort="-y", axis=alt.Axis(labelAngle=0)),
            y=alt.Y("rate:Q", title="Tingkat Pembatalan (%)", scale=alt.Scale(domain=[0, max(40, hotel_df["rate"].max() + 8)])),
            tooltip=[
                alt.Tooltip("hotel:N", title="Hotel"),
                alt.Tooltip("total:Q", title="Total Booking", format=","),
                alt.Tooltip("rate:Q", title="Pembatalan (%)", format=".2f"),
            ],
        )
        bars_h = base_h.mark_bar(width=54).encode(
            color=alt.Color(
                "hotel:N",
                scale=alt.Scale(domain=["City Hotel", "Resort Hotel"], range=[PRIMARY, GRAY_LIGHT]),
                legend=None,
            )
        )
        labels_h = base_h.mark_text(dy=-8, font="Fira Code, monospace", fontSize=11, color=INK).encode(
            text=alt.Text("rate:Q", format=".2f")
        )
        st.altair_chart(style_chart((bars_h + labels_h).properties(height=270)), width="stretch")

    # 2. Tingkat pembatalan berdasarkan kelompok lead_time
    with col2:
        st.markdown('<div class="section-title">Pembatalan Berdasarkan Lead Time</div>', unsafe_allow_html=True)
        st.markdown('<div class="section-desc">Jarak hari antara pemesanan dan tanggal kedatangan.</div>', unsafe_allow_html=True)

        lead_order = ["0-7", "8-30", "31-90", "91-180", "181-365", ">365"]
        lead_df = (
            filtered.groupby("lead_time_group", observed=False, as_index=False)
            .agg(total=("is_canceled", "count"), rate=("is_canceled", lambda s: s.mean() * 100))
        )
        lead_df = lead_df[lead_df["total"] > 0]

        base_l = alt.Chart(lead_df).encode(
            x=alt.X("lead_time_group:N", title="Kelompok Lead Time (hari)", sort=lead_order, axis=alt.Axis(labelAngle=0)),
            y=alt.Y("rate:Q", title="Tingkat Pembatalan (%)", scale=alt.Scale(domain=[0, max(48, lead_df["rate"].max() + 8)])),
            tooltip=[
                alt.Tooltip("lead_time_group:N", title="Lead Time (hari)"),
                alt.Tooltip("total:Q", title="Total Booking", format=","),
                alt.Tooltip("rate:Q", title="Pembatalan (%)", format=".1f"),
            ],
        )
        bars_l = base_l.mark_bar(color=PRIMARY, width=36)
        labels_l = base_l.mark_text(dy=-7, font="Fira Code, monospace", fontSize=10, color=INK).encode(
            text=alt.Text("rate:Q", format=".1f")
        )
        st.altair_chart(style_chart((bars_l + labels_l).properties(height=270)), width="stretch")

    st.markdown(
        '<div class="insight-line"><strong>Catatan:</strong> Semakin panjang <em>lead time</em>, semakin tinggi pula tingkat pembatalan. Pada data penuh, pembatalan naik dari 8,4% (0–7 hari) menjadi 40,8% (&gt;365 hari).</div>',
        unsafe_allow_html=True,
    )

    col3, col4 = st.columns(2, gap="large")

    # 3. Deposit type
    with col3:
        st.markdown('<div class="section-title">Pembatalan per Jenis Deposit</div>', unsafe_allow_html=True)
        st.markdown('<div class="section-desc">Perbandingan risiko pembatalan berdasarkan kebijakan deposit.</div>', unsafe_allow_html=True)

        dep_df = (
            filtered.groupby("deposit_type", as_index=False)
            .agg(total=("is_canceled", "count"), rate=("is_canceled", lambda s: s.mean() * 100))
            .sort_values("rate", ascending=False)
        )
        base_d = alt.Chart(dep_df).encode(
            x=alt.X("deposit_type:N", title=None, sort="-y", axis=alt.Axis(labelAngle=0)),
            y=alt.Y("rate:Q", title="Tingkat Pembatalan (%)", scale=alt.Scale(domain=[0, 108])),
            tooltip=[
                alt.Tooltip("deposit_type:N", title="Deposit"),
                alt.Tooltip("total:Q", title="Total Booking", format=","),
                alt.Tooltip("rate:Q", title="Pembatalan (%)", format=".1f"),
            ],
        )
        bars_d = base_d.mark_bar(width=48).encode(
            color=alt.Color(
                "deposit_type:N",
                scale=alt.Scale(
                    domain=["Non Refund", "No Deposit", "Refundable"],
                    range=[ACCENT, PRIMARY, GRAY_LIGHT],
                ),
                legend=None,
            )
        )
        labels_d = base_d.mark_text(dy=-7, font="Fira Code, monospace", fontSize=11, color=INK).encode(
            text=alt.Text("rate:Q", format=".1f")
        )
        st.altair_chart(style_chart((bars_d + labels_d).properties(height=265)), width="stretch")

    # 4. Market segment
    with col4:
        st.markdown('<div class="section-title">Pembatalan per Segmen Pasar</div>', unsafe_allow_html=True)
        st.markdown('<div class="section-desc">Diurutkan dari tingkat pembatalan tertinggi ke terendah.</div>', unsafe_allow_html=True)

        seg_df = (
            filtered.groupby("market_segment", as_index=False)
            .agg(total=("is_canceled", "count"), rate=("is_canceled", lambda s: s.mean() * 100))
            .sort_values("rate", ascending=False)
        )
        base_s = alt.Chart(seg_df).encode(
            y=alt.Y("market_segment:N", title=None, sort="-x"),
            x=alt.X("rate:Q", title="Tingkat Pembatalan (%)", scale=alt.Scale(domain=[0, max(45, seg_df["rate"].max() + 8)])),
            tooltip=[
                alt.Tooltip("market_segment:N", title="Segmen"),
                alt.Tooltip("total:Q", title="Total Booking", format=","),
                alt.Tooltip("rate:Q", title="Pembatalan (%)", format=".1f"),
            ],
        )
        bars_s = base_s.mark_bar(color=PRIMARY, height=20)
        labels_s = base_s.mark_text(align="left", dx=5, font="Fira Code, monospace", fontSize=10, color=INK).encode(
            text=alt.Text("rate:Q", format=".1f")
        )
        st.altair_chart(style_chart((bars_s + labels_s).properties(height=265)), width="stretch")

    st.markdown(
        '<div class="insight-line"><strong>Catatan:</strong> <code>Non Refund</code> mencatat anomali pembatalan sangat tinggi (94,7% pada data penuh, meski volumenya hanya 1,19%). Dari sisi segmen, <code>Online TA</code> menyumbang volume terbesar (59,1%) dengan tingkat pembatalan tertinggi (35,4%).</div>',
        unsafe_allow_html=True,
    )

# ===================== TAB 2 =====================
with tab_seasonal:
    monthly = (
        filtered.groupby(["arrival_date_month", "month_short", "hotel"], observed=False, as_index=False)
        .agg(
            total_booking=("is_canceled", "count"),
            avg_adr=("adr", "mean"),
            cancel_rate=("is_canceled", lambda s: s.mean() * 100),
        )
    )
    monthly = monthly[monthly["total_booking"] > 0]
    month_short_order = [MONTH_SHORT[m] for m in MONTH_ORDER]

    # Garis solid biru slate untuk City Hotel, garis putus-putus terracotta untuk Resort Hotel
    color_scale = alt.Scale(domain=["City Hotel", "Resort Hotel"], range=[PRIMARY, ACCENT])
    dash_scale = alt.Scale(domain=["City Hotel", "Resort Hotel"], range=[[1, 0], [5, 4]])

    st.markdown('<div class="section-title">Pola Musiman Jumlah Booking</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-desc">Garis solid: City Hotel — garis putus-putus: Resort Hotel.</div>', unsafe_allow_html=True)

    line_booking = (
        alt.Chart(monthly)
        .mark_line(point=True, strokeWidth=2)
        .encode(
            x=alt.X("month_short:N", title="Bulan Kedatangan", sort=month_short_order, axis=alt.Axis(labelAngle=0)),
            y=alt.Y("total_booking:Q", title="Jumlah Booking"),
            color=alt.Color("hotel:N", title="Tipe Hotel", scale=color_scale),
            strokeDash=alt.StrokeDash("hotel:N", title="Tipe Hotel", scale=dash_scale),
            tooltip=[
                alt.Tooltip("arrival_date_month:N", title="Bulan"),
                alt.Tooltip("hotel:N", title="Hotel"),
                alt.Tooltip("total_booking:Q", title="Total Booking", format=","),
                alt.Tooltip("cancel_rate:Q", title="Pembatalan (%)", format=".1f"),
            ],
        )
        .properties(height=270)
    )
    st.altair_chart(style_chart(line_booking), width="stretch")

    st.markdown('<div class="section-title">Pola Musiman Rata-rata ADR (€)</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-desc">Rata-rata tarif kamar harian sepanjang tahun per tipe hotel.</div>', unsafe_allow_html=True)

    line_adr = (
        alt.Chart(monthly)
        .mark_line(point=True, strokeWidth=2)
        .encode(
            x=alt.X("month_short:N", title="Bulan Kedatangan", sort=month_short_order, axis=alt.Axis(labelAngle=0)),
            y=alt.Y("avg_adr:Q", title="Rata-rata ADR (€)"),
            color=alt.Color("hotel:N", title="Tipe Hotel", scale=color_scale),
            strokeDash=alt.StrokeDash("hotel:N", title="Tipe Hotel", scale=dash_scale),
            tooltip=[
                alt.Tooltip("arrival_date_month:N", title="Bulan"),
                alt.Tooltip("hotel:N", title="Hotel"),
                alt.Tooltip("avg_adr:Q", title="Rata-rata ADR (€)", format=".2f"),
            ],
        )
        .properties(height=270)
    )
    st.altair_chart(style_chart(line_adr), width="stretch")

    st.markdown(
        '<div class="insight-line"><strong>Catatan:</strong> Puncak booking kedua hotel terjadi pada bulan Agustus. Fluktuasi tarif (ADR) Resort Hotel jauh lebih tajam (€48,88 di November hingga €187,57 di Agustus), sedangkan City Hotel relatif stabil (€85,27–€127,98).</div>',
        unsafe_allow_html=True,
    )

    with st.expander("Lihat tabel ringkasan bulanan"):
        pivot_tbl = monthly.pivot(
            index="arrival_date_month", columns="hotel", values=["total_booking", "avg_adr"]
        ).round(2)
        st.dataframe(pivot_tbl, width="stretch")

# ===================== TAB 3 =====================
with tab_model:
    st.markdown('<div class="section-title">Evaluasi Model Prediksi Pembatalan (Tanpa Data Leakage)</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="section-desc">Ringkasan hasil evaluasi pada data uji (17.443 baris) dari notebook. Kolom <code>reservation_status</code> tidak digunakan.</div>',
        unsafe_allow_html=True,
    )

    metrics_df = pd.DataFrame(
        [
            {"Model": "Logistic Regression", "Accuracy": 0.7848, "Precision": 0.6919, "Recall": 0.3935, "F1-Score": 0.5017, "ROC-AUC": 0.7952},
            {"Model": "Decision Tree (max_depth=5)", "Accuracy": 0.7937, "Precision": 0.6964, "Recall": 0.4439, "F1-Score": 0.5422, "ROC-AUC": 0.7843},
        ]
    )
    st.dataframe(metrics_df, width="stretch", hide_index=True)

    st.markdown('<div class="section-title" style="margin-top:1.4rem;">Faktor Terpenting (Decision Tree Feature Importance)</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-desc">Kontribusi relatif fitur dalam membedakan booking batal dan tidak batal.</div>', unsafe_allow_html=True)

    imp_df = pd.DataFrame(
        [
            {"Fitur": "lead_time", "Importance": 0.2280},
            {"Fitur": "total_of_special_requests", "Importance": 0.2260},
            {"Fitur": "market_segment_Online TA", "Importance": 0.1697},
            {"Fitur": "deposit_type_Non Refund", "Importance": 0.1422},
            {"Fitur": "required_car_parking_spaces", "Importance": 0.1156},
            {"Fitur": "previous_cancellations", "Importance": 0.0720},
            {"Fitur": "customer_type_Transient", "Importance": 0.0283},
        ]
    )
    base_i = alt.Chart(imp_df).encode(
        y=alt.Y("Fitur:N", title=None, sort="-x"),
        x=alt.X("Importance:Q", title="Feature Importance", scale=alt.Scale(domain=[0, 0.27])),
        tooltip=[
            alt.Tooltip("Fitur:N"),
            alt.Tooltip("Importance:Q", format=".4f"),
        ],
    )
    bars_i = base_i.mark_bar(color=PRIMARY, height=20)
    labels_i = base_i.mark_text(align="left", dx=5, font="Fira Code, monospace", fontSize=10, color=INK).encode(
        text=alt.Text("Importance:Q", format=".4f")
    )
    st.altair_chart(style_chart((bars_i + labels_i).properties(height=250)), width="stretch")

    st.markdown('<div class="section-title" style="margin-top:1rem;">Rekomendasi Utama</div>', unsafe_allow_html=True)
    st.markdown(
        """
1. **Konfirmasi ulang booking berisiko:** fokuskan pengingat otomatis pada pemesanan `lead_time > 30 hari` di segmen `Online TA`, terutama untuk City Hotel.
2. **Dorong pemesanan langsung (`Direct`):** tawarkan insentif ringan karena tingkat pembatalan `Direct` (14,74%) jauh lebih rendah dibanding `Online TA` (35,39%).
3. **Dynamic pricing & paket low season:** maksimalkan tarif musim puncak (Juli–Agustus) di Resort Hotel dan buat promo staycation pada November–Januari.
4. **Audit kebijakan `Non Refund`:** evaluasi kembali penyebab tingginya pembatalan (94,70%) pada kategori ini.
        """
    )

    with st.expander("Lihat sampel data bersih (100 baris pertama)"):
        cols_preview = [
            "hotel", "is_canceled", "lead_time", "arrival_date_year",
            "arrival_date_month", "total_nights", "total_guests",
            "market_segment", "deposit_type", "adr",
        ]
        st.dataframe(filtered[cols_preview].head(100), width="stretch", hide_index=True)
