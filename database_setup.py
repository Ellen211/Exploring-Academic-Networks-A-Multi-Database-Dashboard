'''
This file performs all the operations that are needed to convert the 
base data from MP3/MP4 to a state needed to support all functions for the
project.

Some of these operations include augmenting data, creating views, and creating indexes
'''
import mysql_utils
import neo4j_utils
import mongodb_utils

from config import database_config, mongodb_config, neo4j_config

from itertools import product

from sqlalchemy import create_engine, text

import pandas as pd

'''
This function performs all the operations that are needed to convert the 
base data from MP3/MP4 to a state needed to support all functions for the
project.

Some examples of additional operations include 
1. creating views and materialized views
2. creating indexes
3. Augmenting the data - like the similarity calculations

Comment out the specific lines that are not needed - 
each step should only need to be done once
'''
def setup_all_databases():

    # create views
    mysql_utils.setup_database()

    # create indexes
    mongodb_utils.setup_database(**mongodb_config)
    driver = neo4j_utils.get_neo4j_db(**neo4j_config)

    # do the similarity calculations for both interests and publication similarity
    # We need to use sqlalchemy here instead of mysel_connector 
    # because pandas provides an efficient interface to convert large datasets into sql

    # schema for both is (name, matched_faculty, score, shared)

    connection_str = "mysql+mysqlconnector://" \
    + database_config["user"] \
    + ":" + database_config["password"] \
    + "@" + database_config["host"] \
    + "/ " + database_config["database"]

    # connect to DB via sqlalchemy
    engine = create_engine(connection_str)

    interests_table_name = "faculty_keyword_matches"
    interests_table_index = "fkm_name_idx"

    # get the keywords sets from Neo4j 
    faculty_keywords_agg = neo4j_utils.get_faculty_aggregated_keywords(driver)

    # should be 1.8 million items in this table
    # should take 3-4 minutes
    setup_faculty_interest_overlaps(faculty_keywords_agg, engine, interests_table_name, 100000, interests_table_index)

    publications_table_name = "faculty_publication_matches"
    publications_table_index = "fkmpub_name_idx"

    # get the keywords sets from Neo4j 
    faculty_pub_keywords_agg = neo4j_utils.get_faculty_publication_aggregated_keywords(driver)

    # should be 8.2 million items in this table
    # should take 10-20 minutes 
    setup_faculty_interest_overlaps(faculty_pub_keywords_agg, engine, publications_table_name, 10000, publications_table_index)

'''
Performs Intersection over union calculations to compare 
the similarity and overlap of 2 professors expertise
'''
def setup_faculty_interest_overlaps(faculty_keywords_agg, engine, table_name:str, batch_size:int, index_name:str):

    # to get all pairs perform a cartesian product
    prod = product(faculty_keywords_agg, faculty_keywords_agg)

    faculty_pairs = []
    
    sep = ","

    count = 0
    
    for (f1, f2) in prod:

        # ignore cases where the professor is the same
        if f1["name"] == f2["name"]:
            continue
        
        # find all the shared keywords
        intersect = set(f1["keywords"]).intersection(f2["keywords"])

        # skip entries with no overlap 
        if len(intersect) == 0:
            continue

        # iou = size(intersect) / size(union) * 100
        iou_score = round((len(intersect) / len(set(f1["keywords"]).union(f2["keywords"]))) * 100.0, 2)

        # find all shared keywords
        shared_str = sep.join(intersect)

        # generate the new SQL tuples
        new_record = {"name":f1["name"], "matched_faculty":f2["name"], "score": iou_score, "shared":shared_str}

        if count % 10000 == 0:
            print('processed: ', count)

        faculty_pairs.append(new_record)

        count += 1

    # conevrt to sql using pandas
    # create the table and index
    df = pd.DataFrame(faculty_pairs)

    print(df.head())

    with engine.connect() as connection:
        connection.execute(text("DROP TABLE IF EXISTS " + table_name + ";"))
    
        df.to_sql(name=table_name, con=engine, index=False, chunksize=batch_size)

        connection.execute(text("CREATE INDEX "+index_name+" ON " + table_name  + " (name(100))"))


if __name__ == "__main__":
    setup_all_databases()