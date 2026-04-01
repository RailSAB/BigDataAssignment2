export PYSPARK_DRIVER_PYTHON=$(which python)
unset PYSPARK_PYTHON

echo "[1/6] Deleting old local data..."
rm -rf data
mkdir -p data

echo "[2/6] Deleting old HDFS paths..."
hdfs dfs -rm -r -f /r.parquet || true
hdfs dfs -rm -r -f /data || true
hdfs dfs -rm -r -f /input/data || true

echo "[3/6] Uploading parquet to HDFS..."
hdfs dfs -put -f r.parquet /

echo "[4/6] Creating text documents from parquet..."
spark-submit prepare_data.py

echo "[5/6] Uploading text documents to HDFS /data ..."
hdfs dfs -put -f data /

echo "[6/6] Building /input/data as one partition via Spark RDD..."
spark-submit build_input_data.py