import mysql_utils
import neo4j_utils
import mongodb_utils

from config import database_config

from itertools import product

from sqlalchemy import create_engine, text

import pandas as pd

def setup_all_databases():

    # create views
    #mysql_utils.setup_database()

    # create indexes
    #mongodb_utils.setup_database()
    driver = neo4j_utils.get_neo4j_db()

    connection_str = "mysql+mysqlconnector://" \
    + database_config["user"] \
    + ":" + database_config["password"] \
    + "@" + database_config["host"] \
    + "/ " + database_config["database"]

    engine = create_engine(connection_str)

    interests_table_name = "faculty_keyword_matches"
    interests_table_index = "fkm_name_idx"
    faculty_keywords_agg = neo4j_utils.get_faculty_aggregated_keywords(driver)

    setup_faculty_interest_overlaps(faculty_keywords_agg, engine, interests_table_name, 100000, interests_table_index)

    publications_table_name = "faculty_publication_matches"
    publications_table_index = "fkmpub_name_idx"
    faculty_pub_keywords_agg = neo4j_utils.get_faculty_publication_aggregated_keywords(driver)
    setup_faculty_interest_overlaps(faculty_pub_keywords_agg, engine, publications_table_name, 10000, publications_table_index)


def setup_faculty_interest_overlaps(faculty_keywords_agg, engine, table_name:str, batch_size:int, index_name:str):

    prod = product(faculty_keywords_agg, faculty_keywords_agg)

    faculty_pairs = []
    
    sep = ","

    count = 0
    
    for (f1, f2) in prod:

        if f1["name"] == f2["name"]:
            continue

        intersect = set(f1["keywords"]).intersection(f2["keywords"])

        if len(intersect) == 0:
            continue

        iou_score = round((len(intersect) / len(set(f1["keywords"]).union(f2["keywords"]))) * 100.0, 2)

        shared_str = sep.join(intersect)

        new_record = {"name":f1["name"], "matched_faculty":f2["name"], "score": iou_score, "shared":shared_str}

        if count % 10000 == 0:
            print('processed: ', count)

        faculty_pairs.append(new_record)

        count += 1

    df = pd.DataFrame(faculty_pairs)

    print(df.head())

    with engine.connect() as connection:
        connection.execute(text("DROP TABLE IF EXISTS " + table_name + ";"))
    
        df.to_sql(name=table_name, con=engine, index=False, chunksize=batch_size)

        connection.execute(text("CREATE INDEX "+index_name+" ON " + table_name  + " (name(100))"))


if __name__ == "__main__":
    setup_all_databases()