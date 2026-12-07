import streamlit as st
import streamlit.components.v1 as components
import cv2, numpy as np, io, zipfile
from PIL import Image

st.set_page_config(page_title="Konversi RGB - Keabuan - Biner", layout="wide", initial_sidebar_state="collapsed")

for k, v in [("img_rgb", None), ("img_gray", None), ("img_biner", None), ("app_closed", False), ("zip_bytes", None), ("uploader_key", 0)]:
    if k not in st.session_state: st.session_state[k] = v

st.markdown("""
<style>
.stApp { background-color: #00FFFF !important; }
.block-container { padding: 2rem 1rem !important; max-width: 1050px !important; }
.matlab-title { background: #EDB120; color: #000; font-weight: bold; font-size: clamp(18px, 2.5vw, 22px); text-align: center; padding: 10px 30px; margin: 0 auto 24px; width: fit-content; border-radius: 2px; box-shadow: 0 2px 6px rgba(0,0,0,0.12); }
.img-label { color: #000; font-weight: bold; font-size: 16px; text-align: center; margin-bottom: 8px; }
.empty-box { background: #FFF; color: #555; height: 230px; width: 100%; border: 1px solid #999; box-sizing: border-box; display: flex; flex-direction: column; align-items: center; justify-content: center; font-size: 14px; text-align: center; padding: 12px; }
div[data-testid="stImage"] { background: #FFF !important; padding: 3px !important; border: 1px solid #999 !important; width: fit-content !important; max-width: 100% !important; margin: 0 auto !important; box-sizing: border-box !important; }
div[data-testid="stImage"] img { max-height: 230px !important; width: auto !important; max-width: 100% !important; object-fit: contain !important; display: block !important; opacity: 1 !important; }
.custom-temp-loader { position: absolute !important; top: 0 !important; left: 0 !important; width: 100% !important; height: 100% !important; min-height: 230px !important; background: #FFF !important; border: 1px solid #999 !important; box-sizing: border-box !important; display: flex !important; flex-direction: column !important; align-items: center !important; justify-content: center !important; text-align: center !important; padding: 12px !important; z-index: 50 !important; }
.loader-spin { border: 4px solid #E5E7EB; border-top: 4px solid #EDB120; border-radius: 50%; width: 36px; height: 36px; animation: spin 0.7s linear infinite; margin: 0 auto 10px auto; }
@keyframes spin { 0% { transform: rotate(0deg); } 100% { transform: rotate(360deg); } }
div[data-testid="stButton"], div[data-testid="stDownloadButton"] { width: 100% !important; }
div[data-testid="stButton"] > button, div[data-testid="stDownloadButton"] > button { width: 100% !important; height: 40px !important; background: #F0F0F0 !important; color: #000 !important; border: 1px solid #767676 !important; border-radius: 3px !important; font-weight: 500 !important; font-size: 15px !important; }
div[data-testid="stButton"] > button:hover, div[data-testid="stDownloadButton"] > button:hover { background: #E0E0E0 !important; border-color: #000 !important; }
div[data-testid="stFileUploader"] { position: fixed !important; top: -9999px !important; left: -9999px !important; opacity: 0 !important; }
.matlab-watermark { background: #EDB120; color: #000; font-size: 14px; font-weight: 600; padding: 5px 14px; float: right; margin-top: 22px; border-radius: 2px; }
@media (max-width: 768px) { .empty-box, .custom-temp-loader { height: 180px !important; min-height: 180px !important; } div[data-testid="stImage"] img { max-height: 180px !important; } .matlab-watermark { float: none !important; display: block !important; text-align: center !important; margin: 18px auto 0 !important; width: fit-content !important; } }
header[data-testid="stHeader"] { background: transparent !important; }
</style>
""", unsafe_allow_html=True)

def proses_gambar(f):
    pil_img = Image.open(f).convert("RGB")
    pil_img.thumbnail((650, 650))
    img_rgb = np.array(pil_img)
    gray = cv2.cvtColor(img_rgb, cv2.COLOR_RGB2GRAY)
    _, biner = cv2.threshold(gray, 128, 255, cv2.THRESH_BINARY)
    st.session_state.img_rgb, st.session_state.img_gray, st.session_state.img_biner, st.session_state.zip_bytes = img_rgb, gray, biner, None

def buat_zip(gray, biner):
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as zf:
        zf.writestr("hasil_keabuan.png", cv2.imencode(".png", gray)[1].tobytes())
        zf.writestr("hasil_biner.png", cv2.imencode(".png", biner)[1].tobytes())
    return buf.getvalue()

@st.dialog("Konfirmasi Penyimpanan")
def modal_simpan():
    st.markdown("Apakah Anda yakin ingin menyimpan hasil **Citra Keabuan** dan **Citra Biner**?")
    c1, c2 = st.columns(2)
    if c1.button("Batal", use_container_width=True): st.rerun()
    if c2.button("Ya, Simpan", type="primary", use_container_width=True):
        st.session_state.zip_bytes = buat_zip(st.session_state.img_gray, st.session_state.img_biner)
        st.rerun()

if st.session_state.app_closed:
    st.warning("Aplikasi telah ditutup. Muat ulang (Refresh) halaman untuk membukanya kembali.")
else:
    st.markdown('<div class="matlab-title">Konversi RGB - Keabuan - Biner</div>', unsafe_allow_html=True)
    cols = st.columns(3)
    for col, (judul, img, teks_kosong) in zip(cols, [("File RGB", st.session_state.img_rgb, "Belum ada gambar"), ("Citra Keabuan", st.session_state.img_gray, "Menunggu konversi"), ("Citra Biner", st.session_state.img_biner, "Menunggu konversi")]):
        with col:
            st.markdown(f'<div class="img-label">{judul}</div>', unsafe_allow_html=True)
            if img is not None: st.image(img)
            else: st.markdown(f'<div class="empty-box">{teks_kosong}</div>', unsafe_allow_html=True)

    st.write("")
    b1, b2, b3, b4 = st.columns(4)
    with b1:
        if st.button("open", use_container_width=True):
            components.html(f"""<script>
            const doc = window.parent.document;
            doc.querySelectorAll('.custom-temp-loader').forEach(el => el.remove());
            const fileInput = doc.querySelector('input[type="file"]');
            if (fileInput) {{
                fileInput.addEventListener('change', function() {{
                    if (this.files && this.files.length > 0) {{
                        const nama = this.files[0].name;
                        const kolom = doc.querySelectorAll('div[data-testid="stHorizontalBlock"]')[0].querySelectorAll('div[data-testid="stColumn"]');
                        const pesan = ['Memuat file baru:<br><span style="color:#D97706;">' + nama + '</span>', 'Sedang memproses<br>Citra Keabuan...', 'Sedang memproses<br>Citra Biner...'];
                        kolom.forEach((k, idx) => {{
                            if (idx < 3) {{
                                const blok = k.querySelectorAll('div[data-testid="stElementContainer"]')[1];
                                if (blok) {{
                                    blok.style.position = 'relative'; blok.style.minHeight = '230px';
                                    const d = doc.createElement('div'); d.className = 'custom-temp-loader';
                                    d.innerHTML = '<div class="loader-spin"></div><div style="font-weight:600;color:#111;font-size:14px;">' + pesan[idx] + '</div>';
                                    blok.appendChild(d);
                                }}
                            }}
                        }});
                    }}
                }}, {{ once: true }});
                fileInput.click();
            }}
            </script>""", height=0)
    with b2:
        if st.button("simpan", use_container_width=True):
            if st.session_state.img_gray is None: st.toast("⚠️ Belum ada gambar untuk disimpan!")
            else: modal_simpan()
    with b3:
        if st.button("reset", use_container_width=True):
            for k in ["img_rgb", "img_gray", "img_biner", "zip_bytes"]: st.session_state[k] = None
            st.session_state.uploader_key += 1
            st.rerun()
    with b4:
        if st.button("keluar", use_container_width=True):
            st.session_state.app_closed = True
            st.rerun()

    components.html(
        f"""<script>/* clean-{st.session_state.uploader_key} */
    const d = window.parent.document;
    d.querySelectorAll('.custom-temp-loader').forEach(el => el.remove());
    d.querySelectorAll('div[data-testid="stElementContainer"]').forEach(el => el.style.minHeight = '');
    </script>""",
        height=0,
    )

    up = st.file_uploader(
        "hidden",
        type=[
            "jpg",
            "jpeg",
            "png",
            "bmp",
            "tif",
            "tiff",
            "webp",
            "gif",
            "ico",
            "jfif",
            "ppm",
            "pgm",
            "pbm",
        ],
        label_visibility="collapsed",
        key=f"up_{st.session_state.uploader_key}",
    )
    if up:
      proses_gambar(up)
      st.session_state.uploader_key += 1
      st.toast("✅ Konversi citra selesai!")
      st.rerun()

    if st.session_state.zip_bytes:
      st.success("✅ Citra Keabuan dan Biner siap diunduh:")
      st.download_button(
          "⬇️ Unduh Hasil_Keabuan_dan_Biner.zip",
          st.session_state.zip_bytes,
          "Hasil_Keabuan_dan_Biner.zip",
          "application/zip",
          use_container_width=True,
      )

    st.markdown(
        '<div class="matlab-watermark">Dibuat : Zacky Haekal Fickry</div>',
        unsafe_allow_html=True,
    )
