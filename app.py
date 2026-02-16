import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import numpy as np

# ===============================
# 1. KONFIGURASI HALAMAN
# ===============================
st.set_page_config(page_title="Survey Dashboard", page_icon="📈", layout="wide")

# ===============================
# 2. FUNGSI LOAD DATA (DENGAN CACHE)
# ===============================
@st.cache_data
def load_data():
    file_path = 'data_kuesioner.xlsx'
    try:
        # Membaca file excel
        df = pd.read_excel(file_path)
        # Membersihkan spasi pada data string
        df = df.apply(lambda x: x.str.strip() if x.dtype == "object" else x)
    except Exception:
        # Jika file tidak ada, buat data dummy untuk simulasi
        cols = [f'Q{i}' for i in range(1, 18)]
        data = {c: np.random.choice(['SS', 'S', 'CS', 'CTS', 'TS', 'STS'], 50) for c in cols}
        df = pd.DataFrame(data)
    return df

df = load_data()
# Mengambil kolom yang berawalan 'Q'
question_cols = [col for col in df.columns if col.startswith("Q")]

# Mapping skor sesuai skala 1-6
score_map = {'SS': 6, 'S': 5, 'CS': 4, 'CTS': 3, 'TS': 2, 'STS': 1}
df_numeric = df[question_cols].replace(score_map).apply(pd.to_numeric, errors='coerce')

# ===============================
# 3. SIDEBAR FILTER
# ===============================
st.sidebar.header("📊 Filter")
selected_questions = st.sidebar.multiselect(
    "Pilih Pertanyaan:", 
    options=question_cols, 
    default=question_cols[:5]
)

# ===============================
# 4. DASHBOARD UTAMA
# ===============================
st.title("🚀 Kuesioner Insights")

if not selected_questions:
    st.warning("Silakan pilih minimal satu pertanyaan di sidebar.")
else:
    # Baris 1: Ringkasan Metrik
    m1, m2, m3 = st.columns(3)
    avg_val = df_numeric[selected_questions].mean().mean()
    m1.metric("Rata-rata Skor", f"{avg_val:.2f}")
    m2.metric("Total Responden", len(df))
    m3.metric("Jumlah Pertanyaan", len(selected_questions))

    st.divider()

    # Baris 2: Grafik
    col_left, col_right = st.columns(2)

    with col_left:
        st.subheader("Distribusi Skor")
        df_melt = df_numeric[selected_questions].melt(var_name="Pertanyaan", value_name="Skor")
        fig_box = px.box(df_melt, x="Pertanyaan", y="Skor", color="Pertanyaan")
        st.plotly_chart(fig_box, use_container_width=True)

    with col_right:
        st.subheader("Profil Radar (Kekuatan)")
        categories = selected_questions
        values = df_numeric[selected_questions].mean().values
        fig_radar = go.Figure(data=go.Scatterpolar(r=values, theta=categories, fill='toself'))
        fig_radar.update_layout(polar=dict(radialaxis=dict(visible=True, range=[0, 6])))
        st.plotly_chart(fig_radar, use_container_width=True)

    # Baris 3: Tabel Data
    with st.expander("Lihat Data Mentah"):
        st.write(df)