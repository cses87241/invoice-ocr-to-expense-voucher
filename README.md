# 發票照片 OCR 自動帶入學校支出憑證表單

上傳發票照片，使用 OCR 自動辨識品名、數量、單價、總價，並自動帶入上方金額欄位與下方合計。

## 功能

- 上傳發票圖片（支援多張）
- 使用 EasyOCR 辨識中文與數字
- 顯示辨識文字，供使用者確認與修正品項
- 動態新增品項列（品名、規格、單位、數量、單價、總價）
- 自動計算每列總價 = 數量 × 單價
- 自動加總所有總價，帶入憑證上方金額與下方合計
- 預覽類似下坑國小粘貼憑證用紙與請購單的填寫結果
- 可導出 CSV 或複製文字

## 安裝與執行

```bash
git clone https://github.com/cses87241/invoice-ocr-to-expense-voucher.git
cd invoice-ocr-to-expense-voucher
pip install -r requirements.txt
streamlit run app.py
```

首次執行時 EasyOCR 會下載中文模型（約 100MB），請耐心等待。

## 注意事項

- OCR 準確度依發票照片品質而定，建議使用者檢查辨識結果後再確認。
- 適用於台灣學校零用金/支出憑證填寫（參考高雄市路竹區下坑國小格式）。
- 如需更高準確度，可改接 Google Cloud Vision 或其他云端 OCR API。

## 依賴

- Streamlit
- EasyOCR
- Pillow
- Pandas
