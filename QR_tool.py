import av
import cv2
import numpy as np
from zxingcpp import read_barcode
import streamlit as st
from streamlit_webrtc import webrtc_streamer, VideoProcessorBase


# =============================
#   VIDEO PROCESSOR
# =============================
class QRProcessor(VideoProcessorBase):

    def __init__(self):
        self.scan_y = None
        self.detected = False
        self.color = (0, 0, 255)  # RED default

    def recv(self, frame):
        img = frame.to_ndarray(format="bgr24")
        h, w = img.shape[:2]

        # ----- Detect QR -----
        result = read_barcode(img)

        if result:
            self.detected = True
            self.color = (0, 255, 0)  # Green when detected

            pts = [(int(p.x), int(p.y)) for p in result.position]
            for i in range(len(pts)):
                cv2.line(img, pts[i], pts[(i + 1) % len(pts)], self.color, 3)

            st.session_state["qr_text"] = result.text
        else:
            self.detected = False
            self.color = (0, 0, 255)  # Red when detecting

        # ----- Guideline box -----
        box_w, box_h = int(w * 0.6), int(h * 0.6)
        x1, y1 = (w - box_w) // 2, (h - box_h) // 2
        x2, y2 = x1 + box_w, y1 + box_h

        cv2.rectangle(img, (x1, y1), (x2, y2), self.color, 3)

        # ----- Scan-line effect -----
        if self.scan_y is None:
            self.scan_y = y1

        self.scan_y += 5
        if self.scan_y > y2:
            self.scan_y = y1

        cv2.line(img, (x1, self.scan_y), (x2, self.scan_y), self.color, 2)

        return av.VideoFrame.from_ndarray(img, format="bgr24")


# =============================
#   STREAMLIT UI
# =============================
st.set_page_config(page_title="QR Scanner Web", layout="wide")

# ---------- CSS MATERIAL + NEUMORPHISM ----------
st.markdown("""
<style>
body {
    background: linear-gradient(145deg, #e6e9f0, #eef1f5);
}

div.stMarkdown, .stTextInput, .stCode, .stButton>button {
    border-radius: 12px !important;
}

.neu-card {
    padding: 20px;
    border-radius: 20px;
    background: #e8ebf2;
    box-shadow: 8px 8px 15px #c2c5cc,
                -8px -8px 15px #ffffff;
}

.stButton>button {
    background: #4CAF50;
    color: white;
    border: none;
    padding: 10px 20px;
    font-size: 18px;
    border-radius: 10px;
}
.stButton>button:hover {
    background: #43A047;
}
</style>
""", unsafe_allow_html=True)


# ---------- TITLE ----------
st.markdown("<h1 style='text-align:center; color:#333;'>📸 QR Scanner Web — ZXing-C++</h1>", unsafe_allow_html=True)
st.markdown("<h4 style='text-align:center; color:#555;'>Hiệu ứng Scan-line • Viền đổi màu thông minh • Giao diện Material</h4>", unsafe_allow_html=True)


# ---------- VIDEO ----------
col1, col2 = st.columns([2, 1])

with col1:
    st.markdown("### 🎥 Camera quét QR")
    webrtc_streamer(
        key="qr",
        video_processor_factory=QRProcessor,
        media_stream_constraints={"video": True, "audio": False},
    )


# ---------- RESULT CARD ----------
with col2:
    st.markdown("### 📄 Kết quả quét QR")

    if "qr_text" not in st.session_state:
        st.session_state["qr_text"] = ""

    st.markdown(f"""
    <div class="neu-card">
        <h3>📌 Nội dung:</h3>
        <pre style="white-space: pre-wrap; font-size: 16px; color:#222;">{st.session_state["qr_text"]}</pre>
    </div>
    """, unsafe_allow_html=True)
