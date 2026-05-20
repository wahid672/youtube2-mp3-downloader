import streamlit as st
import yt_dlp
import os
import tempfile
import re
from pathlib import Path


# =========================
# Konfigurasi Halaman
# =========================
st.set_page_config(
    page_title="YouTube to MP3 Downloader",
    page_icon="🎵",
    layout="centered"
)


# =========================
# Custom CSS
# =========================
st.markdown(
    """
    <style>
    .main-title {
        font-size: 46px;
        font-weight: 800;
        margin-bottom: 10px;
    }

    .sub-title {
        font-size: 18px;
        color: #cccccc;
        margin-bottom: 30px;
    }

    .info-box {
        padding: 15px;
        border-radius: 10px;
        background-color: #13213a;
        color: #8ec5ff;
        margin-top: 20px;
    }

    .warning-box {
        padding: 15px;
        border-radius: 10px;
        background-color: #3a1a1a;
        color: #ffb3b3;
        margin-top: 20px;
    }
    </style>
    """,
    unsafe_allow_html=True
)


# =========================
# Judul Aplikasi
# =========================
st.markdown(
    """
    <div class="main-title">🎵 YouTube to MP3 Downloader</div>
    <div class="sub-title">
        Masukkan URL YouTube, lalu aplikasi akan mengambil audio dan mengubahnya menjadi MP3.
    </div>
    """,
    unsafe_allow_html=True
)


# =========================
# Fungsi Membersihkan Nama File
# =========================
def clean_filename(text):
    text = re.sub(r'[\\/*?:"<>|]', "", text)
    text = text.strip()
    return text[:100] if text else "audio"


# =========================
# Fungsi Download MP3
# =========================
def download_youtube_mp3(url, quality):
    temp_dir = tempfile.mkdtemp()

    ydl_opts = {
        "format": "bestaudio/best",
        "outtmpl": os.path.join(temp_dir, "%(title)s.%(ext)s"),
        "noplaylist": True,
        "quiet": True,
        "no_warnings": True,

        # Membantu akses dari server cloud
        "http_headers": {
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/120.0.0.0 Safari/537.36"
            )
        },

        # Konversi ke MP3 memakai FFmpeg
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


# =========================
# Form Input
# =========================
url = st.text_input(
    "URL YouTube",
    placeholder="https://www.youtube.com/watch?v=xxxx"
)

quality = st.selectbox(
    "Kualitas MP3",
    options=[128, 192, 256, 320],
    index=1
)

download_button = st.button("⬇️ Download MP3", type="primary")


# =========================
# Proses Download
# =========================
if download_button:
    if not url:
        st.warning("Masukkan URL YouTube terlebih dahulu.")
    else:
        try:
            with st.spinner("Sedang memproses video menjadi MP3..."):
                result = download_youtube_mp3(url, quality)

            st.success("Berhasil dikonversi ke MP3!")

            st.write(f"**Judul:** {result['title']}")

            with open(result["file_path"], "rb") as file:
                st.download_button(
                    label="💾 Simpan MP3",
                    data=file,
                    file_name=result["file_name"],
                    mime="audio/mpeg"
                )

            st.audio(str(result["file_path"]))

        except Exception as e:
            error_text = str(e)

            if "Video unavailable" in error_text:
                st.error("Video tidak tersedia atau tidak bisa diakses dari server Streamlit Cloud.")
                st.info(
                    "Penyebab umum: video private, age-restricted, region-restricted, "
                    "atau YouTube memblokir akses dari server cloud."
                )

            elif "Sign in to confirm" in error_text:
                st.error("Video membutuhkan login YouTube.")
                st.info(
                    "Streamlit Cloud tidak bisa mengakses video yang membutuhkan login/cookie."
                )

            elif "Requested format is not available" in error_text:
                st.error("Format audio tidak tersedia untuk video ini.")
                st.info("Coba gunakan video lain atau ubah kualitas MP3.")

            elif "ffmpeg" in error_text.lower():
                st.error("FFmpeg belum terinstall atau belum terbaca.")
                st.info("Pastikan file packages.txt berisi: ffmpeg")

            elif "HTTP Error 403" in error_text or "403" in error_text:
                st.error("Akses ke video ditolak oleh YouTube.")
                st.info(
                    "Biasanya ini karena YouTube membatasi akses dari server cloud. "
                    "Coba video lain atau deploy di VPS sendiri."
                )

            elif "HTTP Error 429" in error_text or "Too Many Requests" in error_text:
                st.error("Terlalu banyak request ke YouTube.")
                st.info("Tunggu beberapa saat lalu coba lagi.")

            else:
                st.error(f"Gagal memproses: {e}")


# =========================
# Catatan
# =========================
st.markdown("---")
st.caption(
    "Gunakan aplikasi ini hanya untuk konten yang Anda miliki sendiri, berizin, "
    "public domain, atau memang diperbolehkan untuk diunduh."
)
