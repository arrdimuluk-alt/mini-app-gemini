import streamlit as st
import google.generativeai as genai
from PIL import Image
import json

# 1. Pengaturan Halaman & API Key (Aman pake Secrets bawaan lu)
st.set_page_config(page_title="Prompt Generator PRO", page_icon="📸", layout="wide")

# Mengambil API KEY secara aman dari rahasia Streamlit Cloud lu
GENAI_API_KEY = st.secrets["GEMINI_API_KEY"]
genai.configure(api_key=GENAI_API_KEY)

# 2. Kamus Modifikasi Komplit 9 Menu
MODIFIERS = {
    "Gender": {"Bawaan Gambar": "", "Pria (Male)": "male", "Wanita (Female)": "female", "Androgini": "androgynous", "Cyborg / Mecha": "cyborg mecha"},
    "Ekspresi": {"Bawaan Gambar": "", "Senang / Tersenyum": "happy, smiling broadly", "Sedih / Menangis": "sad, crying tears", "Marah / Agresif": "angry, fierce expression", "Datar / Dingin": "stoic, emotionless, cold gaze", "Menggoda": "smirking, seductive look", "Model High-Fashion": "high-fashion pout, neutral intense model gaze"},
    "Pose": {"Bawaan Gambar": "", "Berdiri Tegak": "standing up straight, confident posture", "Duduk Santai": "sitting casually, relaxed pose", "Beraksi / Dinamis": "dynamic action pose, mid-movement", "Berbaring": "lying down elegantly", "Membelakangi Kamera": "looking back over shoulder, turned away", "Model Busana (Pinggang)": "fashion model pose with hands on hips", "Model Busana (Runway)": "runway walk pose, mid-stride"},
    "Wajah & Rambut": {"Bawaan Gambar": "", "Gaya K-Pop Idol": "k-pop idol face, glass skin, soft facial features", "Edgy Streetwear": "edgy aesthetic, wolf cut hairstyle, subtle facial piercings", "Messy Bun Kekinian": "stylish messy bun, casual face-framing strands", "Classic Slicked Back": "high-fashion slicked back wet-look hair", "Undercut Modern": "modern undercut hairstyle, sharp jawline"},
    "Sudut Kamera": {"Bawaan Gambar": "", "Close Up (Wajah)": "extreme close-up shot, focusing on face", "Medium Shot (Setengah Badan)": "medium shot, waist up", "Cowboy Shot (Paha ke Atas)": "cowboy shot, thighs up", "Full Body (Seluruh Tubuh)": "full body shot, showing head to toe", "High Angle (Dari Atas)": "high angle shot, looking down", "Low Angle (Dari Bawah)": "low angle shot, looking up heroically"},
    "Latar Belakang": {"Bawaan Gambar": "", "Kota Cyberpunk": "neon-lit cyberpunk city street at night", "Hutan Fantasi": "lush magical fantasy forest with glowing plants", "Ruangan Modern": "minimalist modern luxury apartment interior", "Studio Gelap": "solid dark studio background", "Luar Angkasa": "deep space with stars and nebulae background", "Jalanan Kota Urban": "bustling urban downtown street, blurred background"},
    "Pencahayaan": {"Bawaan Gambar": "", "Cinematic Dramatic": "cinematic dramatic lighting, high contrast", "Natural / Siang Hari": "bright natural sunlight, clear day", "Neon / Cyberpunk": "vibrant neon lighting, pink and blue hues", "Golden Hour": "golden hour lighting, warm sunset glow", "Moody / Gelap": "moody dark lighting, heavy shadows, rim light", "Studio High Key": "studio high key lighting, soft shadows"},
    "Tone Warna": {"Bawaan Gambar": "", "Warm (Hangat)": "warm color palette, gold and amber tones", "Cool (Dingin)": "cool color palette, blue and silver undertones", "Monochrome (Hitam Putih)": "monochromatic, artistic black and white", "Vintage Sepia": "vintage sepia color grading, nostalgic mood", "Vibrant / Saturated": "highly saturated colors, vibrant and vivid"},
    "Gaya Seni": {"Bawaan Gambar": "", "Fotografi Realistis": "hyper-realistic photography, 8k resolution, raw photo, highly detailed skin texture", "Anime / Manga": "high quality anime style, studio ghibli, cel shaded", "Lukisan Cat Minyak": "classical oil painting, textured brush strokes, masterpiece", "Ilustrasi Komik 2D": "western comic book illustration style, ink outlines", "3D Render (Pixar)": "3d octane render, pixar style, soft lighting"}
}

# 3. Tampilan Header Aplikasi
st.title("📸 AI Prompt Generator PRO")
st.write("Menerjemahkan gambar model menjadi prompt terperinci dengan opsi modifikasi komplit.")
st.divider()

# Layout Kolom (Kiri untuk Upload, Kanan untuk Dropdown)
col1, col2 = st.columns([1, 1.2])

with col1:
    st.subheader("1. Unggah Gambar")
    main_img_file = st.file_uploader("Upload Gambar Utama (Referensi Karakter & Pose)", type=["jpg", "png", "jpeg"])
    detail_img_file = st.file_uploader("Upload Gambar Detail Wajah (Opsional)", type=["jpg", "png", "jpeg"])
    
    if main_img_file:
        st.image(main_img_file, caption="Gambar Utama", use_column_width=True)
    if detail_img_file:
        st.image(detail_img_file, caption="Gambar Detail Wajah", use_column_width=True)

with col2:
    st.subheader("2. Penyunting & Modifikasi Karakter")
    
    # Membuat dropdown otomatis dalam bentuk grid 2 kolom
    selections = {}
    cols = st.columns(2)
    
    for i, (key, options) in enumerate(MODIFIERS.items()):
        with cols[i % 2]:
            selected_label = st.selectbox(key, list(options.keys()))
            selections[key] = options[selected_label]
            
    st.divider()
    analyze_btn = st.button("🚀 Proses & Buat Prompt PRO", use_container_width=True, type="primary")

# 4. Logika Pemrosesan AI Gemini
if analyze_btn:
    if not main_img_file:
        st.error("Bro, jangan lupa upload Gambar Utama dulu!")
    else:
        with st.spinner("🤖 AI sedang menerawang gambar lu... Tunggu bentar..."):
            try:
                main_img = Image.open(main_img_file)
                images_to_send = [main_img]
                
                prompt_text = "Extract details from this character. Return a JSON with keys: physical_appearance, clothing, pose, expression, camera_angle, background, lighting, art_style."
                
                if detail_img_file:
                    detail_img = Image.open(detail_img_file)
                    images_to_send.append(detail_img)
                    prompt_text += " Use the second image specifically for face and hair details."

                # Memakai model Gemini Flash untuk kombinasi Teks + Gambar
                model = genai.GenerativeModel('gemini-1.5-flash')
                response = model.generate_content([prompt_text] + images_to_send)
                
                # Membersihkan teks respon agar menjadi format JSON murni
                raw_text = response.text.strip().replace('```json', '').replace('```', '')
                ai_data = json.loads(raw_text)
                
                # 5. Meracik Susunan Prompt Akhir Bahasa Inggris
                parts = []
                
                face_hair = selections["Wajah & Rambut"]
                physical = ai_data.get("physical_appearance", "A detailed character")
                if selections["Gender"]:
                    physical = f"A {selections['Gender']} character, {physical}"
                
                subject = f"{physical}, having {face_hair}" if face_hair else physical
                parts.append(f"Subject: {subject}")
                
                if ai_data.get("clothing"):
                    parts.append(f"Wearing: {ai_data.get('clothing')}")
                
                elements = [
                    ("Expression:", selections["Ekspresi"] or ai_data.get("expression")),
                    ("Pose:", selections["Pose"] or ai_data.get("pose")),
                    ("Camera Angle:", selections["Sudut Kamera"] or ai_data.get("camera_angle")),
                    ("Background:", selections["Latar Belakang"] or ai_data.get("background")),
                    ("Lighting:", selections["Pencahayaan"] or ai_data.get("lighting")),
                    ("Color Tone:", selections["Tone Warna"]),
                    ("Style:", selections["Gaya Seni"] or ai_data.get("art_style"))
                ]
                
                for prefix, val in elements:
                    if val:
                        parts.append(f"{prefix} {val}")
                        
                parts.append("masterpiece, best quality, highly detailed, sharp focus, 8k")
                final_prompt = ", ".join(parts)
                
                # Tampilkan Hasil Akhir ke Layar
                st.success("✨ Hasil Prompt Berhasil Dibuat!")
                st.subheader("Prompt Siap Pakai (Output):")
                st.code(final_prompt, language="text")
                
            except Exception as e:
                st.error(f"Terjadi kesalahan teknis: {e}")
