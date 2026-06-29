# 🚀 Multi-Source Candidate Data Transformer Pipeline

A deterministic, extensible **ETL (Extract, Transform, Load)** and **Master Data Management (MDM)** pipeline that ingests candidate profiles from multiple heterogeneous data sources, resolves duplicate identities using deterministic matching, normalizes inconsistent data, and dynamically projects the final output based on a runtime JSON configuration.

---

## 📖 Overview

Organizations often receive candidate information from multiple systems where:

- Different schemas are used
- Duplicate records exist
- Field names vary
- Data quality is inconsistent

This project consolidates all incoming records into a **single Golden Candidate Profile** while preserving complete data lineage and allowing runtime-controlled output formatting.

---

## ✨ Features

### 🔹 Deterministic Entity Resolution
- Detects duplicate candidate profiles across independent data sources.
- Uses cryptographic hashes generated from stable identity anchors.
- Produces consistent matching without probabilistic algorithms.

### 🔹 Data Lineage & Provenance Tracking
Maintains metadata for every imported field including:

- Source file
- Import method
- Original confidence score
- Field origin
- Transformation history

---

### 🔹 Robust Normalization Engine

Automatically standardizes:

- 📞 Phone numbers → **E.164 format**
- 📍 Locations → Canonical location objects
- 🧠 Skills → Duplicate removal & canonical naming
- 📧 Emails → Validation and normalization

---

### 🔹 Dynamic Projection Layer

Transforms the master candidate profile into **any required output schema** using a runtime JSON configuration.

No code changes are required to:

- Rename fields
- Remove fields
- Flatten arrays
- Change output structure

---

## 🏗 Architecture

```
                +------------------+
                |  CSV / JSON Data |
                +--------+---------+
                         |
                         ▼
                +------------------+
                |     Parsers      |
                +--------+---------+
                         |
                         ▼
                +------------------+
                |  Normalization   |
                +--------+---------+
                         |
                         ▼
                +------------------+
                | Deduplication &  |
                | Entity Resolver  |
                +--------+---------+
                         |
                         ▼
                +------------------+
                | Golden Profile   |
                +--------+---------+
                         |
                         ▼
                +------------------+
                | Runtime JSON     |
                | Transformer      |
                +--------+---------+
                         |
                         ▼
                  Final JSON Output
```

---

# 🛠 Tech Stack

| Component | Technology |
|----------|-------------|
| Language | Python 3.11+ |
| Data Models | Pydantic v2 |
| Testing | Pytest |
| Validation | email-validator |

---

# 📂 Repository Structure

```text
Eightfold_Assignment/
│
├── models.py              # Canonical Pydantic models
├── normalizers.py         # Phone, location and skill normalization
├── parsers.py             # CSV & JSON ingestion utilities
├── engine.py              # Deduplication & conflict resolution engine
├── transformer.py         # Runtime projection engine
├── main.py                # CLI entry point
│
├── test_models.py         # Automated unit tests
└── requirements.txt       # Project dependencies
```

---

# ⚙️ Installation

Clone the repository and create a virtual environment.

```bash
cd Eightfold_Assignment/

python3 -m venv env
source env/bin/activate

pip install --upgrade pip
pip install -r requirements.txt
```

If installing manually:

```bash
pip install pytest pydantic email-validator
```

---

# 🧪 Running Tests

Run the automated test suite to verify model validation and core functionality.

```bash
pytest test_models.py -v
```

---

# 🚀 Running the Pipeline

Execute the pipeline using the CLI.

```bash
python main.py \
    --input-dir ./data_inputs \
    --config ./runtime_config.json \
    --output ./final_output.json
```

---

# 📌 CLI Arguments

| Argument | Description |
|----------|-------------|
| `--input-dir` | Directory containing CSV/JSON source files |
| `--config` | Runtime configuration describing output schema |
| `--output` | Destination path for transformed JSON |

---

# ⚙ Runtime Configuration

The pipeline behavior is controlled using a JSON configuration file.

Example:

```json
{
  "fields": {
    "primary_email": {
      "path": "emails[0]"
    },
    "phone": {
      "path": "phones[0]"
    },
    "skills": {
      "path": "skills"
    }
  }
}
```

The configuration supports:

- Selecting fields
- Renaming fields
- Nested paths
- Flattening arrays
- Missing-value policies

---

# 🛡 Edge Cases Handled

### ✅ Malformed Data

Optional fields containing invalid or missing values are safely converted to `None` without interrupting execution.

---

### ✅ CSV Escaping

Correctly parses fields containing commas inside quoted strings such as:

```text
"Python, Java, SQL"
```

or

```text
"New York, NY"
```

---

### ✅ Duplicate Identity Resolution

Multiple candidate records referring to the same individual are merged into a single canonical profile.

---

### ✅ Array Flattening

When a runtime configuration requests a scalar field from an array (e.g., first email), the transformer automatically flattens the value.

Example:

```json
{
    "emails": [
        "john@gmail.com",
        "john@yahoo.com"
    ]
}
```

↓

```json
{
    "primary_email": "john@gmail.com"
}
```

---

### ✅ Schema Evolution

New fields can be introduced via configuration without modifying the transformation engine.

---

# 📈 Pipeline Workflow

1. Read all CSV/JSON input files.
2. Parse records into canonical models.
3. Normalize field values.
4. Resolve duplicate identities.
5. Merge candidate information.
6. Preserve provenance metadata.
7. Apply runtime projection rules.
8. Export the final JSON.

---

# 📄 Output

The pipeline produces a consolidated **Golden Candidate Profile** containing:

- Canonical candidate information
- Normalized values
- Provenance metadata
- Runtime-selected output schema

Example:

```json
[
  {
    "name": "John Doe",
    "primary_email": "john@example.com",
    "phone": "+14155552671",
    "skills": [
      "Python",
      "SQL"
    ]
  }
]
```

---

# 🎯 Design Goals

- Deterministic processing
- Extensible architecture
- Schema-driven transformations
- Strong validation
- High testability
- Maintainable codebase
- Production-ready modular design

---

# 📜 License

This project was developed as part of the **Eightfold AI Assignment** and is intended for educational and evaluation purposes.
