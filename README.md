# Medicaid Provider Spending Analysis

A simple data analysis project that downloads and explores the **CMS Medicaid Provider Spending** dataset -- over 100 million rows of real Medicaid claims data from 2018 to 2024.

This project uses **DuckDB** (a fast, in-process SQL engine) so you can query billions of dollars in healthcare spending right from your laptop, without needing a database server or loading everything into memory.

---

## What This Project Does

1. **Downloads** the official Medicaid Provider Spending dataset from Hugging Face (published by HHS/CMS)
2. **Converts** the raw CSV file (~3.6 GB) into a compressed Parquet file for much faster querying
3. **Explores** the data with SQL queries that answer questions like:
   - How much did Medicaid spend each year?
   - What are the most expensive medical procedures?
   - Which providers received the most Medicaid payments?
   - How are payments distributed across claims?

### About the Dataset

The dataset contains provider-level Medicaid spending aggregated from outpatient and professional claims. Each row represents a unique combination of provider, medical procedure code, and month. It covers fee-for-service, managed care, and CHIP programs across all U.S. states and territories.

**Source:** [HHS-Official/medicaid-provider-spending on Hugging Face](https://huggingface.co/datasets/HHS-Official/medicaid-provider-spending)

---

## Getting Started

These instructions will walk you through setting up the project step by step. If you get stuck on any step, paste the error message into your AI assistant and ask for help.

### Prerequisites

- **Python 3.10 or newer** -- If you don't have Python installed, ask your AI assistant: *"How do I install Python on Windows?"*
- **Git** -- If you don't have Git installed, ask your AI assistant: *"How do I install Git on Windows?"*
- About **5 GB of free disk space** for the dataset

### Step 1: Clone This Repository

Open a terminal (PowerShell on Windows, Terminal on Mac) and run:

```
git clone https://github.com/jjackson/claims-example.git
cd claims-example
```

### Step 2: Create a Virtual Environment

A virtual environment keeps this project's packages separate from the rest of your computer. Run these commands:

**On Windows (PowerShell):**
```
python -m venv venv
.\venv\Scripts\Activate.ps1
```

**On Mac/Linux:**
```
python3 -m venv venv
source venv/bin/activate
```

You should see `(venv)` appear at the beginning of your terminal prompt. This means the virtual environment is active.

### Step 3: Install Dependencies

```
pip install -r requirements.txt
```

This will install DuckDB, Hugging Face Hub, and the other packages the scripts need. It may take a minute or two.

### Step 4: Download the Dataset

```
python download_data.py
```

This downloads the Medicaid Provider Spending dataset from Hugging Face (~3.6 GB). It will take several minutes depending on your internet speed. The files will be saved into the `data/` folder.

**Note:** The data files are too large to include in this repository, which is why you need to download them yourself.

### Step 5: Convert CSV to Parquet

```
python inspect_and_convert.py
```

This script does two things:
- Shows you a preview of the data (first few rows, column names, row count)
- Converts the CSV into a Parquet file with compression, which makes all future queries much faster

### Step 6: Explore the Data

```
python explore_data.py
```

This runs a series of SQL queries against the Parquet file and prints out summary statistics, yearly spending trends, top procedures, payment distributions, and top providers.

---

## Project Files

| File | What It Does |
|------|-------------|
| `download_data.py` | Downloads the dataset from Hugging Face |
| `inspect_and_convert.py` | Previews the CSV and converts it to Parquet format |
| `explore_data.py` | Runs analysis queries and prints results |
| `requirements.txt` | Lists all Python packages needed |

---

## Troubleshooting

**"python is not recognized"** -- Python isn't installed or isn't in your system PATH. Ask your AI assistant for help installing Python.

**The download seems stuck** -- The dataset is ~3.6 GB. On a slower connection it can take 10-20 minutes. Let it run.

**"No such file or directory" when running explore_data.py** -- Make sure you ran Steps 4 and 5 first. The Parquet file needs to be created before you can explore it.

**Permission errors on Windows** -- Try running PowerShell as Administrator, or ask your AI assistant to help with execution policy settings (`Set-ExecutionPolicy`).

---

## What's Next?

Once you have the data loaded, you can:
- Modify `explore_data.py` to write your own SQL queries
- Open a Jupyter notebook (`jupyter lab`) and explore interactively
- Ask your AI assistant to help you write queries like *"Show me the top 10 providers in Texas by total spending"*

---

## Data Notes

- Rows with fewer than 12 total claims are excluded from the dataset for privacy (cell suppression)
- Data is derived from CMS T-MSIS (Transformed Medicaid Statistical Information System) submissions
- Data quality and completeness varies by state
- Time period: January 2018 through December 2024
