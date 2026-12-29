import base64
import hashlib
import os
from io import BytesIO

import numpy as np
import streamlit as st

from mri_viewer import demo_volume, load_volume, render_slice
from ollama_client import chat

st.set_page_config(page_title="MRI Scanner AI", page_icon="🧠", layout="wide")
st.title("🧠 MRI Scanner AI")
st.caption("MRI görüntüleyici ve Ollama araştırma asistanı")
st.info("Araştırma ve eğitim prototipi. Klinik tanı, tedavi kararı veya gerçek MRI cihazı kontrolü için kullanılmaz.")

with st.sidebar:
    st.header("Görüntü kaynağı")
    uploaded = st.file_uploader("DICOM veya görüntü yükle", type=["dcm", "dicom", "png", "jpg", "jpeg"])
    st.caption("DICOM için tek dosya ve çok kareli görüntüler desteklenir.")
    st.header("Ollama")
    base_url = st.text_input("Ollama adresi", os.getenv("OLLAMA_BASE_URL", "http://127.0.0.1:11434"))
    model = st.text_input("Metin modeli", os.getenv("OLLAMA_MODEL", "qwen2.5:3b"))
    vision = st.checkbox("Görüntü modelini kullan")
    vision_model = st.text_input("Görüntü modeli", os.getenv("OLLAMA_VISION_MODEL", "gemma3:4b"), disabled=not vision)
    if vision:
        st.warning("Seçili görüntü, soru ve sohbet geçmişi yazdığınız Ollama adresine gönderilir. Hasta verisi yüklemeyin.")
    st.caption("Yalnızca güvendiğiniz bir Ollama adresi kullanın.")

try:
    if uploaded:
        data = uploaded.getvalue()
        source_id = hashlib.sha256(data).hexdigest()
        volume = load_volume(data, uploaded.name)
    else:
        source_id = "synthetic-demo"
        volume = demo_volume()
except Exception as exc:
    st.error(f"Görüntü açılamadı: {exc}")
    st.stop()

if st.session_state.get("source_id") != source_id:
    st.session_state.source_id = source_id
    st.session_state.messages = []

viewer, assistant = st.columns([1.25, 1], gap="large")
with viewer:
    st.subheader("Görüntü görüntüleyici")
    if not uploaded:
        st.caption("Sentetik demo görüntüsü · Hasta verisi içermez")
    count, height, width = volume.shape
    a, b, c = st.columns(3)
    a.metric("Kare", count)
    b.metric("Genişlik", width)
    c.metric("Yükseklik", height)
    index = st.slider("Kare seç", 0, count - 1, count // 2) if count > 1 else 0
    frame = volume[index]
    minimum, maximum = float(np.min(frame)), float(np.max(frame))
    if maximum <= minimum:
        maximum = minimum + 1
    low, high = st.slider("Görüntü yoğunluğu aralığı", minimum, maximum, (minimum, maximum))
    image = render_slice(frame, low, high)
    st.image(image, caption=f"Kare {index + 1} / {count}", use_container_width=True)

with assistant:
    st.subheader("Ollama asistanı")
    st.caption("MRI kavramlarını öğrenin ve görüntüleme hakkında sorular sorun.")
    if not vision:
        st.caption("Metin modu piksel verisini incelemez.")
    if st.button("Sohbeti temizle"):
        st.session_state.messages = []
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.write(message["content"])
    prompt = st.chat_input("MRI hakkında bir soru yazın")
    if prompt:
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.write(prompt)
        system = {
            "role": "system",
            "content": "Türkçe yanıt ver. Eğitim amaçlı MRI kavramlarını açıkla. Tanı koyma, hastalık olasılığı veya tedavi önerisi verme. Klinik yorum için radyoloji uzmanına yönlendir. Görüntü görmüyorsan gördüğünü iddia etme.",
        }
        messages = [system] + [dict(m) for m in st.session_state.messages]
        if vision:
            buffer = BytesIO()
            image.save(buffer, format="PNG")
            messages[-1]["images"] = [base64.b64encode(buffer.getvalue()).decode("ascii")]
        try:
            with st.chat_message("assistant"), st.spinner("Ollama yanıtlıyor…"):
                answer = chat(base_url, vision_model if vision else model, messages)
                st.write(answer or "Boş yanıt alındı.")
            st.session_state.messages.append({"role": "assistant", "content": answer})
        except RuntimeError as exc:
            st.error(str(exc))
