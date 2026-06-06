import streamlit as st
import os
import json
from groq import Groq
from dotenv import load_dotenv

# .env dosyasındaki ortam değişkenlerini yükle
load_dotenv()

# Groq istemcisini başlat
client = Groq(api_key=os.environ.get("GROQ_API_KEY"))

# Web sitesi sayfa ayarları
st.set_page_config(page_title="What Can I Cook?", page_icon="🍳", layout="centered")
st.title("🍳 What Can I Cook? (Ne Pişirebilirim?)")
st.write("Evinizdeki malzemeleri girin, Şef Yapay Zeka size özel tarifler üretsin!")

# Kullanıcı Giriş Alanları (Arayüz Tasarımı)
zorunlu = st.text_input("Zorunlu Malzemeler (Must-Have):", placeholder="Örn: Tavuk, Mantar, Krema")
isteğe_bagli = st.text_input("Evdeki Diğer Malzemeler (İsteğe Bağlı):", placeholder="Örn: Kaşar peyniri, Sarımsak")

col1, col2, col3 = st.columns(3)
with col1:
    mutfak = st.selectbox("Mutfak Türü:", ["Fark etmez", "Türk", "İtalyan", "Akdeniz", "Meksika"])
with col2:
    diyet = st.selectbox("Diyet Durumu:", ["Yok", "Vegan", "Vejetaryen", "Glutensiz", "Keto"])
with col3:
    kisi = st.number_input("Kaç Kişilik:", min_value=1, max_value=10, value=2)

# Tarif Üretme Butonuna Basıldığında Çalışacak Kısım
if st.button("Şefin Tariflerini Getir ✨", use_container_width=True):
    if not zorunlu:
        st.warning("Lütfen en azından zorunlu malzemeleri giriniz.")
    else:
        with st.spinner("Şef mutfakta düşünüyor, tarifler hazırlanıyor..."):
            try:
                # Yapay zekanın uyması gereken sistem rolü
                system_prompt = "Sen profesyonel bir Şef Yapay Zekasın. Çıktıyı KESİNLİKLE sadece ve sadece JSON formatında vermelisin. JSON dışında hiçbir açıklama, ön metin, kod bloku işareti (```json gibi) veya selamlama ekleme."
                
                # Kullanıcının dinamik verilerini içeren ana prompt
                user_prompt = f"""
                Aşağıdaki parametrelere göre bana 3 farklı yemek tarifi üret.
                - Zorunlu Malzemeler: {zorunlu}
                - Diğer Malzemeler: {isteğe_bagli}
                - Mutfak: {mutfak}
                - Diyet: {diyet}
                - Kişi Sayısı: {kisi}

                JSON Formatı tam olarak şu şemaya birebir uymalıdır:
                {{
                  "recipes": [
                    {{
                      "recipe_name": "Tarif Adı",
                      "cuisine": "Mutfak Türü",
                      "difficulty": "Kolay/Orta/Zor",
                      "prep_time_mins": 15,
                      "cook_time_mins": 20,
                      "total_time_mins": 35,
                      "matched_ingredients_used": ["Kullanılan malzemeler"],
                      "extra_ingredients_needed": ["Ek gereken temel malzemeler"],
                      "instructions": ["1. Adım", "2. Adım"],
                      "chef_tips": "Şef ipucu yazısı"
                    }}
                  ]
                }}
                """

                # Güncel Groq API Çağrısı (llama-3.1-8b-instant)
                completion = client.chat.completions.create(
                    model="llama-3.1-8b-instant",
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt}
                    ],
                    temperature=0.7,
                    response_format={"type": "json_object"}
                )

                # Gelen metni JSON verisine dönüştürme
                response_data = json.loads(completion.choices[0].message.content)
                
                # Alınan tarifleri web sitesi arayüzüne basma
                for recipe in response_data.get("recipes", []):
                    st.subheader(f"🍽️ {recipe['recipe_name']}")
                    
                    # Görsel Metrikler (Mutfak, Zorluk, Süre)
                    c1, c2, c3 = st.columns(3)
                    c1.metric("Mutfak", recipe.get('cuisine', 'Belirtilmedi'))
                    c2.metric("Zorluk", recipe.get('difficulty', 'Orta'))
                    c3.metric("Toplam Süre", f"{recipe.get('total_time_mins', 30)} dk")
                    
                    st.write("**Gerekli Ek Malzemeler:**", ", ".join(recipe.get('extra_ingredients_needed', [])))
                    
                    st.write("**Hazırlanışı:**")
                    for step in recipe.get('instructions', []):
                        st.write(step)
                        
                    st.info(f"💡 **Şefin İpucu:** {recipe.get('chef_tips', 'Afiyet olsun!')}")
                    st.divider()

            except Exception as e:
                st.error(f"Bir hata oluştu: {e}")