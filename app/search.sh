export PYSPARK_DRIVER_PYTHON=$(which python) 

export PYSPARK_PYTHON=./.venv/bin/python

QUERY="$*"

if [ -z "$QUERY" ]; then
  echo "Usage: bash search.sh \"your query here\""
  exit 1
fi

spark-submit \
  --master yarn \
  --conf spark.ui.showConsoleProgress=false \
  --archives /app/.venv.tar.gz#.venv \
  query.py $QUERY