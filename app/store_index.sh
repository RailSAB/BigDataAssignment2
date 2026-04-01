echo "[1/3] Checking Scylla..."
python3 - <<'PY'
from cassandra.cluster import Cluster
import time

for i in range(6):
    try:
        cluster = Cluster(["scylla-server"])
        session = cluster.connect()
        session.execute("SELECT release_version FROM system.local")
        session.shutdown()
        cluster.shutdown()
        print("Scylla is ready.")
        break
    except Exception as e:
        print("Scylla is not ready yet...", e)
        time.sleep(10)
else:
    raise RuntimeError("Scylla did not become ready in time")
PY

echo "[2/3] Loading index data into Scylla..."
python3 app.py

echo "[3/3] Verifying loaded tables..."
python3 - <<'PY'
from cassandra.cluster import Cluster

cluster = Cluster(["scylla-server"])
session = cluster.connect("search_engine")

tables = ["vocabulary", "index_table", "documents", "corpus_stats"]

for table in tables:
    row = session.execute(f"SELECT COUNT(*) FROM {table}").one()
    print(f"{table}: {row.count} rows")

session.shutdown()
cluster.shutdown()
PY