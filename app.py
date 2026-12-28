import streamlit as st
import easyocr
from PIL import Image
import pandas as pd
import re

st.set_page_config(page_title="發票 OCR 帶入支出憑證", layout="wide")
st.title("發票照片 → 學校支出憑證自動帶入")
st.caption("上傳發票照片，OCR 辨識品項，自動計算總額並帶入憑證金額欄位與合計。參考下坑國小粘貼憑證用紙與請購單格式。")

@st.cache_resource
def load_reader():
    return easyocr.Reader(['ch_tra', 'en'], gpu=False)

reader = load_reader()

uploaded_files = st.file_uploader("上傳發票照片（可多張）", type=["png", "jpg", "jpeg", "bmp"], accept_multiple_files=True)

all_text = ""
if uploaded_files:
    for uploaded_file in uploaded_files:
        image = Image.open(uploaded_file)
        st.image(image, caption=uploaded_file.name, use_container_width=True)
        with st.spinner(f"正在辨識 {uploaded_file.name} ..."):
            results = reader.readtext(image, detail=0)
            text = "\n".join(results)
            all_text += text + "\n"
            st.text_area(f"OCR 辨識結果 - {uploaded_file.name}", text, height=150)

# 簡單自動解析嘗試
def try_parse_items(text):
    lines = [line.strip() for line in text.split('\n') if line.strip()]
    items = []
    for line in lines:
        nums = re.findall(r'\d+', line)
        if len(nums) >= 2:
            try:
                qty = int(nums[-2]) if len(nums) >= 2 else 1
                price = int(nums[-1])
                name = re.sub(r'\d+', '', line).strip() or "品項"
                if 0 < price < 100000 and 0 < qty < 1000:
                    unit_price = price // qty if qty > 1 and price % qty == 0 else price
                    items.append({
                        '品名': name[:80],
                        '規格': '',
                        '單位': '組',
                        '數量': qty,
                        '單價': unit_price,
                        '用途說明': '生理用品定點發放'
                    })
            except:
                continue
    return items if len(items) > 0 else None

if all_text and st.button("嘗試自動從 OCR 文字解析品項"):
    parsed = try_parse_items(all_text)
    if parsed:
        st.session_state.items = pd.DataFrame(parsed)
        st.success(f"已嘗試解析出 {len(parsed)} 項，請核對修正。")
    else:
        st.warning("未能自動解析出明確品項，請手動填寫或根據 OCR 文字調整。")

st.subheader("品項明細（可手動修正或新增）")
st.info("總價自動計算 = 數量 × 單價。上方金額與下方合計自動加總。")

if 'items' not in st.session_state:
    # 使用附件中的示例數據
    st.session_state.items = pd.DataFrame({
        '品名': ['衛生棉日用23cm*2/夜用28cm*1/護墊*1', '衛生棉23cm*1/夜用35cm*1/免洗褲*1', '衛生棉23cm*1/夜用28cm*1/免洗褲*1'],
        '規格': ['', '', ''],
        '單位': ['組', '組', '組'],
        '數量': [18, 3, 3],
        '單價': [200, 200, 200],
        '用途說明': ['生理用品定點發放', '生理用品定點發放', '生理用品定點發放']
    })

edited_df = st.data_editor(
    st.session_state.items,
    num_rows="dynamic",
    column_config={
        "數量": st.column_config.NumberColumn(min_value=0, step=1, format="%d"),
        "單價": st.column_config.NumberColumn(min_value=0, step=1, format="%d"),
    },
    use_container_width=True,
    key="editor"
)

edited_df['總價'] = edited_df['數量'] * edited_df['單價']
total = int(edited_df['總價'].sum())

st.session_state.items = edited_df.drop(columns=['總價'], errors='ignore')

st.subheader(f"合計金額：{total} 元")

col1, col2 = st.columns(2)
with col1:
    st.markdown("### 粘貼憑證用紙 - 金額欄位（自動帶入）")
    st.write(f"**金額：${total}**")
    digits = f"{total:09d}"
    units = ['億', '千萬', '百萬', '十萬', '萬', '千', '百', '十', '元']
    display = " | ".join([f"{units[i]}:{digits[i]}" for i in range(9)])
    st.code(display)
    st.caption("實際使用時可依模板調整欄位對齊方式。示例總額 4800 元。")

with col2:
    st.markdown("### 請購單 - 品項與合計（自動帶入）")
    display_df = edited_df.copy()
    display_df['總價'] = display_df['數量'] * display_df['單價']
    st.dataframe(display_df, use_container_width=True)
    st.write(f"**合計：{total} 元**")

st.download_button(
    "下載品項 CSV",
    edited_df.to_csv(index=False).encode('utf-8-sig'),
    "品項明細.csv",
    "text/csv"
)

st.markdown("---")
st.caption("此工具協助學校行政人員填寫零用金支出憑證。OCR 結果請務必核對。格式參考高雄市路竹區下坑國民小學。")
