import pandas as pd
import numpy as np
from sqlalchemy import create_engine, text
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error

# 1. PostgreSQL Bağlantısı 
DB_URL = "postgresql://postgres:SIFRENIZ@localhost:5432/ecommerce_rec_db"
engine = create_engine(DB_URL)

def run_recommendation_pipeline():
    # 2. Verinin Model İçin SQL Sorgusu ile Çekilmesi (JOIN Kullanımı)
    query = """
    SELECT i.user_id, i.product_id, p.product_name, i.rating
    FROM interactions i
    JOIN products p ON i.product_id = p.product_id;
    """
    df = pd.read_sql(query, engine)
    print(f"Veritabanından çekilen etkileşim kaydı sayısı: {len(df)}")

    # 3. Eğitim ve Test Ayrımı (%80 Eğitim, %20 Test)
    train_data, test_data = train_test_split(df, test_size=0.2, random_state=42)

    # Eğitim verisinden Kullanıcı-Ürün Matrisi oluşturma
    train_matrix = train_data.pivot_table(index='user_id', columns='product_id', values='rating').fillna(0)
    
    # 4. Makine Öğrenmesi Algoritması: User-Based Cosine Similarity
    user_similarity = cosine_similarity(train_matrix)
    user_sim_df = pd.DataFrame(user_similarity, index=train_matrix.index, columns=train_matrix.index)

    # 5. Model Performansı Ölçümü (Gerçekçi Test RMSE Hesaplama)
    preds, actuals = [], []
    global_mean = train_data['rating'].mean()

    for _, row in test_data.iterrows():
        u, p, r = row['user_id'], row['product_id'], row['rating']
        if u in user_sim_df.index and p in train_matrix.columns:
            sim_scores = user_sim_df[u].drop(u)
            item_ratings = train_matrix[p].drop(u)
            mask = (item_ratings > 0) & (sim_scores > 0)
            if mask.sum() > 0:
                pred_rating = np.dot(sim_scores[mask], item_ratings[mask]) / (sim_scores[mask].sum() + 1e-9)
            else:
                pred_rating = global_mean
        else:
            pred_rating = global_mean
            
        preds.append(pred_rating)
        actuals.append(r)

    rmse = np.sqrt(mean_squared_error(actuals, preds))
    print(f"Model Performansı -> Test RMSE Hata Oranı: {rmse:.4f}")

    # 6. Tüm Veri Üzerinden Her Kullanıcı İçin En İyi 3 Öneriyi Üretme
    full_matrix = df.pivot_table(index='user_id', columns='product_id', values='rating').fillna(0)
    full_sim = cosine_similarity(full_matrix)
    np.fill_diagonal(full_sim, 0)  # Kullanıcının kendisiyle benzerliğini sıfırla

    # Vektörel matris çarpımı ile tüm skorları saniyeler içinde hesapla
    sim_sums = np.abs(full_sim).sum(axis=1, keepdims=True) + 1e-9
    predicted_scores = np.dot(full_sim, full_matrix.values) / sim_sums
    pred_df = pd.DataFrame(predicted_scores, index=full_matrix.index, columns=full_matrix.columns)

    recommendations_to_save = []
    for user_id in full_matrix.index:
        # Kullanıcının daha önce etkileşime girmediği ürünleri filtrele
        unseen_mask = full_matrix.loc[user_id] == 0
        user_preds = pred_df.loc[user_id][unseen_mask]
        
        # En yüksek skorlu ilk 3 ürünü al
        top_3 = user_preds.sort_values(ascending=False).head(3)
        for prod_id, score in top_3.items():
            recommendations_to_save.append({
                'user_id': int(user_id),
                'recommended_product_id': int(prod_id),
                'similarity_score': round(float(score), 4)
            })

    rec_df = pd.DataFrame(recommendations_to_save)
    
    # 7. Sonuçların PostgreSQL Veritabanına Geri Yazılması
    with engine.begin() as conn:
        conn.execute(text("TRUNCATE TABLE user_recommendations RESTART IDENTITY;"))
        rec_df.to_sql('user_recommendations', conn, if_exists='append', index=False)
    
    print(f"Toplam {len(rec_df)} adet öneri kaydı 'user_recommendations' tablosuna geri yazıldı!")

if __name__ == "__main__":
    run_recommendation_pipeline()