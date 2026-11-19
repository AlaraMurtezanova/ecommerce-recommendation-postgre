import pandas as pd
import numpy as np
from sqlalchemy import create_engine, text

# PostgreSQL Bağlantı Bilgisi 
DB_URL = "postgresql://postgres:SIFRENIZ@localhost:5432/ecommerce_rec_db"
engine = create_engine(DB_URL)

# 1. Kaggle CSV dosyasını oku
df = pd.read_csv("amazon.csv")

# Satırlardaki çoklu kullanıcı ID'lerinden ilkini al ve temizle
df['clean_user_id'] = df['user_id'].astype(str).apply(lambda x: x.split(',')[0].strip())
df['clean_user_name'] = df['user_name'].astype(str).apply(lambda x: x.split(',')[0].strip()[:50])

# Fiyat ve puan sütunlarını sayısal formata çevir
df['clean_price'] = (
    df['discounted_price'].astype(str)
    .str.replace('₹', '', regex=False)
    .str.replace(',', '', regex=False)
)
df['clean_price'] = pd.to_numeric(df['clean_price'], errors='coerce').fillna(100.0)

df['clean_rating'] = pd.to_numeric(df['rating'], errors='coerce').fillna(4.0).round().astype(int).clip(1, 5)

# 2. Kullanıcılar (users) tablosunu hazırla
unique_users = df[['clean_user_id', 'clean_user_name']].drop_duplicates(subset=['clean_user_id']).reset_index(drop=True)
unique_users['db_user_id'] = unique_users.index + 1
user_map = dict(zip(unique_users['clean_user_id'], unique_users['db_user_id']))

users_table = pd.DataFrame({
    'user_id': unique_users['db_user_id'],
    'username': unique_users['clean_user_name'],
    'city': np.random.choice(['Istanbul', 'Ankara', 'Izmir', 'Bursa'], len(unique_users))
})

# 3. Ürünler (products) tablosunu hazırla
unique_products = df[['product_id', 'product_name', 'category', 'clean_price']].drop_duplicates(subset=['product_id']).reset_index(drop=True)
unique_products['db_product_id'] = unique_products.index + 1
product_map = dict(zip(unique_products['product_id'], unique_products['db_product_id']))

products_table = pd.DataFrame({
    'product_id': unique_products['db_product_id'],
    'product_name': unique_products['product_name'].str[:100],
    'category': unique_products['category'].astype(str).apply(lambda x: x.split('|')[0][:50]),
    'price': unique_products['clean_price']
})

# 4. Etkileşimler (interactions) tablosunu hazırla
interactions_table = pd.DataFrame({
    'user_id': df['clean_user_id'].map(user_map),
    'product_id': df['product_id'].map(product_map),
    'interaction_type': 'purchase',
    'rating': df['clean_rating']
}).dropna().drop_duplicates(subset=['user_id', 'product_id'])

# 5. Mevcut tabloları temizle ve gerçek Kaggle verilerini PostgreSQL'e yaz
with engine.begin() as conn:
    conn.execute(text("TRUNCATE TABLE user_recommendations, interactions, products, users RESTART IDENTITY CASCADE;"))
    users_table.to_sql('users', conn, if_exists='append', index=False)
    products_table.to_sql('products', conn, if_exists='append', index=False)
    interactions_table.to_sql('interactions', conn, if_exists='append', index=False)

print(f"Başarılı! {len(users_table)} kullanıcı, {len(products_table)} ürün ve {len(interactions_table)} etkileşim PostgreSQL'e aktarıldı.")