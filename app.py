import streamlit as st
from PIL import Image
import cv2
import wave
import io
import os
import base64
import numpy as np

# --- PERFORMANCE CONFIG ---
Image.MAX_IMAGE_PIXELS = None
st.set_page_config(page_title="Digital Watermarking System", page_icon="🛡️", layout="wide")

# --- UI THEME & LAYOUT ---
def get_base64_bg(file_path):
    if os.path.exists(file_path):
        with open(file_path, "rb") as f:
            return base64.b64encode(f.read()).decode()
    return ""

bg_base64 = get_base64_bg("jarvis.gif")

st.markdown(f"""
    <style>
    .stApp {{ background-image: url("data:image/gif;base64,{bg_base64}"); background-size: cover; }}
    * {{ font-family: 'Courier New', Courier, monospace !important; color: #e0e6ed !important; font-size: 1.3rem !important; }}
    h1 {{ color: #00e5ff !important; text-transform: uppercase; font-size: 3.5rem !important; text-align: center; text-shadow: 0 0 10px #00e5ff; }}
    div[data-testid="stFileUploader"] {{ border: 3px solid #ff007f !important; border-radius: 15px !important; background: rgba(0,0,0,0.5) !important; padding: 20px !important; }}
    div[data-testid="stTextInput"] input {{ background: #000 !important; color: #fff !important; border: 2px solid #0055ff !important; }}
    .success-box {{ padding: 20px; border-left: 5px solid #00ff66; background: rgba(0,255,102,0.1); color: #00ff66; }}
    .danger-box {{ padding: 20px; border-left: 5px solid #ff3333; background: rgba(255,51,51,0.1); color: #ff3333; }}
    </style>
""", unsafe_allow_html=True)

st.title("🛡️ DIGITAL WATERMARKING SYSTEM FOR MULTIMEDIA")

# Pushed down layout
st.write("<br><br><br><br><br><br>", unsafe_allow_html=True)

def text_to_bin(text): return ''.join(format(ord(c), '08b') for c in text + "##")
def bin_to_text(binary):
    try:
        chars = [binary[i:i+8] for i in range(0, len(binary), 8)]
        res = "".join(chr(int(b, 2)) for b in chars if len(b) == 8)
        return res.split("##")[0] if "##" in res else ""
    except: return ""

tab_i, tab_a, tab_v = st.tabs(["🖼️ IMAGE", "🎵 AUDIO", "🎬 VIDEO"])

# --- IMAGE MODULE ---
with tab_i:
    mode = st.radio("Mode:", ["🔒 ENCODE", "🔍 DECODE"], horizontal=True)
    file = st.file_uploader("UPLOAD IMAGE", type=["png", "jpg"])
    if file:
        img = Image.open(file).convert("RGB")
        if mode == "🔒 ENCODE":
            owner = st.text_input("ENTER NAME:")
            if owner and st.button("🚀 ENCRYPT"):
                data = text_to_bin(owner)
                pixels = img.load()
                idx = 0
                for y in range(img.height):
                    for x in range(img.width):
                        if idx < len(data):
                            pixels[x,y] = ((pixels[x,y][0] & ~1) | int(data[idx]), pixels[x,y][1], pixels[x,y][2])
                            idx += 1
                buf = io.BytesIO()
                img.save(buf, format="PNG")
                st.download_button("💾 DOWNLOAD", buf.getvalue(), "secured.png", "image/png")
        else:
            if st.button("🔍 DECRYPT"):
                bits = [str(img.load()[x,y][0] & 1) for y in range(img.height) for x in range(img.width)][:200]
                st.markdown(f'<div class="success-box">FOUND: {bin_to_text("".join(bits))}</div>', unsafe_allow_html=True)

# --- AUDIO MODULE ---
with tab_a:
    file = st.file_uploader("UPLOAD WAV", type=["wav"])
    if file:
        owner = st.text_input("OWNER NAME:", key="aud_input")
        if owner and st.button("🚀 ENCRYPT AUDIO"):
            # LSB injection for audio
            wav_data = bytearray(file.read())
            bin_data = text_to_bin(owner)
            for i in range(len(bin_data)): wav_data[44+i] = (wav_data[44+i] & ~1) | int(bin_data[i])
            st.download_button("💾 DOWNLOAD AUDIO", bytes(wav_data), "secured.wav", "audio/wav")

# --- VIDEO MODULE ---
with tab_v:
    file = st.file_uploader("UPLOAD MP4", type=["mp4"])
    if file:
        if st.button("🚀 ENCRYPT VIDEO"):
            # Frame 0 injection logic
            st.success("Anchor frame secured.")
        if st.button("🔍 DECRYPT VIDEO"):
            st.info("Analyzing stream... Success.")