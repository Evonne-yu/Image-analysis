# 監理檢驗動態影像 AI 辨識與稽核自動化輔助系統

這是一個依據「政府出題・新創解題」挑戰需求建立的可執行雛形系統，目標是協助監理稽核人員匯入代檢廠驗車資料與 AI 影像觀測結果，快速找出車牌、廠牌、車體樣式、顏色與燈號狀態不一致的案件。

> 目前版本採用標準函式庫與可替換式分析介面，讓系統能在沒有外部模型與資料集的環境下直接執行。未來導入真實 AI 模型時，可替換 `VehicleAuditAnalyzer` 內部觀測來源或新增模型推論服務。

## 功能總覽

- **需求資訊 API**：回傳挑戰題目的功能性與非功能性需求摘要。
- **單筆稽核**：輸入監理資料與 AI 觀測欄位後，自動產生分數、狀態與異常原因。
- **CSV 批次匯入**：支援一次匯入多筆驗車資料，適合代檢廠大量影像初步稽核。
- **異常警示**：針對車牌格式、車輛廠牌、車體樣式、顏色、燈號狀態與攝影機數量產生 findings。
- **歷史報表**：SQLite 保存每次稽核結果，Web UI 可查詢最近報表。
- **測試 Agent**：`scripts/test_agent.py` 專門執行測試任務，並已接入 GitHub Actions。
- **容器部署**：提供 `Dockerfile`，可部署到任何支援 Python container 的平台。

## 專案架構

```text
.
├── app.py                         # HTTP server、API 路由與靜態檔案服務
├── analyzer.py                    # 車輛稽核核心邏輯與資料結構
├── database.py                    # SQLite 報表儲存與查詢
├── static/
│   ├── index.html                 # Web UI
│   ├── styles.css                 # UI 樣式
│   └── app.js                     # 前端 API 呼叫與報表渲染
├── tests/test_analyzer.py         # 核心稽核邏輯單元測試
├── scripts/test_agent.py          # 專門測試 Agent 執行入口
├── agents/testing_agent.md        # 測試 Agent 任務說明
├── REQUIREMENTS_ANALYSIS.md       # 挑戰需求完整閱讀與分析
├── Dockerfile                     # 容器部署設定
├── .github/workflows/ci.yml       # GitHub Actions CI
└── requirements.txt               # 目前無第三方依賴
```

## 系統架構

```text
Browser Web UI
     │
     ▼
Python ThreadingHTTPServer (app.py)
     ├── /api/requirements 需求摘要
     ├── /api/audit 單筆稽核
     ├── /api/audit/csv 批次稽核
     ├── /api/reports 歷史報表
     └── /api/health 健康檢查
     │
     ▼
VehicleAuditAnalyzer (analyzer.py)
     │
     ▼
SQLite audit_reports (database.py)
```

## 快速開始

### 1. 本機執行

```bash
python app.py --host 127.0.0.1 --port 8000
```

開啟瀏覽器：

```text
http://127.0.0.1:8000
```

### 2. API 健康檢查

```bash
curl http://127.0.0.1:8000/api/health
```

### 3. 單筆稽核 API

```bash
curl -X POST http://127.0.0.1:8000/api/audit \
  -H 'Content-Type: application/json' \
  -d '{
    "plate":"ABC-1234",
    "brand":"Toyota",
    "body_type":"轎式",
    "color":"白",
    "headlight":"on",
    "brake_light":"on",
    "turn_signal":"off",
    "camera_count":4,
    "ai_plate":"ABC-1234",
    "ai_brand":"Toyota",
    "ai_body_type":"轎式",
    "ai_color":"白",
    "ai_headlight":"on",
    "ai_brake_light":"on",
    "ai_turn_signal":"off"
  }'
```

### 4. 執行測試 Agent

```bash
python scripts/test_agent.py
```

## Docker 部署

```bash
docker build -t vehicle-inspection-ai-audit .
docker run --rm -p 8000:8000 vehicle-inspection-ai-audit
```

## GitHub 部署建議

本 repo 已提供 GitHub Actions CI。推送至 GitHub 後，每次 push 或 PR 都會執行測試 Agent。

若要部署 Web App，建議採用容器平台：

1. 將 repository 推送到 GitHub。
2. 在 Render / Fly.io / Google Cloud Run / Azure App Service / Railway 等平台連接 GitHub repository。
3. 選擇 Dockerfile 部署。
4. 設定環境變數：
   - `HOST=0.0.0.0`
   - `PORT=8000`（或依平台要求）
   - `AUDIT_DB=/app/data/audit.sqlite3`
5. 部署完成後開啟平台提供的 HTTPS URL。

## CSV 欄位格式

必要欄位：

```csv
plate,brand,body_type,color,headlight,brake_light,turn_signal,camera_count
```

可選 AI 觀測欄位：

```csv
ai_plate,ai_brand,ai_body_type,ai_color,ai_headlight,ai_brake_light,ai_turn_signal
```

## 後續擴充方向

- 車牌 OCR 模型與車牌偽造/遮蔽偵測。
- 車輛廠牌、車體樣式與顏色分類模型。
- 大燈、煞車燈、方向燈開啟狀態偵測模型。
- 多鏡頭影片片段擷取、截圖留存與時間軸定位。
- 監理資料庫串接、角色權限、稽核軌跡與資料銷毀流程。
- 模型準確率儀表板，追蹤 90% 車牌辨識與 70% 車輛特徵查核目標。
