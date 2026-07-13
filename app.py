import streamlit as st
import os
from google import genai
from google.cloud import texttospeech

# Konfigurasi Halaman Streamlit
st.set_page_config(
    page_title="ProVoice Studio - Gemini TTS",
    page_icon="🎙️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Kustomisasi Tampilan Modern (Versi Aman & Bersih)
st.markdown("<style>.main { background-color: #f8f9fa; }</style>", unsafe_allowed_html=True)

# --- SIDEBAR: Pengaturan API & Suara ---
st.sidebar.header("⚙️ Pengaturan Studio")

gemini_key = st.sidebar.text_input("Gemini API Key", type="password", help="Masukkan API Key Gemini Anda")
gcp_json_path = st.sidebar.text_input("GCP Service Account JSON Path", placeholder="path/to/your/key.json", help="Path ke file JSON Google Cloud Anda")

st.sidebar.markdown("---")
st.sidebar.subheader("🎙️ Karakter Suara (Bahasa Indonesia)")

voice_options = {
    "id-ID-Neural2-B (Pria - Tegas/Profesional)": "id-ID-Neural2-B",
    "id-ID-Neural2-C (Wanita - Ramah/Narasi)": "id-ID-Neural2-C",
    "id-ID-Wavenet-A (Wanita - Formal)": "id-ID-Wavenet-A",
    "id-ID-Wavenet-B (Pria - Formal)": "id-ID-Wavenet-B"
}
selected_voice_label = st.sidebar.selectbox("Pilih Model Suara:", list(voice_options.keys()))
selected_voice_code = voice_options[selected_voice_label]

speaking_rate = st.sidebar.slider("Kecepatan Bicara (Speed)", 0.5, 2.0, 1.0, 0.1)
pitch = st.sidebar.slider("Nada Suara (Pitch)", -20.0, 20.0, 0.0, 0.5)

# --- HALAMAN UTAMA ---
st.title("🎙️ ProVoice Studio AI")
st.write("Hasilkan Voice Over profesional berbahasa Indonesia yang natural menggunakan kecerdasan Gemini dan Google Neural TTS.")

col1, col2 = st.columns([1, 1], gap="large")

with col1:
    st.subheader("📝 Naskah Input")
    user_text = st.text_area(
        "Masukkan teks atau naskah iklan/narasi Anda di sini:",
        height=250,
        placeholder="Contoh: Selamat datang di presentasi produk terbaru kami..."
    )
    enhance_script = st.checkbox("Sempurnakan naskah dengan Gemini AI (Agar terdengar lebih luwes)")

with col2:
    st.subheader("🎧 Studio Output")
    
    if st.button("Generate Voice Over"):
        if not gemini_key or not gcp_json_path:
            st.error("Silakan lengkapi Gemini API Key dan GCP JSON Path di sidebar!")
        elif not user_text.strip():
            st.warning("Naskah tidak boleh kosong.")
        else:
            with st.spinner("Sedang memproses..."):
                try:
                    final_text = user_text
                    
                    if enhance_script:
                        os.environ["GEMINI_API_KEY"] = gemini_key
                        client = genai.Client()
                        
                        prompt = (
                            f"Ubah teks berikut menjadi naskah voice over yang terdengar sangat natural, "
                            f"profesional, dan enak didengar dalam bahasa Indonesia. Jangan sertakan instruksi panggung, "
                            f"cukup teks bersih siap baca:\n\n{user_text}"
                        )
                        
                        response = client.models.generate_content(
                            model='gemini-1.5-flash',
                            contents=prompt,
                        )
                        final_text = response.text
                        st.info("💡 **Naskah dioptimalkan oleh Gemini AI:**")
                        st.caption(final_text)

                    os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = gcp_json_path
                    tts_client = texttospeech.TextToSpeechClient()
                    
                    synthesis_input = texttospeech.SynthesisInput(text=final_text)
                    
                    voice = texttospeech.VoiceSelectionParams(
                        language_code="id-ID",
                        name=selected_voice_code
                    )
                    
                    audio_config = texttospeech.AudioConfig(
                        audio_encoding=texttospeech.AudioEncoding.MP3,
                        speaking_rate=speaking_rate,
                        pitch=pitch
                    )
                    
                    response_tts = tts_client.synthesize_speech(
                        input=synthesis_input, voice=voice, audio_config=audio_config
                    )
                    
                    st.success("🎉 Voice Over berhasil dibuat!")
                    st.audio(response_tts.audio_content, format="audio/mp3")
                    
                    st.download_button(
                        label="⬇️ Unduh Audio (MP3)",
                        data=response_tts.audio_content,
                        file_name="provoice_output.mp3",
                        mime="audio/mp3"
                    )
                    
                except Exception as e:
                    st.error(f"Terjadi kesalahan: {e}")

st.markdown("---")
st.caption("ProVoice Studio © 2026 - Powered by Gemini & Google Cloud Tech")
