import streamlit as st
import google.generativeai as genai
from PIL import Image

# == 1. KONFIGURASI API GEMINI ==
# Ganti teks di bawah dengan API Key yang Anda dapatkan tadi
GENAI_API_KEY = st.secrets["GEMINI_API_KEY"]
"
genai.configure(api_key=GENAI_API_KEY)

# == 2. PENGATURAN TAMPILAN APLIKASI ==
st.set_page_config(page_title="AI Mini Prompt Generator", layout="centered")
st.title("📸 AI Mini Prompt Generator")
st.write("Unggah foto wajah dan sesuaikan opsi untuk membuat prompt otomatis.")

# Bagian Kiri: Input Gambar dan Opsi
uploaded_file = st.file_uploader("Pilih foto wajah...", type=["jpg", "jpeg", "png"])

col1, col2 = st.columns(2)
with col1:
    opsi_pose = st.selectbox("Pose Karakter", ["Close-up Wajah", "Setengah Badan (Half Body)", "Seluruh Tubuh (Full Body)"])
    opsi_gaya = st.selectbox("Gaya Seni", ["Fotografi Realistis", "Animasi 3D Disney", "Anime Jepang", "Lukisan Cat Air"])
with col2:
    opsi_latar = st.selectbox("Latar Belakang", ["Studio Polos", "Pemandangan Kota Malam", "Hutan Estetik", "Cyberpunk Neon"])
    opsi_cahaya = st.selectbox("Pencahayaan", ["Cahaya Alami (Soft Light)", "Cahaya Studio Tajam", "Golden Hour", "Dramatic Cinematic"])

# == 3. PROSES DATA KETIKA TOMBOL DIKLIK ==
if st.button("Proses & Buat Prompt", type="primary"):
    if uploaded_file is not None:
        try:
            # Membuka gambar yang diunggah
            image = Image.open(uploaded_file)
            st.image(image, caption="Gambar yang Diunggah", width=300)
            
            with st.spinner("Gemini sedang menganalisis gambar dan menyusun opsi..."):
                # Gunakan model Gemini 2.5 Flash yang sangat cepat untuk kombinasi Gambar + Teks
                model = genai.GenerativeModel('gemini-2.5-flash')
                
                # Merangkai Prompt Otomatis di latar belakang berdasarkan pilihan user
                prompt_instruksi = f"""
                Analisis struktur wajah dan fitur dari gambar yang terlampir. 
                Buatlah deskripsi prompt gambar baru yang sangat detail berdasarkan karakteristik wajah tersebut dengan ketentuan berikut:
                - Pose: {opsi_pose}
                - Gaya Seni: {opsi_gaya}
                - Latar Belakang: {opsi_latar}
                - Pencahayaan: {opsi_cahaya}
                
                Tuliskan hasilnya dalam format text prompt bahasa Inggris yang siap disalin untuk generator gambar AI (seperti Midjourney/Stable Diffusion).
                """
                
                # Mengirim gambar dan instruksi teks ke Gemini
                response = model.generate_content([prompt_instruksi, image])
                
                # Menampilkan Hasil di Layar
                st.success("✨ Hasil Prompt Berhasil Dibuat!")
                st.text_area("Salin Prompt Anda di Sini:", value=response.text, height=250)
                
        except Exception as e:
            st.error(f"Terjadi kesalahan: {e}")
    else:
        st.warning("Silakan unggah foto terlebih dahulu!")
