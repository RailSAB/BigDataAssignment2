from cassandra.cluster import Cluster
import subprocess

keyspace_name = "search_engine"


def read_hdfs_file(path):
    result = subprocess.run(
        ["hdfs", "dfs", "-cat", path + "/part-*"],
        capture_output=True,
        text=True
    )
    return result.stdout.splitlines()


def create_tables(session):
    session.execute(f"""
        CREATE KEYSPACE IF NOT EXISTS {keyspace_name}
        WITH replication = {{'class': 'SimpleStrategy', 'replication_factor': 1}}
    """)

    session.set_keyspace(keyspace_name)

    session.execute("""
        CREATE TABLE IF NOT EXISTS vocabulary (
            term text PRIMARY KEY,
            df int
        )
    """)

    session.execute("""
        CREATE TABLE IF NOT EXISTS index_table (
            term text,
            doc_id text,
            doc_title text,
            tf int,
            PRIMARY KEY (term, doc_id)
        )
    """)

    session.execute("""
        CREATE TABLE IF NOT EXISTS documents (
            doc_id text PRIMARY KEY,
            doc_title text,
            doc_len int
        )
    """)

    session.execute("""
        CREATE TABLE IF NOT EXISTS corpus_stats (
            stat_name text PRIMARY KEY,
            stat_value double
        )
    """)


def clear_tables(session):
    session.execute("TRUNCATE vocabulary")
    session.execute("TRUNCATE index_table")
    session.execute("TRUNCATE documents")
    session.execute("TRUNCATE corpus_stats")


def insert_vocabulary(session):
    lines = read_hdfs_file("/indexer/vocabulary")
    query = session.prepare("INSERT INTO vocabulary (term, df) VALUES (?, ?)")

    rows = 0

    for line in lines:
        parts = line.strip().split("\t")
        if len(parts) != 2:
            continue

        term = parts[0]

        try:
            df = int(parts[1])
        except:
            continue

        session.execute(query, (term, df))
        rows += 1

    print("Loaded vocabulary rows:", rows)


def insert_index(session):
    lines = read_hdfs_file("/indexer/index")
    query = session.prepare(
        "INSERT INTO index_table (term, doc_id, doc_title, tf) VALUES (?, ?, ?, ?)"
    )

    rows = 0

    for line in lines:
        parts = line.strip().split("\t")
        if len(parts) != 4:
            continue

        term = parts[0]
        doc_id = parts[1]
        doc_title = parts[2]

        try:
            tf = int(parts[3])
        except:
            continue

        session.execute(query, (term, doc_id, doc_title, tf))
        rows += 1

    print("Loaded index rows:", rows)


def insert_documents(session):
    lines = read_hdfs_file("/indexer/documents")
    query = session.prepare(
        "INSERT INTO documents (doc_id, doc_title, doc_len) VALUES (?, ?, ?)"
    )

    rows = 0

    for line in lines:
        parts = line.strip().split("\t")
        if len(parts) != 3:
            continue

        doc_id = parts[0]
        doc_title = parts[1]

        try:
            doc_len = int(parts[2])
        except:
            continue

        session.execute(query, (doc_id, doc_title, doc_len))
        rows += 1

    print("Loaded document rows:", rows)


def insert_stats(session):
    lines = read_hdfs_file("/indexer/corpus_stats")
    query = session.prepare(
        "INSERT INTO corpus_stats (stat_name, stat_value) VALUES (?, ?)"
    )

    rows = 0

    for line in lines:
        parts = line.strip().split("\t")
        if len(parts) != 2:
            continue

        stat_name = parts[0]

        try:
            stat_value = float(parts[1])
        except:
            continue

        session.execute(query, (stat_name, stat_value))
        rows += 1

    print("Loaded corpus stats rows:", rows)


def main():
    cluster = Cluster(["scylla-server"])
    session = cluster.connect()

    create_tables(session)
    clear_tables(session)

    insert_vocabulary(session)
    insert_index(session)
    insert_documents(session)
    insert_stats(session)

    session.shutdown()
    cluster.shutdown()


if __name__ == "__main__":
    main()