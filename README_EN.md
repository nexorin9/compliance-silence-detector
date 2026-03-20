# Compliance Silence Detector

## Project Description

Identify the "silence" state when hospitals submit data to regulatory systems but receive no feedback for a long period, detecting Passive Compliance Failure.

## Features

- **Silence Detection**: Automatically identify records with no feedback for a long period after submission
- **Severity Classification**: Classify silence into four levels (Low/Medium/High/Severe) based on number of silent days
- **Multi-format Support**: Support CSV and JSON format log input
- **Flexible Thresholds**: Customizable silence threshold (default: 30 days)
- **Report Generation**: Generate analysis reports in HTML and JSON formats

## Core Concept

Incorporating the psychological concept of "Learned Helplessness," this project helps hospitals discover the "silence killers" in the regulatory feedback loop — those submitted records that have been silent for a long time, which may indicate systemic problems.

## Installation

```bash
pip install -r requirements.txt
```

## Usage Examples

```bash
# Basic usage
python main.py --input data/sample_logs.csv --output output/

# Custom threshold (14 days)
python main.py --input data/sample_logs.csv --threshold 14 --output output/

# Specify output format
python main.py --input data/sample_logs.csv --format html --output output/

# View help
python main.py --help
```

## Input Data Format

### CSV Format
```csv
id,timestamp,content,category,feedback_timestamp,feedback_content
1,2024-01-15 10:30:00,Quality Report Case A,Quality Report,2024-01-20 14:00:00,Received
2,2024-02-01 09:00:00,Adverse Event Report B,Adverse Event,,
```

### JSON Format
```json
[
  {
    "id": "1",
    "timestamp": "2024-01-15 10:30:00",
    "content": "Quality Report Case A",
    "category": "Quality Report",
    "feedback_timestamp": "2024-01-20 14:00:00",
    "feedback_content": "Received"
  }
]
```

## Output Reports

- **HTML Report**: Contains summary statistics, silence record list, category distribution chart (pure inline CSS, no external dependencies)
- **JSON Report**: Structured data for further program processing

## Silence Threshold Reference

| Silent Days | Severity |
|-------------|----------|
| < 7 days   | Low       |
| 7-14 days  | Medium     |
| 14-30 days | High       |
| > 30 days  | Severe     |

## Sample Data

`data/sample_logs.csv` and `data/sample_logs.json` contain 30 sample records spanning approximately 1 year (December 2025 to March 2026), including the following categories:

- **Quality Reporting**: Medical quality indicators, medical record quality, clinical pathways, etc.
- **Adverse Events**: Patient falls, adverse drug reactions, transfusion reactions, medical devices, etc.
- **Medical Insurance Reconciliation**: Outpatient/inpatient medical insurance settlement, DRG/DIP payment reconciliation, etc.
- **Data Reporting**: Diagnosis data, test results, imaging data, prescription data, etc.

Sample data includes various silence scenarios:
- **Severe Silence** (>30 days): LOG-2025-001, LOG-2025-002, LOG-2025-011, LOG-2025-017, LOG-2025-022, LOG-2025-027
- **Boundary Cases** (28-29 days): LOG-2025-009, LOG-2025-010, LOG-2025-021
- **Feedback Cases**: LOG-2025-007, LOG-2025-008, LOG-2025-012, etc.

## Project Structure

```
compliance-silence-detector/
├── compliance_silence_detector/  # Core modules
├── data/                         # Sample data
├── buymeacoffee.png             # Donation QR code
├── .gitignore
├── requirements.txt
├── main.py
└── README.md
```

## License

MIT License
