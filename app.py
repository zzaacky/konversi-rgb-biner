import os
import tempfile
import zipfile
import cv2
import gradio as gr
import numpy as np


# 1. LOGIKA PEMROSESAN CITRA
def konversi_citra(gambar_rgb):
  if gambar_rgb is None:
    return (
        None,
        None,
        None,
        gr.update(visible=False),
        gr.update(visible=False),
    )
  gray = (
      cv2.cvtColor(gambar_rgb, cv2.COLOR_RGB2GRAY)
      if len(gambar_rgb.shape) == 3
      else gambar_rgb
  )
  _, biner = cv2.threshold(gray, 128, 255, cv2.THRESH_BINARY)
  # Kembalikan hasil konversi baru + sembunyikan file download lama & modal
  return (
      gambar_rgb,
      gray,
      biner,
      gr.update(visible=False),
      gr.update(visible=False),
  )


def proses_dari_tombol_open(file_obj):
  if file_obj is None:
    return (
        None,
        None,
        None,
        gr.update(visible=False),
        gr.update(visible=False),
    )
  img_bgr = cv2.imread(file_obj.name)
  if img_bgr is None:
    gr.Warning("Format file tidak didukung.")
    return (
        None,
        None,
        None,
        gr.update(visible=False),
        gr.update(visible=False),
    )
  return konversi_citra(cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB))


def buka_modal_simpan(gray, biner):
  if gray is None or biner is None:
    gr.Warning("Belum ada gambar untuk disimpan! Silakan pilih gambar dulu.")
    return gr.update(visible=False), gr.update(visible=False)
  return gr.update(visible=True), gr.update(visible=False)


def eksekusi_simpan(gray, biner):
  temp_dir = tempfile.mkdtemp()
  path_gray = os.path.join(temp_dir, "hasil_keabuan.png")
  path_biner = os.path.join(temp_dir, "hasil_biner.png")
  zip_path = os.path.join(temp_dir, "Hasil_Keabuan_dan_Biner.zip")
  cv2.imwrite(path_gray, gray)
  cv2.imwrite(path_biner, biner)
  with zipfile.ZipFile(zip_path, "w") as zf:
    zf.write(path_gray, arcname="hasil_keabuan.png")
    zf.write(path_biner, arcname="hasil_biner.png")
  gr.Info(
      "Citra Keabuan dan Biner berhasil disimpan! Silakan unduh file di bawah."
  )
  return gr.update(visible=False), gr.update(value=zip_path, visible=True)


def tutup_modal_simpan():
  gr.Info("Penyimpanan dibatalkan.")
  return gr.update(visible=False)


def reset_tampilan():
  return (
      None,
      None,
      None,
      None,
      gr.update(visible=False),
      gr.update(visible=False),
  )


def keluar_aplikasi():
  return gr.update(visible=False), gr.update(visible=True)


# 2. DESAIN TAMPILAN & MODAL ELEGAN
custom_css = """
.matlab-container { background-color: #00FFFF !important; padding: 25px !important; border-radius: 8px !important; border: 2px solid #008B8B !important; }
.matlab-title { background-color: #EDB120 !important; color: #000000 !important; font-weight: bold !important; font-size: 20px !important; text-align: center !important; padding: 8px 24px !important; margin: 0 auto 20px auto !important; width: fit-content !important; border-radius: 2px !important; }
.matlab-watermark { background-color: #EDB120 !important; color: #000000 !important; font-size: 13px !important; padding: 4px 12px !important; float: right !important; margin-top: 15px !important; border-radius: 2px !important; }
.matlab-btn { background-color: #E6E6E6 !important; color: #000000 !important; border: 1px solid #888888 !important; border-radius: 4px !important; }
.matlab-btn:hover { background-color: #D4D4D4 !important; }

.modal-overlay { position: fixed !important; inset: 0 !important; width: 100vw !important; height: 100vh !important; background-color: rgba(15, 23, 42, 0.72) !important; backdrop-filter: blur(4px) !important; z-index: 9999 !important; display: flex !important; justify-content: center !important; align-items: center !important; padding: 16px !important; }
.modal-box { background: #FFFFFF !important; border: none !important; border-top: 6px solid #EDB120 !important; border-radius: 14px !important; padding: 28px 24px 24px 24px !important; max-width: 440px !important; width: 100% !important; height: auto !important; min-height: unset !important; flex-grow: 0 !important; box-shadow: 0 20px 45px rgba(0, 0, 0, 0.45) !important; animation: modalPop 0.25s ease-out !important; }
@keyframes modalPop { from { opacity: 0; transform: scale(0.92); } to { opacity: 1; transform: scale(1); } }
.modal-content-html { text-align: center !important; font-family: system-ui, sans-serif !important; }
.modal-icon { width: 52px; height: 52px; background-color: #FEF3C7; color: #D97706; border-radius: 50%; display: flex; align-items: center; justify-content: center; margin: 0 auto 14px auto; font-size: 26px; }
.modal-heading { color: #111827 !important; font-size: 20px !important; font-weight: 700 !important; margin: 0 0 8px 0 !important; }
.modal-desc { color: #374151 !important; font-size: 15px !important; line-height: 1.55 !important; margin: 0 0 20px 0 !important; }
.modal-highlight { color: #B45309 !important; font-weight: 700 !important; background-color: #FEF3C7 !important; padding: 1px 6px !important; border-radius: 4px !important; }
.btn-modal-confirm { background: linear-gradient(135deg, #F59E0B, #D97706) !important; color: #FFFFFF !important; border: none !important; border-radius: 8px !important; font-weight: 600 !important; }
.btn-modal-cancel { background-color: #F3F4F6 !important; color: #374151 !important; border: 1px solid #D1D5DB !important; border-radius: 8px !important; font-weight: 600 !important; }
@media (max-width: 480px) { .modal-box { padding: 20px 16px !important; } .modal-heading { font-size: 18px !important; } .modal-desc { font-size: 14px !important; } }
"""

# 3. STRUKTUR ANTARMUKA & EVENT
with gr.Blocks(title="Konversi RGB - Keabuan - Biner") as demo:
  with gr.Column(elem_classes="matlab-container") as main_panel:
    gr.HTML(
        '<div class="matlab-title">Konversi RGB - Keabuan - Biner</div>'
    )
    with gr.Row():
      img_rgb = gr.Image(
          label="File RGB", type="numpy", interactive=True, height=250
      )
      img_gray = gr.Image(
          label="Citra Keabuan", type="numpy", interactive=False, height=250
      )
      img_biner = gr.Image(
          label="Citra Biner", type="numpy", interactive=False, height=250
      )
    with gr.Row():
      btn_open = gr.UploadButton(
          "open", file_types=["image"], elem_classes="matlab-btn"
      )
      btn_simpan = gr.Button("simpan", elem_classes="matlab-btn")
      btn_reset = gr.Button("reset", elem_classes="matlab-btn")
      btn_keluar = gr.Button("keluar", elem_classes="matlab-btn")
    file_download = gr.File(
        label="Unduh Hasil (Keabuan & Biner)", visible=False
    )
    gr.HTML(
        '<div class="matlab-watermark">Dibuat : Zacky Haekal Fickry</div>'
    )

  with gr.Column(visible=False, elem_classes="modal-overlay") as modal_simpan:
    with gr.Column(elem_classes="modal-box"):
      gr.HTML("""
                <div class="modal-content-html">
                    <div class="modal-icon">💾</div>
                    <h3 class="modal-heading">Konfirmasi Penyimpanan</h3>
                    <p class="modal-desc">Apakah Anda yakin ingin menyimpan hasil <span class="modal-highlight">Citra Keabuan</span> dan <span class="modal-highlight">Citra Biner</span>?</p>
                </div>
            """)
      with gr.Row():
        btn_batal_simpan = gr.Button("Batal", elem_classes="btn-modal-cancel")
        btn_ya_simpan = gr.Button(
            "Ya, Simpan", elem_classes="btn-modal-confirm"
        )

  with gr.Column(visible=False) as closed_panel:
    gr.Markdown(
        "### Aplikasi telah ditutup. Jalankan ulang sel untuk membukanya"
        " kembali."
    )

  # Saat pilih gambar baru lewat tombol 'open' maupun kotak 'File RGB',
  # ketiga gambar langsung diperbarui & file unduhan lama otomatis disembunyikan
  btn_open.upload(
      proses_dari_tombol_open,
      btn_open,
      [img_rgb, img_gray, img_biner, file_download, modal_simpan],
  )
  img_rgb.upload(
      konversi_citra,
      img_rgb,
      [img_rgb, img_gray, img_biner, file_download, modal_simpan],
  )
  # Jika pengguna menekan ikon 'X' (hapus gambar) pada kotak File RGB, kosongkan semua
  img_rgb.clear(
      reset_tampilan,
      None,
      [img_rgb, img_gray, img_biner, btn_open, file_download, modal_simpan],
  )

  btn_simpan.click(
      buka_modal_simpan, [img_gray, img_biner], [modal_simpan, file_download]
  )
  btn_ya_simpan.click(
      eksekusi_simpan, [img_gray, img_biner], [modal_simpan, file_download]
  )
  btn_batal_simpan.click(tutup_modal_simpan, None, [modal_simpan])
  btn_reset.click(
      reset_tampilan,
      None,
      [img_rgb, img_gray, img_biner, btn_open, file_download, modal_simpan],
  )
  btn_keluar.click(keluar_aplikasi, None, [main_panel, closed_panel])

if __name__ == "__main__":
  demo.launch(share=True, css=custom_css)
