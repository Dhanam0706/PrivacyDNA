import streamlit as st
import numpy as np
from PIL import Image
import pillow_avif
import io
import tempfile
import warnings

warnings.filterwarnings("ignore")

from core.scanner import PrivacyScanner
from core.redactor import PrivacyRedactor
from core.file_handler import extract_text_from_pdf, create_safe_pdf, create_safe_txt

# ==========================================
# PAGE CONFIG
# ==========================================
st.set_page_config(page_title="PrivacyDNA", layout="wide")

# ==========================================
# DARK MODE TOGGLE
# ==========================================
dark_mode = st.toggle("🌙 Dark Mode")

if dark_mode:
    st.markdown("""
        <style>
        .stApp {
            background-color: #0e1117;
            color: white;
        }
        </style>
    """, unsafe_allow_html=True)

st.title("🔐 PrivacyDNA – Smart Privacy Redaction System")

# ==========================================
# LOAD MODELS (Cached)
# ==========================================
@st.cache_resource
def load_models():
    return PrivacyScanner(), PrivacyRedactor()

scanner, redactor = load_models()

# ==========================================
# FILE UPLOADER
# ==========================================
uploaded = st.file_uploader(
    "Upload Image / AVIF / PDF / TXT / Audio",
    type=["jpg", "jpeg", "png", "avif", "pdf", "txt", "mp3", "wav", "m4a"]
)

# ==========================================
# PROCESS FILE
# ==========================================
if uploaded:

    filename = uploaded.name.lower()

    # ================= IMAGE =================
    if any(filename.endswith(ext) for ext in ["jpg", "jpeg", "png", "avif"]):

        image = Image.open(uploaded).convert("RGB")
        img_np = np.array(image)

        with st.spinner("🔍 Scanning image..."):
            pii, faces = scanner.scan_image(img_np)

        selected_pii = pii  # auto redact everything detected

        final_img = redactor.redact_image(
            img_np,
            selected_pii,
            faces
        )

        col1, col2 = st.columns(2)

        with col1:
            st.markdown("### 📄 Original")
            st.image(image, width=500)

        with col2:
            st.markdown("### 🔐 Redacted")
            st.image(final_img, width=500)

        buffer = io.BytesIO()
        Image.fromarray(final_img).save(buffer, format="PNG")
        buffer.seek(0)

        st.download_button(
            "⬇ Download Safe Image",
            data=buffer,
            file_name="safe_image.png",
            mime="image/png"
        )

    # ================= PDF =================
    elif filename.endswith(".pdf"):

        with st.spinner("🔍 Scanning PDF..."):
            text = extract_text_from_pdf(uploaded)
            analysis = scanner.scan_text(text)

        redacted_text = text

        for match in analysis:
            sensitive = redacted_text[match.start():match.end()]
            redacted_text = redacted_text.replace(sensitive, "[REDACTED]")

        st.text_area("Redacted PDF Content", redacted_text, height=300)

        safe_pdf = create_safe_pdf(redacted_text)

        st.download_button(
            "⬇ Download Safe PDF",
            data=safe_pdf,
            file_name="safe_document.pdf",
            mime="application/pdf"
        )

    # ================= TXT =================
    elif filename.endswith(".txt"):

        text = uploaded.read().decode("utf-8")

        with st.spinner("🔍 Scanning Text File..."):
            analysis = scanner.scan_text(text)

        redacted_text = text

        for match in analysis:
            sensitive = redacted_text[match.start():match.end()]
            redacted_text = redacted_text.replace(sensitive, "[REDACTED]")

        st.text_area("Redacted Text", redacted_text, height=300)

        st.download_button(
            "⬇ Download Safe TXT",
            data=create_safe_txt(redacted_text),
            file_name="safe.txt",
            mime="text/plain"
        )

    # ================= AUDIO =================
    elif any(filename.endswith(ext) for ext in ["mp3", "wav", "m4a"]):

        st.audio(uploaded)

        with tempfile.NamedTemporaryFile(delete=True, suffix=".wav") as temp_audio:
            temp_audio.write(uploaded.read())
            temp_audio.flush()

            with st.spinner("🎤 Transcribing & Scanning Audio..."):
                analysis = scanner.scan_audio(temp_audio.name)

        st.subheader("Detected PII in Audio")

        if analysis:
            for match in analysis:
                st.write("• Credit Card Detected")
        else:
            st.success("No PII detected in audio.")