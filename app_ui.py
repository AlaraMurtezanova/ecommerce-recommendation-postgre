import os
import pandas as pd
import streamlit as st
from sqlalchemy import create_engine

st.set_page_config(page_title="E-Ticaret Ürün Öneri Sistemi", page_icon="🛍️", layout="wide")

st.title("🛍️ E-Ticaret Kişiselleştirilmiş Ürün Öneri Sistemi")
st.markdown("PostgreSQL & Python (Kosinüs Benzerliği) tabanlı gerçek zamanlı öneri arayüzü")

DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "5433" if DB_HOST == "localhost" else "5432")
DB_URL = f"postgresql://postgres:12345@{DB_HOST}:{DB_PORT}/ecommerce_rec_db"

@st.cache_resource
def get_engine():
    return create_engine(DB_URL)

engine = get_engine()

# Kullanıcıları çek
users_df = pd.read_sql("SELECT user_id, username, city FROM users ORDER BY user_id", engine)
users_df["label"] = users_df["user_id"].astype(str) + " - " + users_df["username"] + " (" + users_df["city"] + ")"

secilen_etiket = st.selectbox("🔍 Müşteri Seçin:", users_df["label"])
secilen_user_id = int(secilen_etiket.split(" - ")[0])

col1, col2 = st.columns(2)

with col1:
    st.subheader("🛒 Geçmişte Aldığı / Puanladığı Ürünler")
    gecmis_query = f"""
        SELECT p.product_name AS "Ürün Adı", p.category AS "Kategori", p.price AS "Fiyat", i.rating AS "Verdiği Puan"
        FROM interactions i
        JOIN products p ON i.product_id = p.product_id
        WHERE i.user_id = {secilen_user_id}
    """
    gecmis_df = pd.read_sql(gecmis_query, engine)
    st.dataframe(gecmis_df, use_container_width=True, hide_index=True)

with col2:
    st.subheader("✨ Yapay Zeka Tarafından Önerilen En İyi 3 Ürün")
    oneri_query = f"""
        SELECT p.product_name AS "Önerilen Ürün", p.category AS "Kategori", p.price AS "Fiyat", ROUND(r.similarity_score::numeric, 4) AS "Benzerlik Skoru"
        FROM user_recommendations r
        JOIN products p ON r.recommended_product_id = p.product_id
        WHERE r.user_id = {secilen_user_id}
        ORDER BY r.similarity_score DESC
    """
    oneri_df = pd.read_sql(oneri_query, engine)
    st.dataframe(oneri_df, use_container_width=True, hide_index=True)

st.divider()
st.subheader("📈 Görsel Analiz ve Grafikler")
g1, g2 = st.columns(2)

with g1:
    st.markdown("**En Popüler İlk 5 Ürün Kategorisi**")
    kat_df = pd.read_sql(
        'SELECT SPLIT_PART(category, \'|\', 1) AS "Kategori", COUNT(*) AS "Ürün Sayısı" FROM products GROUP BY 1 ORDER BY 2 DESC LIMIT 5',
        engine,
    )
    st.bar_chart(kat_df.set_index("Kategori"))

with g2:
    st.markdown("**Şehirlere Göre Müşteri Dağılımı**")
    sehir_df = pd.read_sql(
        'SELECT city AS "Şehir", COUNT(*) AS "Müşteri Sayısı" FROM users GROUP BY city ORDER BY COUNT(*) DESC',
        engine,
    )
    st.bar_chart(sehir_df.set_index("Şehir"))

st.divider()
st.subheader("📊 Genel Sistem Özeti")
m1, m2, m3, m4 = st.columns(4)
m1.metric("Toplam Müşteri", len(users_df))
m2.metric("Toplam Ürün", pd.read_sql("SELECT COUNT(*) FROM products", engine).iloc[0, 0])
m3.metric("Toplam Etkileşim", pd.read_sql("SELECT COUNT(*) FROM interactions", engine).iloc[0, 0])
m4.metric("Üretilen Öneri", pd.read_sql("SELECT COUNT(*) FROM user_recommendations", engine).iloc[0, 0])