
import streamlit as st
from PIL import Image, ImageOps
from io import BytesIO
import zipfile
import os

st.set_page_config(page_title="Etsy Poster Resizer", page_icon="🖼️")

RATIOS = {
    "2x3 Ratio": (2, 3),
    "3x4 Ratio": (3, 4),
    "4x5 Ratio": (4, 5),
    "11x14 Ratio": (11, 14),
    "ISO Standards Size": (1, 1.41421356237),
}

MAX_MB = 19
DPI = (300, 300)

def fit_size(ratio, landscape, long_edge):
    a, b = ratio
    if landscape:
        return long_edge, round(long_edge * a / b)
    return round(long_edge * a / b), long_edge

def process_image(uploaded_file, ratio_name, fmt):
    img = Image.open(uploaded_file)
    img = ImageOps.exif_transpose(img).convert("RGB")

    landscape = img.width >= img.height
    long_edge = 6000

    while long_edge >= 1200:
        w, h = fit_size(RATIOS[ratio_name], landscape, long_edge)
        output = img.resize((w, h), Image.Resampling.LANCZOS)

        buffer = BytesIO()

        if fmt == "JPEG":
            output.save(buffer, format="JPEG", quality=98,
                        dpi=DPI, optimize=True)
            extension = "jpg"
        else:
            output.save(buffer, format="PNG", dpi=DPI, optimize=True)
            extension = "png"

        if buffer.tell() <= MAX_MB * 1024 * 1024:
            return buffer.getvalue(), w, h, extension

        long_edge -= 200

    raise ValueError("Görsel 19 MB sınırına indirilemedi.")

st.title("🖼️ Etsy Poster Resizer")
st.write("Etsy posterlerin için 300 DPI baskıya hazır görseller oluştur.")

uploaded_files = st.file_uploader(
    "Görsellerini yükle",
    type=["jpg", "jpeg", "png"],
    accept_multiple_files=True
)

selected_ratios = st.multiselect(
    "Poster oranlarını seç",
    options=list(RATIOS.keys()),
    default=list(RATIOS.keys())
)

fmt = st.selectbox("Kayıt formatı", ["JPEG", "PNG"])

if st.button("Görselleri hazırla", type="primary"):
    if not uploaded_files:
        st.warning("Lütfen önce görsel yükle.")
    elif not selected_ratios:
        st.warning("En az bir oran seçmelisin.")
    else:
        zip_buffer = BytesIO()
        success = 0

        with zipfile.ZipFile(zip_buffer, "w",
                             zipfile.ZIP_DEFLATED) as archive:
            for file in uploaded_files:
                for ratio in selected_ratios:
                    try:
                        data, w, h, ext = process_image(
                            file, ratio, fmt
                        )
                        name = os.path.splitext(file.name)[0]
                        filename = f"{name} - {ratio}.{ext}"
                        archive.writestr(filename, data)
                        success += 1

                    except Exception as error:
                        st.error(f"{file.name}: {error}")

        if success:
            st.success(f"{success} görsel başarıyla hazırlandı!")
            st.download_button(
                "📥 Tüm görselleri ZIP olarak indir",
                data=zip_buffer.getvalue(),
                file_name="Etsy_Poster_Resimleri.zip",
                mime="application/zip"
            )
