import streamlit as st
import yt_dlp
import os
import tempfile
import re
from pathlib import Path


st.set_page_config(
    page_title="YouTube to MP3 Downloader",
    page_icon="🎵",
    layout="centered"
)

st.title("🎵 YouTube to MP3 Downloader")
st.write("Masukkan URL YouTube, lalu aplikasi akan mengambil audio dan mengubahnya menjadi MP3.")


def clean_filename(text):
    text = re.sub(r'[\\/*?:"<>|]', "", text)
    text = text.strip()
    return text[:100] if text else "audio"


def download_youtube_mp3(url, quality):
    temp_dir = tempfile.mkdtemp()

    ydl_opts = {
        "format": "bestaudio/best",
        "outtmpl": os.path.join(temp_dir, "%(title)s.%(ext)s"),
        "noplaylist": True,
        "quiet": True,
        "no_warnings": True,
        "postprocessors": [
            {
                "key": "FFmpegExtractAudio",
                "preferredcodec": "mp3",
                "preferredquality": str(quality),
            }
        ],
    }

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=True)

        title = clean_filename(info.get("title", "audio"))

        mp3_files = list(Path(temp_dir).glob("*.mp3"))

        if not mp3_files:
            raise Exception("File MP3 tidak ditemukan. Pastikan FFmpeg sudah terinstall.")

        mp3_path = mp3_files[0]

        return {
            "title": title,
            "file_path": mp3_path,
            "file_name": f"{title}.mp3"
        }


url = st.text_input("URL YouTube", placeholder="https://www.youtube.com/watch?v=xxxx")

quality = st.selectbox(
    "Kualitas MP3",
    options=[128, 192, 256, 320],
    index=1
)

download_button = st.button("⬇️ Download MP3", type="primary")

if download_button:
    if not url:
        st.warning("Masukkan URL YouTube terlebih dahulu.")
    else:
        try:
            with st.spinner("Sedang memproses video menjadi MP3..."):
                result = download_youtube_mp3(url, quality)

            st.success("Berhasil dikonversi ke MP3!")

            with open(result["file_path"], "rb") as file:
                st.download_button(
                    label="💾 Simpan MP3",
                    data=file,
                    file_name=result["file_name"],
                    mime="audio/mpeg"
                )

            st.audio(str(result["file_path"]))

        except Exception as e:
            st.error(f"Gagal memproses: {e}")
            st.info("Pastikan URL valid dan FFmpeg sudah terinstall di server/komputer.")
