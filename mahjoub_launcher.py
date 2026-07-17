import streamlit as st
import io
import zipfile
from engine.sanitizer import PDFSanitizer
from interface.sidebar import render_sidebar
from interface.uploader import render_uploader

st.set_page_config(page_title="Mahjoub", layout="centered")
st.markdown("""
<style>
    .main .block-container { padding-top: 1rem; max-width: 90%; }
    .stApp { background: #0e1117; color: #e0e0e0; }
    .stSidebar { background: #161b22; }
    h1, h2, h3 { font-family: monospace; color: #58a6ff; }
    .stButton button { background: #21262d; color: #c9d1d9; border: 1px solid #30363d; border-radius: 6px; }
    .stButton button:hover { background: #30363d; border-color: #58a6ff; }
</style>
""", unsafe_allow_html=True)

st.title("🛡️ Mahjoub V4.0")
st.caption("النسخة النهائية - صاروخ التطهير الاستخباراتي")

config = render_sidebar()
uploaded = render_uploader()

if uploaded:
    if st.button("🚀 تنفيذ", type="primary"):
        results = {}
        bar = st.progress(0, "جاري التجهيز...")
        total = len(uploaded)
        max_size = config.get("max_size_mb", 50) * 1024 * 1024

        for i, file in enumerate(uploaded):
            try:
                if file.size > max_size:
                    st.warning(f"{file.name} كبير جداً (>{config['max_size_mb']} ميجا) - تم تخطيه")
                    continue

                data = file.read()
                s = PDFSanitizer(data, config["password"])

                if not s.has_text:
                    st.info(f"⚠️ {file.name} ممسوح ضوئياً - قد لا تعمل بعض الميزات")

                if config["auto"]["email"]:
                    s.redact_regex(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}", config["color"])
                if config["auto"]["phone"]:
                    s.redact_regex(r"[\+]?[0-9]{9,16}", config["color"])
                if config["auto"]["numbers"]:
                    s.redact_numbers(config["color"])
                if config["auto"]["smart"]:
                    s.smart_redact(config["color"], 200, config["auto"]["smart_wipe"])
                if config["fields"]:
                    s.custom_redact(config["fields"], config["color"])
                if config["exact"]:
                    s.redact_exact_phrase(config["exact"], config["color"])

                results[file.name] = s.commit()
                bar.progress((i+1)/total, f"تم: {file.name}")

            except Exception as e:
                st.error(f"{file.name}: {e}")
                bar.progress((i+1)/total, f"خطأ في {file.name}")

        bar.empty()

        if results:
            st.success("✅ تم التطهير بنجاح")
            if len(results) == 1:
                name = list(results.keys())[0]
                st.download_button("📥 تحميل", data=results[name], file_name=f"safe_{name}", use_container_width=True)
            else:
                buf = io.BytesIO()
                with zipfile.ZipFile(buf, "w") as z:
                    for n, d in results.items():
                        z.writestr(f"safe_{n}", d)
                st.download_button("📦 تحميل الكل (ZIP)", data=buf.getvalue(), file_name="safe_files.zip", use_container_width=True)
