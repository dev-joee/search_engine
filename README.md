# SearchX - Big Data Search Engine

A complete search engine project powered by **FastAPI**, **Apache Hive**, and **Hadoop MapReduce**. This system features a modern dark-mode frontend, voice search, and a robust backend that queries an inverted index stored in Hive.

## 🚀 Project Overview

The project follows a Big Data architecture where:
1. **Hadoop MapReduce** processes raw web data into an **Inverted Index**.
2. **Hive** stores this index for high-performance SQL querying.
3. **FastAPI** acts as a bridge, handling search logic and intersecting results for multi-word queries.
4. **Vanilla JS Frontend** provides a premium, responsive search experience.

## 📁 Project Structure

```text
BigDataProject/
├── frontend/
│   ├── index.html        # Home Search Page
│   ├── results.html      # Search Results Page
│   ├── css/
│   │   └── style.css     # Premium Dark UI Styles
│   └── js/
│       ├── common.js     # Shared logic (Voice, UI, Navigation)
│       └── results.js    # Fetching and Rendering logic
├── backend/
│   ├── app.py            # FastAPI Server (Search API)
│   ├── upload_hive.py    # Hive Data Loader
│   ├── requirements.txt  # Python Dependencies
│   └── part-r-00000      # Hadoop MapReduce Output (Place here)
└── README.md
```

## 🛠 Prerequisites

Ensure you have the following installed and configured:
- **Hadoop 2.x / 3.x** (Running)
- **Apache Hive 1.2.1** (or compatible)
- **Python 3.8+**
- **Java 8** (for Hadoop/Hive)

## 🏃 Steps to Run

### 1. Clone the repository
```bash
git clone https://github.com/YOUSSEF-ALASKRY-7/big_data_project.git
cd big_data_project
```

### 2. Install Python dependencies
```bash
pip install -r backend/requirements.txt
```

### 3. Start Hadoop Services
```bash
start-all.sh
```

### 4. Start HiveServer2
Ensure HiveServer2 is running to allow the Python backend to connect:
```bash
hiveserver2 &
```

### 5. Place Hadoop output file
Copy your MapReduce output file (formatted as `word\turl:freq,url:freq...`) into the `backend/` folder and name it `part-r-00000`.

### 6. Upload data to Hive
Run the script to create the database, table, and import your Hadoop data:
```bash
python backend/upload_hive.py
```

### 7. Start the Search API
Run the FastAPI server using Uvicorn:
```bash
uvicorn backend.app:app --reload --port 5000
```

### 8. Open the website
Simply open `frontend/index.html` in your favorite web browser.

## 🧩 Project Flow

1. **Hadoop MapReduce Output (`part-r-00000`)**
   - The result of analyzing millions of pages.
2. **`upload_hive.py` → Apache Hive (`search_engine_db`)**
   - Parses the tab-separated format and loads it into a Hive table.
3. **FastAPI (`app.py`) on `localhost:5000`**
   - Connects to Hive and executes optimized SQL queries.
4. **Frontend (`index.html` / `results.html`)**
   - Communicates with the API and displays results with a premium UI.

## 🌟 Key Features
- **Voice Search**: Search using your voice (Chrome/Edge).
- **Multi-word Logic**: Intelligent URL intersection and frequency summing.
- **Premium Design**: Dark mode with smooth staggered animations.
- **English UI**: All text and interactions are in English.
- **Arabic Backend Docs**: Code comments in Arabic for educational clarity.
