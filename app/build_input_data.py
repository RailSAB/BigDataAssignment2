from pyspark.sql import SparkSession
import os

spark = SparkSession.builder \
    .appName("build input") \
    .getOrCreate()

sc = spark.sparkContext

docs = sc.wholeTextFiles("hdfs:///data/*.txt")


def make_line(file):
    path, text = file
    name = os.path.basename(path)

    if name.endswith(".txt"):
        name = name[:-4]

    parts = name.split("_", 1)

    doc_id = parts[0]
    doc_title = ""
    if len(parts) > 1:
        doc_title = parts[1]

    text = text.replace("\t", " ").replace("\n", " ").strip()

    return doc_id + "\t" + doc_title + "\t" + text


result = docs.map(make_line).coalesce(1)
result.saveAsTextFile("hdfs:///input/data")

spark.stop()