# Big Data Assignment 2

This project is my solution for **Assignment 2** in the **Big Data** course.  
The goal of this assignment is to build a simple search engine using:

- **Hadoop MapReduce**
- **HDFS**
- **PySpark**
- **ScyllaDB**
- **BM25 ranking**

The system takes plain text documents, builds an inverted index, stores index data in ScyllaDB, and then ranks documents for a user query.

---

## Project structure

```text
app/
├── data/                    # generated txt documents
├── mapreduce/               # mapper and reducer scripts
├── app.py                   # loads index data from HDFS into ScyllaDB
├── app.sh                   # main pipeline script
├── build_input_data.py      # creates /input/data from /data
├── create_index.sh          # runs MapReduce indexing pipelines
├── download_parquet.sh      # downloads r.parquet if it does not exist
├── index.sh                 # runs create_index.sh and store_index.sh
├── prepare_data.py          # creates txt files from r.parquet
├── prepare_data.sh          # prepares HDFS input data
├── query.py                 # BM25 ranker
├── search.sh                # runs query.py on YARN
├── start-services.sh        # starts Hadoop services
├── store_index.sh           # stores index data in ScyllaDB
├── requirements.txt         # python dependencies
└── .venv.tar.gz             # packed virtual env for Spark on YARN
```

---

## Download parquet file

Download r.parquet file before start.

You can do it manually from [kaggle](https://www.kaggle.com/datasets/jjinho/wikipedia-20230701?select=r.parquet)

OR

You can try download_parquet.sh:

```bash
pip install gdown
cd app
chmod +x download_parquet.sh
./download_parquet.sh
```

### Using another parquet file

If you want to use another parquet file instead of `r.parquet`, it is possible, but the file should contain at least these columns:

- `id`
- `title`
- `text`

These fields are required in the data preparation step.

There are two ways to use another parquet file:

#### Option 1

Rename your parquet file to:

```text
r.parquet
```

and place it inside the app/ folder.
This is the easiest option because the existing scripts already expect this file name.

#### Option 2

Keep another file name and change it in the scripts.

You need to update the parquet file name in these files:

- prepare_data.py (`parquet_path = "/r.parquet"`)
- prepare_data.sh (`hdfs dfs -rm -r -f /r.parquet || true`, `hdfs dfs -put -f r.parquet /`)

For example, if your file is called my_data.parquet, then replace r.parquet with my_data.parquet in those scripts.

---

## General pipeline

The system works in this order:

1. Read parquet file with PySpark
2. Create plain text documents in the format  
   `<doc_id>_<doc_title>.txt`
3. Upload documents to HDFS `/data`
4. Build `/input/data` in the format  
   `<doc_id>\t<doc_title>\t<doc_text>`
5. Run Hadoop Streaming MapReduce pipelines
6. Create:
   - postings index
   - vocabulary
   - document statistics
   - corpus statistics
7. Store these outputs in ScyllaDB
8. Run BM25 search for user queries

---

## Technologies used

- **Docker Compose** for running the environment
- **Hadoop HDFS** for distributed storage
- **Hadoop Streaming MapReduce** for indexing
- **PySpark** for data preparation and ranking
- **ScyllaDB** for storing the index
- **Python** for implementation of scripts

---

## Index files created in HDFS

After indexing, these folders are created:

- `/indexer/index`  
  Stores postings list in the format:

  `term    doc_id    doc_title    tf`

- `/indexer/vocabulary`  
  Stores document frequency:

  `term    df`

- `/indexer/documents`  
  Stores document statistics:

  `doc_id    doc_title    doc_len`

- `/indexer/corpus_stats`  
  Stores collection statistics:

  `total_docs    value`  
  `avg_doc_len   value`

These are later used for BM25.

---

## ScyllaDB tables

The following tables are used:

### `vocabulary`
Stores document frequency for each term.

- `term`
- `df`

### `index_table`
Stores postings index.

- `term`
- `doc_id`
- `doc_title`
- `tf`

### `documents`
Stores document lengths.

- `doc_id`
- `doc_title`
- `doc_len`

### `corpus_stats`
Stores global statistics.

- `stat_name`
- `stat_value`

---

## How to run

### 1. Start containers

```bash
docker compose up -d
```

### IF YOU SPECIFIED ENTRY POINT IN docker-compose.yaml, NO NEED TO RUN OTHER STEPS

### 2. Enter the master container

```bash
docker exec -it cluster-master bash
cd /app
```

### 3. Run the full pipeline

```bash
bash app.sh
```

This script will:

- start services
- create virtual environment
- install dependencies
- pack the environment for YARN
- prepare data
- create the index
- store the index in ScyllaDB
- run example search queries

---

## Running steps manually

If needed, the pipeline can also be run step by step.

Firstly:

```bash
# Start ssh server
service ssh restart 

# Starting the services
bash start-services.sh

# Creating a virtual environment
python3 -m venv .venv
source .venv/bin/activate

# Install any packages
pip install -r requirements.txt  

# Cleanup
rm -f .venv.tar.gz

# Package the virtual env.
venv-pack -o .venv.tar.gz
```

### Prepare data

```bash
bash prepare_data.sh
```

### Create index in HDFS and storing it in Scylla

```bash
bash index.sh
```

### Run the full indexing process

```bash
bash index.sh
```

### Search

```bash
bash search.sh "machine learning"
```

---

## Example search queries

Some example queries:

```bash
bash search.sh "football club"
bash search.sh "machine learning"
bash search.sh "history of europe"
```

The output shows the top ranked documents based on BM25. Result also saved in `results.json`

---

## Data preparation

The input dataset is taken from `r.parquet`.

The preparation step:

- selects `id`, `title`, `text`
- removes empty values
- creates plain `.txt` documents
- uploads them into HDFS `/data`
- creates `/input/data` for MapReduce

---

## MapReduce pipelines

The indexer is split into four pipelines:

### Pipeline 1 - postings index
Creates term frequency for each term in each document.

### Pipeline 2 - vocabulary
Creates document frequency for each term.

### Pipeline 3 - document statistics
Computes document length.

### Pipeline 4 - corpus statistics
Computes:
- total number of documents
- average document length

---

## BM25 ranking

The ranker is implemented in `query.py`.

For a given query, it:

1. tokenizes the query
2. loads term statistics from ScyllaDB
3. loads postings from ScyllaDB
4. loads document lengths and corpus stats
5. computes BM25 score for each candidate document
6. returns top 10 documents

---
