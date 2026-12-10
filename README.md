# 訂單 CSV 匯入練習

本儲存庫供《小團隊如何驗收 AI 寫的程式》使用。CSV 資料是合成範例。需要 Bash 和 Python 3.12，測試使用標準函式庫。

- `main` 是可用基準，包含自動測試與證據腳本。
- `ai-delivery` 是待驗收的模擬交付。

```bash
python3 -m unittest -v
bash run-acceptance.sh
git branch -a
```

練習用的 CLI 接收來源 CSV、尚未存在的目的 JSON。請從儲存庫根目錄執行以下命令：

```bash
python3 import_orders.py fixtures/valid.csv orders.json
cat orders.json
```

成功時印出匯入筆數。用另一個未使用的檔名可再做一次成功匯入。
