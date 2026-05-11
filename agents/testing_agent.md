# Testing Agent：監理檢驗 AI 稽核測試專員

## 任務定位
此 Agent 專門負責在每次提交前驗證系統是否可執行、核心稽核邏輯是否正確，以及基本 API/程式碼是否維持可部署狀態。

## 執行方式
```bash
python scripts/test_agent.py
```

## 測試範圍
1. 執行 `unittest discover`，驗證車牌、車輛屬性、燈號、攝影機數量與異常判斷邏輯。
2. 執行 `py_compile`，確認主要 Python 模組語法正確。
3. CI 會在 GitHub Actions 中執行相同指令，確保 Pull Request 與 main 分支品質一致。

## 擴充建議
- 增加 API 整合測試，覆蓋 `/api/audit`、`/api/audit/csv`、`/api/reports`。
- 導入真實模型後新增模型版本、推論延遲與準確率回歸測試。
- 匯入匿名化代檢廠樣本後建立黃金資料集，追蹤 90% 車牌辨識與 70% 車輛特徵查核目標。
