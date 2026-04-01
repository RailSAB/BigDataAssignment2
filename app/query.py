import sys
import re
import math
import json
import os
from pyspark.sql import SparkSession
from cassandra.cluster import Cluster

k1 = 1.2
b = 0.75
token_pattern = re.compile(r"[A-Za-z0-9]+")


def tokenize(text):
    return [x.lower() for x in token_pattern.findall(text)]


def bm25(tf, df, doc_len, total_docs, avg_doc_len):
    if df == 0 or total_docs == 0 or avg_doc_len == 0:
        return 0.0

    idf = math.log(total_docs / df)
    top = tf * (k1 + 1)
    bottom = tf + k1 * ((1 - b) + b * (doc_len / avg_doc_len))

    if bottom == 0:
        return 0.0

    return idf * (top / bottom)


query = " ".join(sys.argv[1:]).strip()
if query == "":
    print("No query provided")
    sys.exit(0)

terms = tokenize(query)
if len(terms) == 0:
    print("No valid query terms found")
    sys.exit(0)

spark = SparkSession.builder.appName("search").getOrCreate()
sc = spark.sparkContext
sc.setLogLevel("ERROR")

cluster = Cluster(["scylla-server"])
session = cluster.connect("search_engine")

stats = {}
for row in session.execute("SELECT stat_name, stat_value FROM corpus_stats"):
    stats[row.stat_name] = row.stat_value

total_docs = int(stats.get("total_docs", 0))
avg_doc_len = float(stats.get("avg_doc_len", 0))

doc_info = {}
for row in session.execute("SELECT doc_id, doc_title, doc_len FROM documents"):
    doc_info[str(row.doc_id)] = (row.doc_title, int(row.doc_len))

df_query = session.prepare("SELECT df FROM vocabulary WHERE term = ?")
posting_query = session.prepare(
    "SELECT term, doc_id, doc_title, tf FROM index_table WHERE term = ?"
)

df_map = {}
postings = []

for term in terms:
    df_row = session.execute(df_query, [term]).one()
    if df_row is not None:
        df_map[term] = int(df_row.df)

    for row in session.execute(posting_query, [term]):
        postings.append((row.term, str(row.doc_id), row.doc_title, int(row.tf)))

session.shutdown()
cluster.shutdown()

if len(postings) == 0:
    print("No matching documents found")
    spark.stop()
    sys.exit(0)

rdd = sc.parallelize(postings)

def calc_score(x):
    term, doc_id, doc_title, tf = x

    if term not in df_map or doc_id not in doc_info:
        return (doc_id, (doc_title, 0.0))

    doc_len = doc_info[doc_id][1]
    score = bm25(tf, df_map[term], doc_len, total_docs, avg_doc_len)

    return (doc_id, (doc_title, score))

scores = rdd.map(calc_score)
scores = scores.reduceByKey(lambda a, b: (a[0], a[1] + b[1]))

top_docs = scores.takeOrdered(10, key=lambda x: -x[1][1])

results = []

for i, item in enumerate(top_docs, 1):
    doc_id = item[0]
    doc_title = item[1][0]
    score = round(item[1][1], 6)

    print(str(i) + "\t" + doc_id + "\t" + doc_title + "\t" + str(score))

    results.append({
        "rank": i,
        "doc_id": doc_id,
        "doc_title": doc_title,
        "score": score
    })

output_file = "results.json"

all_results = []
if os.path.exists(output_file):
    try:
        with open(output_file, "r", encoding="utf-8") as f:
            all_results = json.load(f)
    except:
        all_results = []

all_results.append({
    "query": query,
    "terms": terms,
    "results": results
})

with open(output_file, "w", encoding="utf-8") as f:
    json.dump(all_results, f, ensure_ascii=False, indent=2)

spark.stop()