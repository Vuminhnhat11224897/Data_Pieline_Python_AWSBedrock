# 🚀 AI Data Pipeline Project

A comprehensive 3-layer data processing pipeline for extracting, transforming, and processing data with AI inference capabilities.

## 🏗️ Architecture Overview

```
┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│   Bronze    │───▶│   Silver    │───▶│    Gold     │
│   Layer     │    │   Layer     │    │   Layer     │
└─────────────┘    └─────────────┘    └─────────────┘
     Raw Data       Clean Data        AI Results
```

### 🔶 Bronze Layer
- **Purpose**: Raw data extraction from PostgreSQL
- **Output**: Raw CSV/Parquet files with metadata
- **Features**: 
  - Connection pooling
  - Metadata tracking
  - Data quality reporting
  - Error handling

### 🔷 Silver Layer (Coming Soon)
- **Purpose**: Data transformation and normalization
- **Output**: Clean JSON data on S3
- **Features**: 
  - Data validation
  - Format standardization
  - Quality checks

### 🔸 Gold Layer (Coming Soon) 
- **Purpose**: AI inference with Amazon Bedrock
- **Output**: Processed results ready for consumption
- **Features**:
  - Model inference
  - Result formatting
  - Data loading back to PostgreSQL

## 🛠️ Setup Instructions

### 1. Clone and Setup Environment
```bash
git clone <repository-url>
cd AI_product
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configure Environment Variables
```bash
cp .env.example .env
# Edit .env with your actual credentials
```

### 3. Configure Database
```bash
cp bronze/config/sample_db_config.yaml bronze/config/db_config.yaml  
# Edit with your database credentials
```

## 🚦 Usage

### Run Complete Pipeline
```bash
python main.py
```

### Run Specific Layers
```bash
# Bronze Layer only
python bronze/run_extraction.py

# Run tests
python tests/run_tests.py
```

### Test Database Connection
```bash
python tests/bronze/test_connection.py
```

## 📊 Current Status

| Component | Status | Features |
|-----------|--------|----------|
| Bronze Layer | ✅ Complete | Data extraction, metadata tracking, quality reports |
| Silver Layer | 🔄 Planned | Data transformation, S3 integration |
| Gold Layer | 🔄 Planned | Bedrock inference, result loading |
| Testing | ✅ Complete | Comprehensive test suite with 100% pass rate |
| Security | ✅ Complete | Secrets management, .gitignore protection |

## 📁 Project Structure

```
AI_product/
├── 🔶 bronze/                    # Bronze Layer (Raw Data)
│   ├── extractors/               # Database extraction modules
│   ├── metadata/                 # Metadata tracking
│   ├── config/                   # Configuration files
│   ├── data/                     # Generated data (ignored by Git)
│   └── logs/                     # Log files (ignored by Git)
├── 🔷 silver/                    # Silver Layer (Transformed Data)
│   └── data/processed/           # Processed data files
├── 🔸 gold/                      # Gold Layer (AI Results)  
│   └── data/outputs/             # AI inference results
├── 🧪 tests/                     # Comprehensive test suite
│   ├── bronze/                   # Bronze layer tests
│   ├── silver/                   # Silver layer tests (planned)
│   └── gold/                     # Gold layer tests (planned)
├── .env.example                  # Environment template
├── .gitignore                    # Git ignore rules
├── SECURITY.md                   # Security guidelines
└── requirements.txt              # Dependencies
```

## 🧪 Testing

The project includes comprehensive testing:

```bash
# Run all tests
python tests/run_tests.py

# Test results:
# ✅ Connection Test: PASSED
# ✅ Advanced Connector Test: PASSED  
# ✅ Data Extraction Test: PASSED
# ✅ Main Pipeline Integration Test: PASSED
# 🎯 Success Rate: 100.0%
```

## 🔐 Security Features

- **Environment Variables**: All secrets in `.env` file (ignored by Git)
- **Configuration Protection**: Database credentials separated from code
- **Data Protection**: Raw data files ignored by Git
- **Secret Scanning**: Comprehensive `.gitignore` rules
- **Best Practices**: Security guidelines in `SECURITY.md`

## 📈 Performance

- **Data Processing**: 1,310+ rows extracted in ~0.2 seconds
- **Connection Pooling**: Optimized database connections
- **Error Handling**: Robust error recovery and logging
- **Memory Efficient**: Automatic data format optimization

## 🤝 Contributing

1. Follow security guidelines in `SECURITY.md`
2. Run tests before committing: `python tests/run_tests.py`
3. Never commit secrets or large data files
4. Update documentation for new features

## 📋 Data Flow

```mermaid
graph LR
    A[PostgreSQL] -->|Extract| B[Bronze Layer]
    B -->|Raw Files| C[Parquet/CSV]
    B -->|Metadata| D[Quality Reports]
    C -->|Transform| E[Silver Layer]
    E -->|Clean Data| F[S3 JSON]
    F -->|Inference| G[Gold Layer]
    G -->|AI Results| H[Final Output]
```

## 🔧 Technologies Used

- **Python 3.10+** - Core language
- **SQLAlchemy** - Database ORM
- **PostgreSQL** - Data source
- **Pandas** - Data processing
- **Parquet** - Efficient data storage
- **AWS S3** - Cloud storage (planned)
- **Amazon Bedrock** - AI inference (planned)
- **PyYAML** - Configuration management

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🚨 Important Notes

- ⚠️ **Never commit `.env` files or real credentials**
- ⚠️ **Database config file contains credentials - already ignored by Git**  
- ⚠️ **Raw data files are ignored - use sample files for testing**
- ✅ **All tests passing with 100% success rate**
- ✅ **Security measures in place**

---

**Built with ❤️ for scalable AI data processing**