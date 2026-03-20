# Compliance Silence Detector（合規沉默檢測器）

## 項目描述

識別醫院向監管系統提交數據後長期無反饋的「沉默」狀態，檢測被動合規失效（Passive Compliance Failure）。

## 功能說明

- **沉默檢測**：自動識別上報後長期無反饋的記錄
- **嚴重程度分級**：根據沉默天數分為 低/中/高/嚴重 四級
- **多格式支持**：支持 CSV 和 JSON 格式的日誌輸入
- **靈活閾值**：可自定義沉默閾值（預設 30 天）
- **報告生成**：輸出 HTML 和 JSON 格式的分析報告

## 核心概念

結合心理學的「習得性無助」（Learned Helplessness）概念，幫助醫院發現監管反饋閉環中的「沉默殺手」——那些長期無聲無息的上報記錄，可能預示著系統性問題。

## 安裝

```bash
pip install -r requirements.txt
```

## 使用範例

```bash
# 基本用法
python main.py --input data/sample_logs.csv --output output/

# 自定義閾值（14天）
python main.py --input data/sample_logs.csv --threshold 14 --output output/

# 指定輸出格式
python main.py --input data/sample_logs.csv --format html --output output/

# 查看幫助
python main.py --help
```

## 輸入數據格式

### CSV 格式
```csv
id,timestamp,content,category,feedback_timestamp,feedback_content
1,2024-01-15 10:30:00,質量上報案例A,質量上報,2024-01-20 14:00:00,已接收
2,2024-02-01 09:00:00,不良事件報告B,不良事件,,
```

### JSON 格式
```json
[
  {
    "id": "1",
    "timestamp": "2024-01-15 10:30:00",
    "content": "質量上報案例A",
    "category": "質量上報",
    "feedback_timestamp": "2024-01-20 14:00:00",
    "feedback_content": "已接收"
  }
]
```

## 輸出報告

- **HTML 報告**：包含摘要統計、沉默記錄列表、類別分布圖（純內聯 CSS，無外部依賴）
- **JSON 報告**：結構化數據，方便程序進一步處理

## 沉默閾值說明

| 沉默天數 | 嚴重程度 |
|----------|----------|
| < 7 天   | 低       |
| 7-14 天  | 中       |
| 14-30 天 | 高       |
| > 30 天  | 嚴重     |

## 示例數據

`data/sample_logs.csv` 和 `data/sample_logs.json` 包含 30 條示例記錄，時間範圍覆蓋約 1 年（2025年12月至2026年3月），包含以下類別：

- **質量上報**：醫療質量指標、病案質量、臨床路徑等
- **不良事件**：患者跌倒、藥物不良反應、輸血反應、醫療器械等
- **醫保對賬**：門診/住院醫保結算、DRG/DIP付費對賬等
- **數據上報**：診療數據、檢驗結果、影像數據、處方數據等

示例數據包含多種沉默場景：
- **嚴重沉默**（>30天）：LOG-2025-001、LOG-2025-002、LOG-2025-011、LOG-2025-017、LOG-2025-022、LOG-2025-027
- **邊界案例**（28-29天）：LOG-2025-009、LOG-2025-010、LOG-2025-021
- **有反饋案例**：LOG-2025-007、LOG-2025-008、LOG-2025-012 等

## 項目結構

```
compliance-silence-detector/
├── compliance_silence_detector/  # 核心模組
├── data/                         # 示例數據
├── buymeacoffee.png             # 打賞二維碼
├── .gitignore
├── requirements.txt
├── main.py
└── README.md
```

## 許可證

MIT License

---

## 支持作者

如果您觉得这个项目对您有帮助，欢迎打赏支持！

![Buy Me a Coffee](buymeacoffee.png)

**Buy me a coffee (crypto)**

| 币种 | 地址 |
|------|------|
| BTC | `bc1qc0f5tv577z7yt59tw8sqaq3tey98xehy32frzd` |
| ETH / USDT | `0x3b7b6c47491e4778157f0756102f134d05070704` |
| SOL | `6Xuk373zc6x6XWcAAuqvbWW92zabJdCmN3CSwpsVM6sd` |
