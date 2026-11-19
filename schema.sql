-- 1. Kullanıcılar Tablosu
CREATE TABLE users (
    user_id SERIAL PRIMARY KEY,
    username VARCHAR(50) NOT NULL,
    city VARCHAR(50),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 2. Ürünler Tablosu
CREATE TABLE products (
    product_id SERIAL PRIMARY KEY,
    product_name VARCHAR(100) NOT NULL,
    category VARCHAR(50),
    price NUMERIC(10, 2)
);

-- 3. Kullanıcı Etkileşimleri Tablosu (Çoka-Çok İlişki)
CREATE TABLE interactions (
    interaction_id SERIAL PRIMARY KEY,
    user_id INT REFERENCES users(user_id) ON DELETE CASCADE,
    product_id INT REFERENCES products(product_id) ON DELETE CASCADE,
    interaction_type VARCHAR(20) CHECK (interaction_type IN ('view', 'cart', 'purchase')),
    rating INT CHECK (rating BETWEEN 1 AND 5),
    interaction_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 4. Makine Öğrenmesi Model Çıktıları (Öneriler) Tablosu
CREATE TABLE user_recommendations (
    rec_id SERIAL PRIMARY KEY,
    user_id INT REFERENCES users(user_id) ON DELETE CASCADE,
    recommended_product_id INT REFERENCES products(product_id) ON DELETE CASCADE,
    similarity_score NUMERIC(5, 4),
    generated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Performans İndeksleri
CREATE INDEX idx_interactions_user ON interactions(user_id);
CREATE INDEX idx_interactions_product ON interactions(product_id);
CREATE INDEX idx_recommendations_user ON user_recommendations(user_id);