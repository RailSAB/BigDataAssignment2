INPUT_PATH=${1:-/input/data}

echo "[1/2] Creating index in HDFS..."
bash create_index.sh "$INPUT_PATH"

echo "[2/2] Storing index in Scylla..."
bash store_index.sh