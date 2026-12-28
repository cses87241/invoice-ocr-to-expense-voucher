import streamlit as st
import easyocr
from PIL import Image
import pandas as pd
import io
import re

st.set_page_config(page_title="發票 OCR 帶入支出憑證", layout="wide")
st.title("發票照片 → 學校支出憑證自動帶入")
st.caption("上傳發票照片，OCR 辨識品項，自動計算總額並帶入憑證金額欄位與合計。參考下坑國小粘貼憑證用紙與請購單格式。")

# 初始化 OCR reader（緩存）
@st.cache_resource
def load_reader():
    return easyocr.Reader(['ch_tra', 'en'], gpu=False)  # 繁體中文 + 英文

reader = load_reader()

# 上傳
uploaded_files = st.file_uploader("上傳發票照片（可多張）", type=["png", "jpg", "jpeg", "bmp"], accept_multiple_files=True)

extracted_texts = []
if uploaded_files:
    for uploaded_file in uploaded_files:
        image = Image.open(uploaded_file)
        st.image(image, caption=uploaded_file.name, use_container_width=True)
        
        # OCR
        with st.spinner(f"正在辨識 {uploaded_file.name} ..."):
            results = reader.readtext(image, detail=0)  # 只取文字
            text = "\n".join(results)
            extracted_texts.append(text)
            st.text_area(f"OCR 辨識結果 - {uploaded_file.name}", text, height=200)

# 品項表格（可編輯）
st.subheader("品項明細（請根據 OCR 結果填寫或修正）")
st.info("總價會自動計算 = 數量 × 單價。上方金額與下方合計會自動加總。")

if 'items' not in st.session_state:
    st.session_state.items = pd.DataFrame({
        '品名': ['', '', ''],
        '規格': ['', '', ''],
        '單位': ['組', '組', '組'],
        '數量': [0, 0, 0],
        '單價': [0, 0, 0],
        '用途說明': ['生理用品定點發放', '生理用品定點發放', '生理用品定點發放']
    })

edited_df = st.data_editor(
    st.session_state.items,
    num_rows="dynamic",
    column_config={
        "數量": st.column_config.NumberColumn(min_value=0, step=1),
        "單價": st.column_config.NumberColumn(min_value=0, step=1),
    },
    use_container_width=True
)

# 計算總價
edited_df['總價'] = edited_df['數量'] * edited_df['單價']
total = edited_df['總價'].sum()

st.session_state.items = edited_df.drop(columns=['總價'], errors='ignore')

st.subheader(f"合計金額：{int(total)} 元")

# 顯示帶入結果
col1, col2 = st.columns(2)

with col1:
    st.markdown("### 粘貼憑證用紙 - 金額欄位")
    # 簡單顯示中文數字欄位（可拓展）
    amount_str = f"{int(total):010d}"  # 補到 10 位以便顯示
    units = ['億', '千萬', '百萬', '十萬', '萬', '千', '百', '十', '元']
    # 簡化顯示
    st.write(f"金額：**${int(total)}**")
    st.write("欄位示意（可依模板調整）：")
    st.code(" | ".join([f"{u}: {d}" for u, d in zip(units, amount_str[-9:])]) if total else "0")

with col2:
    st.markdown("### 請購單合計")
    st.dataframe(edited_df.assign(總價=edited_df['數量']*edited_df['單價']), use_container_width=True)
    st.write(f"**合計：{int(total)} 元**")

# 導出
st.download_button(
    "下載品項 CSV",
    edited_df.to_csv(index=False).encode('utf-8-sig'),
    "品項明細.csv",
    "text/csv"
)

st.markdown("---")
st.caption("此工具為協助學校行政人員填寫零用金支出憑證之用。請務必核對辨識結果。格式參考高雄市路竹區下坑國民小學粘貼憑證用紙與請購單。")
