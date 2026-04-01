INPUT_PATH=${1:-/input/data}

STREAMING_JAR=$(find / -name "hadoop-streaming*.jar" 2>/dev/null | head -n 1)

if [ -z "$STREAMING_JAR" ]; then
  echo "ERROR: Hadoop streaming jar not found"
  exit 1
fi

echo "[1/6] Cleaning old index paths"
hdfs dfs -rm -r -f /indexer || true
hdfs dfs -rm -r -f /tmp/indexer || true

echo "[2/6] Running pipeline 1: postings index"
mapred streaming \
  -files mapreduce/mapper1.py,mapreduce/reducer1.py \
  -mapper "python3 mapper1.py" \
  -reducer "python3 reducer1.py" \
  -input "$INPUT_PATH" \
  -output /indexer/index


echo "[3/6] Running pipeline 2: vocabulary / df"
mapred streaming \
  -files mapreduce/mapper2.py,mapreduce/reducer2.py \
  -mapper "python3 mapper2.py" \
  -reducer "python3 reducer2.py" \
  -input /indexer/index \
  -output /indexer/vocabulary

echo "[4/6] Running pipeline 3: document statistics"
mapred streaming \
  -files mapreduce/mapper3.py,mapreduce/reducer3.py \
  -mapper "python3 mapper3.py" \
  -reducer "python3 reducer3.py" \
  -input "$INPUT_PATH" \
  -output /indexer/documents


echo "[5/6] Running pipeline 4: corpus statistics"
mapred streaming \
  -files mapreduce/mapper4.py,mapreduce/reducer4.py \
  -mapper "python3 mapper4.py" \
  -reducer "python3 reducer4.py" \
  -input /indexer/documents \
  -output /indexer/corpus_stats

echo "[6/6] Merging files..."
hdfs dfs -getmerge /indexer/index /tmp/index.txt
hdfs dfs -rm -r -f /indexer/index_merged || true

hdfs dfs -getmerge /indexer/vocabulary /tmp/vocabulary.txt
hdfs dfs -rm -r -f /indexer/vocabulary_merged || true

hdfs dfs -getmerge /indexer/documents /tmp/documents.txt
hdfs dfs -rm -r -f /indexer/documents_merged || true

hdfs dfs -getmerge /indexer/corpus_stats /tmp/corpus_stats.txt
hdfs dfs -rm -r -f /indexer/corpus_stats_merged || true