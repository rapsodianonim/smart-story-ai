import re
import html
import hashlib
import time
import os
import asyncio
from io import BytesIO
from pathlib import Path

from PIL import Image, ImageOps
import streamlit as st
from google import genai
from google.genai import types
import edge_tts

# ============================================================
# SMART STORY AI
# Vision AI Gemini + Microsoft Edge Neural TTS
# ============================================================

st.set_page_config(page_title="Smart Story AI", page_icon="📚", layout="wide")


# ---------------------- UI / UX THEME -----------------------
st.markdown("""
<style>
:root{
  --ink:#20204f; --muted:#77799b; --purple:#6542df; --blue:#347ee8;
  --line:#e6e4ff; --surface:#ffffff; --lav:#f5f3ff; --gold:#ffd75e;
}
.stApp{
  background:
    radial-gradient(circle at 8% 16%,#e8f4ff 0,transparent 27%),
    radial-gradient(circle at 92% 22%,#f0eaff 0,transparent 30%),
    linear-gradient(180deg,#f8f9ff 0%,#f2f3ff 100%);
  color:var(--ink);
}
[data-testid="stHeader"]{background:rgba(248,249,255,.72)}
.block-container{max-width:1440px;padding:1.25rem 2rem 3rem}
[data-testid="stHorizontalBlock"]{gap:1.35rem!important;align-items:stretch}
[data-testid="stVerticalBlockBorderWrapper"]{
  background:rgba(255,255,255,.92)!important;
  border:1px solid #e7e4ff!important;border-radius:25px!important;
  box-shadow:0 12px 32px rgba(65,57,140,.075);
  padding:1.25rem 1.35rem!important;
}
[data-testid="stVerticalBlockBorderWrapper"] [data-testid="stVerticalBlock"]{gap:.75rem}
.step-label{
  display:inline-flex;align-items:center;gap:7px;
  font-size:.68rem;font-weight:900;letter-spacing:.15em;color:#7658dc;
  background:#f0edff;border:1px solid #e5dfff;border-radius:20px;
  padding:6px 11px;margin:2px 0 7px;
}
.panel-title{font-size:1.32rem;font-weight:900;color:#242251;margin:0 0 3px;letter-spacing:-.025em}
.panel-subtitle{font-size:.86rem;color:#8585a5;line-height:1.55;margin:0 0 10px}
[data-testid="stFileUploader"]{
  background:linear-gradient(135deg,#fbfaff,#f3f2ff)!important;
  border:1.7px dashed #aaa0f1!important;border-radius:20px!important;
  padding:14px!important;box-shadow:inset 0 1px 0 #fff,0 7px 18px #6551c90c;
  transition:all .2s ease;
}
[data-testid="stFileUploader"]:hover{border-color:#7656e8!important;background:#f8f6ff!important}
[data-testid="stFileUploader"] section{border:0!important;background:transparent!important}
[data-testid="stFileUploader"] button{border-radius:12px!important}
[data-testid="stImage"] img{border-radius:18px;border:1px solid #e9e5ff;box-shadow:0 8px 22px #332c7410}
.upload-hint{
  display:flex;align-items:center;gap:13px;padding:14px 16px;margin:4px 0 8px;
  border:1px solid #ece9ff;border-radius:16px;background:linear-gradient(110deg,#faf9ff,#f2f5ff);
  color:#4d4a7d;
}
.upload-hint .upload-emoji{
  width:48px;height:48px;display:grid;place-items:center;flex:0 0 48px;
  border-radius:15px;background:#e9e5ff;font-size:1.55rem;
}
.upload-hint b{display:block;font-size:.9rem;color:#353064;margin-bottom:3px}
.upload-hint span{font-size:.76rem;color:#8886a8;line-height:1.45}
.step-gap{margin-top:15px}
[data-testid="stSelectbox"]>div>div{
  border-radius:13px!important;border-color:#e1def7!important;background:#fff!important;
}
[data-testid="stSelectbox"] label{font-weight:750!important;color:#45416f!important}
[data-testid="stBaseButton-primary"]{
  background:linear-gradient(100deg,#5837d5,#8060ef)!important;border:0!important;
  color:#fff!important;border-radius:15px!important;min-height:3.25rem!important;
  font-weight:850!important;box-shadow:0 8px 18px #6346dc38;
  transition:transform .18s ease,box-shadow .18s ease;
}
[data-testid="stBaseButton-primary"]:hover{transform:translateY(-2px);box-shadow:0 12px 22px #6346dc45}
[data-testid="stBaseButton-secondary"],[data-testid="stDownloadButton"] button{
  border-radius:13px!important;min-height:2.75rem!important;font-weight:750!important;
  border:1px solid #dedaff!important;background:#fff!important;color:#51418e!important;
}
[data-testid="stAlert"]{border-radius:15px}
.result-stage{
  position:relative;overflow:hidden;min-height:420px;padding:34px 26px;
  border-radius:23px;border:1px solid #e8e3ff;
  background:
    radial-gradient(circle at 50% 0%,rgba(255,255,255,.98),rgba(255,255,255,.55) 48%,transparent 70%),
    linear-gradient(145deg,#fff 0%,#f8f6ff 55%,#eef4ff 100%);
  display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;
  box-shadow:inset 0 1px 0 #fff,0 10px 26px rgba(73,62,145,.06);
}
.result-stage:before,.result-stage:after{
  content:"✦";position:absolute;color:#f4c84c;font-size:1.3rem;opacity:.8
}
.result-stage:before{top:25px;left:28px}.result-stage:after{right:30px;bottom:25px}
.empty-book-icon{
  width:104px;height:104px;display:grid;place-items:center;border-radius:30px;
  background:linear-gradient(145deg,#e8e4ff,#e5f2ff);font-size:3.6rem;
  box-shadow:0 12px 24px #5143a51c;margin-bottom:17px;
}
.result-stage h3{font-size:1.35rem;color:#302b68;font-weight:900;margin:0 0 9px}
.result-stage p{max-width:390px;color:#8583a2;line-height:1.7;font-size:.9rem;margin:0}
.result-stage .stage-chips{display:flex;gap:8px;flex-wrap:wrap;justify-content:center;margin-top:20px}
.result-stage .stage-chips span{font-size:.75rem;font-weight:750;color:#6554b0;background:#efecff;border:1px solid #e4deff;border-radius:30px;padding:7px 12px}
.book-shell{
  display:grid;grid-template-columns:minmax(170px,.82fr) minmax(250px,1.18fr);gap:0;
  background:linear-gradient(120deg,#fff4d7,#fffaf0);border:5px solid #e8c98e;
  border-radius:23px;padding:13px;box-shadow:0 8px 0 #c69b62,0 14px 25px #4c3a7a1c;min-height:380px
}
.book-art{
  border-radius:15px;background:linear-gradient(160deg,#9bdff8,#a4d995 65%,#f0e99c);
  display:flex;flex-direction:column;align-items:center;justify-content:center;min-height:320px;
  position:relative;overflow:hidden
}
.book-art-emoji{font-size:7rem;filter:drop-shadow(0 8px 4px #3332)}
.book-art-caption{font-size:.78rem;font-weight:850;color:#244d5e;background:#ffffffc9;padding:7px 12px;border-radius:18px}
.book-copy{padding:12px 17px;color:#282447}
.ribbon{background:#ffda59;padding:11px 13px;border-radius:10px;font-size:1.08rem;font-weight:900;color:#33227f;text-align:center;margin-bottom:15px;box-shadow:0 3px 0 #e6b83f}
.story-copy{font-size:.95rem;line-height:1.8;white-space:pre-wrap;color:#282447}
.moral{margin-top:16px;padding:12px;background:#e8f7e7;border-left:4px solid #5ca66a;border-radius:10px;color:#285b37;line-height:1.6}
.audio-heading{font-weight:850;color:#28235f;margin:17px 0 8px}
[data-testid="stAudio"]{width:100%;border-radius:16px}
.howto{
  display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap;
  background:#ffffffd9;border:1px solid #e5e1ff;border-radius:22px;padding:18px 22px;
  margin-top:24px;box-shadow:0 8px 22px #5147c20c
}
.howto b{font-size:1rem;color:#29245f}.howto span{font-size:.82rem;font-weight:750;color:#3e3b77}
.howto i{font-style:normal;color:#8a80d9}
.footer{text-align:center;color:#9292b0;font-size:.78rem;padding:20px 0 4px}
@media(max-width:850px){
  .block-container{padding:1rem 1rem 2rem}
  [data-testid="stHorizontalBlock"]{gap:1rem!important}
  .book-shell{grid-template-columns:1fr}.book-art{min-height:190px}
  .howto{justify-content:center}
}
@media(max-width:650px){
  .block-container{padding:1rem .7rem 2rem}
  [data-testid="stVerticalBlockBorderWrapper"]{padding:1rem!important}
  .howto{align-items:flex-start;flex-direction:column}
  .result-stage{min-height:320px;padding:25px 18px}
}
</style>
""", unsafe_allow_html=True)

VISION_MODEL = "gemini-3.5-flash-lite"
HEADER_IMAGE = Path(__file__).with_name("smart_story_ai_header_fantasy.png")


def get_gemini_client():
    """Ambil API key dari Streamlit Secrets atau environment variable."""
    api_key = None
    try:
        api_key = st.secrets.get("GEMINI_API_KEY", None)
    except Exception:
        api_key = None
    api_key = api_key or os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
    if not api_key:
        raise RuntimeError(
            "GEMINI_API_KEY belum ditemukan. Tambahkan API key pada App \u2192 Settings \u2192 Secrets di Streamlit Cloud."
        )
    return genai.Client(api_key=api_key)


def build_prompt(age_group: str, story_length: str, theme: str) -> str:
    word_limits = {
        "Pendek (1–2 menit)": "90–130 kata",
        "Sedang (3–4 menit)": "150–200 kata",
        "Panjang (5–6 menit)": "240–300 kata",
    }
    theme_instruction = (
        f"Tema tambahan: {theme}. Masukkan secara wajar tanpa mengubah kejadian pada gambar."
        if theme.strip()
        else "Gunakan tema positif yang memang cocok dengan aktivitas pada gambar."
    )

    return f"""Tugas: pahami gambar dengan teliti, lalu tulis SATU cerita anak yang menarik dalam bahasa Indonesia.
Pembaca: {age_group}.
Panjang cerita: {word_limits[story_length]}.
{theme_instruction}

SEBELUM MENULIS, AMATI GAMBAR SECARA SISTEMATIS:
1. TOKOH: hitung tokoh yang benar-benar terlihat. Catat ciri visual yang jelas seperti dewasa/anak jika tampak, pakaian, warna pakaian, rambut, dan posisi. Jangan menebak nama atau hubungan keluarga.
2. AKTIVITAS: jelaskan tindakan setiap tokoh berdasarkan pose dan benda yang sedang digunakan. Bedakan aktivitas tiap kelompok tokoh.
3. BENDA: sebutkan benda penting yang benar-benar tampak, misalnya bola, buku, makanan, alat bermain, wadah, atau perlengkapan lainnya.
4. LATAR: amati tempat, permukaan/lantai, tanaman, pohon, langit, cuaca, dan suasana hanya jika terlihat jelas.
5. POSISI: perhatikan siapa/apa yang berada di depan, belakang, kiri, kanan, atau berdekatan. Jangan menciptakan detail posisi yang tidak jelas.
6. PEMERIKSAAN: pastikan cerita tidak menghilangkan aktivitas utama atau mencampur aktivitas satu tokoh dengan tokoh lain.

ATURAN AKURASI:
- Jadikan semua aktivitas utama yang terlihat sebagai inti cerita.
- Jangan menambahkan tokoh, benda, makanan, hewan, lokasi, atau kejadian baru yang tidak terlihat.
- Jangan menyimpulkan hubungan keluarga, nama, umur pasti, perasaan, atau tujuan tokoh sebagai fakta. Imajinasi ringan boleh digunakan untuk dialog, tetapi jangan bertentangan dengan gambar.
- Jika detail tidak jelas, gunakan kata umum atau abaikan; jangan menebak.
- Hindari kalimat berulang dan deskripsi kosong seperti "mereka sangat bahagia" jika tidak mendukung alur.
- Cerita harus terasa seperti dongeng yang mengalir, bukan laporan hasil pengamatan atau daftar objek.
- Buat pembukaan, rangkaian kejadian yang sesuai gambar, dan penutup yang hangat.
- Gunakan kalimat sederhana, alami, dan mudah dibacakan kepada anak.

FORMAT KELUARAN WAJIB:
Judul: [judul singkat]

[2–4 paragraf cerita utuh. Ceritakan aktivitas tokoh secara spesifik dan sesuai gambar.]

Pesan Moral: [satu kalimat singkat yang relevan]

Jangan tampilkan analisis, daftar pengamatan, instruksi, atau penjelasan di luar format tersebut.""".strip()


def normalize_story_text(text: str) -> str:
    """Ubah newline literal dari respons AI menjadi baris baru sebenarnya."""
    if not text:
        return ""
    # Respons model kadang berisi dua karakter literal: backslash dan n.
    text = text.replace("\\r\\n", "\n")
    text = text.replace("\\n", "\n")
    text = text.replace("\\r", "\n")
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def remove_repeated_sentences(text: str) -> str:
    """Hapus kalimat identik yang muncul berulang, tanpa mengubah isi lainnya."""
    paragraphs = [p.strip() for p in re.split(r"\n\s*\n", text.strip()) if p.strip()]
    seen = set()
    cleaned_paragraphs = []
    for paragraph in paragraphs:
        # Pecah berdasarkan akhir kalimat; pertahankan tanda baca.
        sentences = re.split(r"(?<=[.!?])\s+", paragraph)
        kept = []
        for sentence in sentences:
            normalized = re.sub(r"\s+", " ", sentence).strip().lower()
            if normalized and normalized not in seen:
                seen.add(normalized)
                kept.append(sentence.strip())
        if kept:
            cleaned_paragraphs.append(" ".join(kept))
    return "\n\n".join(cleaned_paragraphs)


def optimize_image_for_vision(image_bytes: bytes, max_side: int = 768) -> bytes:
    """Perkecil gambar untuk mempercepat inferensi tanpa mengubah gambar asli."""
    with Image.open(BytesIO(image_bytes)) as source:
        image = ImageOps.exif_transpose(source).convert("RGB")
        image.thumbnail((max_side, max_side), Image.Resampling.LANCZOS)
        buffer = BytesIO()
        image.save(buffer, format="JPEG", quality=78, optimize=True)
        return buffer.getvalue()


def generate_story(image_bytes: bytes, prompt: str, story_length: str) -> str:
    optimized_image = optimize_image_for_vision(image_bytes)
    token_limits = {
        "Pendek (1–2 menit)": 180,
        "Sedang (3–4 menit)": 260,
        "Panjang (5–6 menit)": 380,
    }
    client = get_gemini_client()
    response = client.models.generate_content(
        model=VISION_MODEL,
        contents=[
            prompt,
            types.Part.from_bytes(data=optimized_image, mime_type="image/jpeg"),
        ],
        config=types.GenerateContentConfig(
            temperature=0.20,
            top_p=0.80,
            max_output_tokens=token_limits.get(story_length, 500),
        ),
    )
    story = normalize_story_text(response.text or "")
    if not story:
        raise RuntimeError("Gemini tidak mengembalikan teks cerita. Silakan coba lagi.")
    return remove_repeated_sentences(story)


def make_audio_mp3(text: str) -> bytes:
    """Buat narasi MP3 dengan suara neural perempuan Indonesia Microsoft Edge."""
    if not text or not text.strip():
        raise ValueError("Teks cerita kosong.")

    # Hilangkan label format agar narator tidak membacakan kata "Judul"/
    # "Pesan Moral" secara kaku. Jeda paragraf tetap dipertahankan.
    narration_text = text.strip()
    narration_text = re.sub(r"(?im)^\s*judul\s*:\s*", "", narration_text)
    narration_text = re.sub(r"(?im)^\s*pesan\s*moral\s*:\s*", "Pesan moral. ", narration_text)
    narration_text = re.sub(r"\n{3,}", "\n\n", narration_text).strip()

    async def synthesize() -> bytes:
        communicate = edge_tts.Communicate(
            text=narration_text,
            voice="id-ID-GadisNeural",
            rate="-8%",       # Sedikit lebih lambat untuk cerita anak.
            pitch="+2Hz",      # Sedikit lebih cerah dan hangat.
            volume="+0%",
        )
        audio_buffer = BytesIO()
        async for chunk in communicate.stream():
            if chunk.get("type") == "audio":
                audio_buffer.write(chunk.get("data", b""))
        audio_bytes = audio_buffer.getvalue()
        if not audio_bytes:
            raise RuntimeError("Microsoft Neural TTS tidak menghasilkan audio.")
        return audio_bytes

    # Streamlit menjalankan skrip secara sinkron; asyncio.run cocok untuk
    # menghasilkan satu file MP3 per permintaan audio.
    try:
        return asyncio.run(synthesize())
    except RuntimeError as exc:
        if "asyncio.run() cannot be called" in str(exc):
            raise RuntimeError(
                "Proses audio tidak dapat memulai event loop. Silakan muat ulang aplikasi dan coba lagi."
            ) from exc
        raise



def safe_filename(text: str) -> str:
    cleaned = re.sub(r"[^a-zA-Z0-9_-]+", "_", text.strip())
    return cleaned.strip("_")[:50] or "cerita_anak"


# ------------------------- HEADER ----------------------------
if HEADER_IMAGE.exists():
    st.image(str(HEADER_IMAGE), use_container_width=True)
else:
    st.markdown("""
    <div class="topbar">
      <div class="brand"><span class="brand-icon">✨</span><span><b>Smart Story <em>AI</em></b><small>AI Story Creator for Kids</small></span></div>
    </div>
    """, unsafe_allow_html=True)

# ---------------------- MAIN WORKSPACE -------------------------
left, right = st.columns([0.92, 1.38], gap="large")

with left:
    with st.container(border=True):
        st.markdown('<div class="step-label">LANGKAH 1 · MULAI DARI GAMBAR</div><div class="panel-title">Unggah Gambar Cerita</div><div class="panel-subtitle">Pilih satu gambar yang jelas untuk memulai petualangan cerita.</div>', unsafe_allow_html=True)

        if "story_upload_widget_version" not in st.session_state:
            st.session_state["story_upload_widget_version"] = 0

        if st.session_state.get("current_story_image_hash") or st.session_state.get("story_text"):
            if st.button("↻  Buat Cerita Baru", type="secondary", use_container_width=True):
                old_uploader_key = f"story_image_uploader_{st.session_state['story_upload_widget_version']}"
                for key in (old_uploader_key, "current_story_image_hash", "story_text",
                            "story_audio", "story_audio_name", "story_source_name", "story_elapsed"):
                    st.session_state.pop(key, None)
                st.session_state["story_upload_widget_version"] += 1
                st.rerun()

        uploader_key = f"story_image_uploader_{st.session_state['story_upload_widget_version']}"
        uploaded_image = st.file_uploader(
            "Pilih foto atau ilustrasi anak-anak",
            type=["jpg", "jpeg", "png", "webp"],
            help="Unggah satu gambar. Gunakan tombol Buat Cerita Baru untuk memulai gambar berikutnya.",
            key=uploader_key,
        )

        image_bytes = None
        if uploaded_image is not None:
            image_bytes = uploaded_image.getvalue()
            current_image_hash = hashlib.sha256(image_bytes).hexdigest()
            if st.session_state.get("current_story_image_hash") != current_image_hash:
                st.session_state["current_story_image_hash"] = current_image_hash
                for key in ("story_text", "story_audio", "story_audio_name", "story_source_name", "story_elapsed"):
                    st.session_state.pop(key, None)
            st.image(image_bytes, caption=f"Pratinjau gambar: {uploaded_image.name}", use_container_width=True)
        else:
            st.markdown('<div class="upload-hint"><div class="upload-emoji">🖼️</div><div><b>Gambar ceritamu dimulai di sini</b><span>Seret gambar ke area unggah atau klik tombol di atas.<br>Format JPG · PNG · WEBP</span></div></div>', unsafe_allow_html=True)

        st.markdown('<div class="step-label step-gap">LANGKAH 2 · SESUAIKAN CERITA</div><div class="panel-title">Pengaturan Cerita</div><div class="panel-subtitle">Pilih pengaturan yang sesuai dengan usia dan minat anak.</div>', unsafe_allow_html=True)
        age_group = st.selectbox("👧 Usia Anak", ["3–5 tahun", "6–8 tahun", "9–12 tahun"], index=0)
        story_length = st.selectbox(
            "📚 Panjang Cerita",
            ["Pendek (1–2 menit)", "Sedang (3–4 menit)", "Panjang (5–6 menit)"],
            index=0,
        )
        theme = st.selectbox(
            "🌟 Tema Cerita (opsional)",
            ["", "Persahabatan", "Keberanian", "Kasih sayang", "Petualangan", "Rajin belajar", "Menjaga lingkungan"],
            format_func=lambda value: "Pilih tema cerita" if value == "" else value,
        )

        if st.button("✨  Buat Cerita dengan AI", type="primary", use_container_width=True, disabled=uploaded_image is None):
            try:
                prompt = build_prompt(age_group, story_length, theme)
                started_at = time.perf_counter()
                with st.spinner("AI sedang membaca gambar dan menyusun cerita. Mohon tunggu..."):
                    story = generate_story(image_bytes, prompt, story_length)
                elapsed = time.perf_counter() - started_at
                if story:
                    st.session_state["story_text"] = story
                    st.session_state.pop("story_audio", None)
                    st.session_state["story_source_name"] = uploaded_image.name
                    st.session_state["story_elapsed"] = elapsed
                    st.rerun()
                else:
                    st.error("AI belum menghasilkan cerita. Silakan coba lagi.")
            except Exception as exc:
                st.error("Gagal menganalisis gambar. Periksa GEMINI_API_KEY, kuota API, dan koneksi internet.")
                st.exception(exc)

with right:
    with st.container(border=True):
        st.markdown('<div class="step-label">LANGKAH 3 · HASIL KARYA AI</div><div class="panel-title">Hasil Cerita</div><div class="panel-subtitle">Cerita personal yang dirangkai berdasarkan gambar pilihanmu.</div>', unsafe_allow_html=True)
        if st.session_state.get("story_text"):
            story_text = st.session_state["story_text"].strip()
            lines = story_text.splitlines()
            title = "Petualangan Seru"
            body_lines = []
            moral = ""
            for line in lines:
                clean = line.strip()
                if clean.lower().startswith("judul:"):
                    title = clean.split(":", 1)[1].strip() or title
                elif clean.lower().startswith("pesan moral:"):
                    moral = clean.split(":", 1)[1].strip()
                elif clean:
                    body_lines.append(clean)
            story_body = "\n\n".join(body_lines)
            moral_html = f'<div class="moral"><b>🌱 Pesan Moral</b><br>{html.escape(moral)}</div>' if moral else ""
            st.markdown(
                f'<div class="book-shell"><div class="book-art"><div class="book-art-emoji">🌳</div><div class="book-art-caption">✨ Cerita istimewa untukmu ✨</div></div><div class="book-copy"><div class="ribbon">🌟 {html.escape(title)}</div><div class="story-copy">{html.escape(story_body)}</div>{moral_html}</div></div>',
                unsafe_allow_html=True,
            )
            st.caption(f"✨ Selesai dibuat dalam {st.session_state.get('story_elapsed', 0):.1f} detik")
            st.markdown('<div class="audio-heading">🎧 Dengarkan Narasi Cerita</div>', unsafe_allow_html=True)
            if st.session_state.get("story_audio"):
                st.audio(st.session_state["story_audio"], format="audio/mpeg")
                st.download_button(
                    "⬇️ Unduh Audio (MP3)",
                    data=st.session_state["story_audio"],
                    file_name=st.session_state.get("story_audio_name", f"{safe_filename(title)}.mp3"),
                    mime="audio/mpeg",
                    use_container_width=True,
                )
            else:
                if st.button("🔊 Buat Audio Cerita", type="primary", use_container_width=True):
                    try:
                        with st.spinner("Sedang membuat narasi neural Gadis dengan intonasi alami..."):
                            audio_bytes = make_audio_mp3(story_text)
                        st.session_state["story_audio"] = audio_bytes
                        st.session_state["story_audio_name"] = f"{safe_filename(title)}.mp3"
                        st.rerun()
                    except Exception as exc:
                        st.error("Gagal membuat audio neural. Periksa koneksi internet dan coba kembali.")
                        st.exception(exc)

            st.download_button(
                "⬇️ Unduh Cerita (TXT)",
                data=story_text.encode("utf-8"),
                file_name=f"{safe_filename(title)}.txt",
                mime="text/plain; charset=utf-8",
                use_container_width=True,
            )
        else:
            st.markdown('<div class="result-stage"><div class="empty-book-icon">📖</div><h3>Cerita serumu akan muncul di sini!</h3><p>Unggah gambar di sebelah kiri, pilih usia dan tema cerita, lalu tekan tombol <b>Buat Cerita dengan AI</b>. AI akan mengubah gambar pilihanmu menjadi cerita yang menyenangkan.</p><div class="stage-chips"><span>✨ Cerita personal</span><span>🎧 Narasi suara</span><span>💜 Untuk anak</span></div></div>', unsafe_allow_html=True)

st.markdown("""
<div class="howto">
  <b>💡 Cara Menggunakan Smart Story AI</b>
  <span>🖼️ 1. Unggah Gambar</span><i>→</i><span>⚙️ 2. Atur Cerita</span><i>→</i><span>✨ 3. Proses dengan AI</span><i>→</i><span>📖 4. Baca & Dengarkan</span>
</div>
<div class="footer">Smart Story AI · Cerita dan suara narasi untuk belajar bersama anak 💜</div>
""", unsafe_allow_html=True)
