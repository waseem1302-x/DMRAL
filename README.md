# DMRAL

This repository contains the code and benchmarks for the paper **Decomposition-Driven Multi-Table Retrieval and Reasoning for Numerical Question Answering**.

---

## 📦 Benchmarks

We release two benchmarks to support evaluation:

- [**SpiderWild**](https://drive.google.com/drive/u/0/folders/1jtQQEOuRN7jz3LJ9f4QJlzrSXnGeiF41)  
- [**BirdWild**](https://drive.google.com/drive/u/0/folders/1FM2rXHoqVXXDhCCE0IadrRrzbxcnz8sL)

Each benchmark adapts an existing text-to-SQL dataset into a more realistic setting for multi-table question answering over large-scale table collections.


### Setup

- **Table collection:**  
  Download the benchmark table files and place the CSV files under the corresponding datalake directory, e.g., `dataset/datalake/spiderwild/` or `dataset/datalake/birdwild/`.

- **Questions and Labels:**  
The associated questions, relevant tables, and answers are located in the `dataset/label` directory. 

- **Trained models:** 
  Download [**Coverage Scoring Function Models**](https://drive.google.com/drive/u/0/folders/1YtP7GuXNfrIkJCsCqOjpxN54dFo2D17-) and put them under code/checkpoint

- **LLM config:**
  Modify "api_key" in model_config.py located in the `code/utils` directory.
---

## 🚀 Running the DMRAL Framework

### 1. Installation

Create and activate a conda environment, then install all required Python dependencies:

```bash
conda create -n dmral_env python=3.8 -y
conda activate dmral_env
pip install -r requirements.txt
```

### 2. Running the Full Pipeline
> **Note**: Before running `bash.sh`, update both `PYTHONPATH` and `dataset_name` in `code/bash.sh`. Set `PYTHONPATH` to the absolute path of the `code` directory, and set `dataset_name` to either `spiderwild` or `birdwild`.

```bash
bash code/bash.sh
```

## Contact
If you have any issue, please contact feng.luo@student.rmit.edu.au.
