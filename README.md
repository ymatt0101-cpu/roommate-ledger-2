# 室友帳本

分租電費與公共事務管理（Streamlit + SQLite）。

## 執行
```bash
pip install -r requirements.txt
streamlit run app.py        # 資料存在 ledger.db，可用環境變數 ROOMMATE_DB 改路徑
pytest -v                   # 執行測試
```

## 結構
| 檔案 | 層 | 內容 |
|---|---|---|
| app.py | 介面 | 五個頁面：成員設定、電費計算、歷史帳單、輪值表、採買清單 |
| calc.py | 計算 | `calc_split`（均分／按天數／按度數，Decimal＋最大餘數法）、`days_in_period`、`purchase_adjustment`、`chore_assignee` |
| db.py | 資料 | SQLite 建表與增查改 |
| export.py | 輸出 | `make_statement`（對帳明細 DataFrame）、`to_csv` |
| tests/ | 測試 | T1~T8 對應報告的測試案例 |
