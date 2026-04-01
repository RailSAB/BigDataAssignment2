from pyspark.sql import SparkSession
from pyspark.sql.functions import col, trim, length
from pathvalidate import sanitize_filename
import os
import shutil

spark = SparkSession.builder \
    .appName("prepare data") \
    .getOrCreate()

parquet_path = "/r.parquet"
output_folder = "data"
doc_count = 150


if os.path.exists(output_folder):
    shutil.rmtree(output_folder)
os.makedirs(output_folder, exist_ok=True)

df = spark.read.parquet(parquet_path)

df = df.select("id", "title", "text") \
    .filter(col("id").isNotNull()) \
    .filter(col("title").isNotNull()) \
    .filter(col("text").isNotNull()) \
    .filter(length(trim(col("text"))) > 0)

df = df.orderBy("id").limit(doc_count)


def save_doc(row):
    doc_id = str(row["id"])
    title = sanitize_filename(str(row["title"])).replace(" ", "_")
    text = row["text"]

    file_name = doc_id + "_" + title + ".txt"
    file_path = os.path.join(output_folder, file_name)

    with open(file_path, "w", encoding="utf-8") as f:
        f.write(text)


df.foreach(save_doc)

spark.stop()