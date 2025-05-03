'''
Implements a REST API Server via the FastAPI framework

to enable the frontend to request profiles, topic expertise, 
and faculty similarity data from the backend
'''
from fastapi import FastAPI, HTTPException
from mongodb_utils import get_db, get_faculty_profile
from neo4j_utils import (
    get_neo4j_db,  
    faculty_keyword_lookup_citations, 
    faculty_keyword_lookup_stated_interests,
    lookup_faculty_coauthors
)
from mysql_utils import lookup_keyword_krc, find_similar_faculty_expertise

from database_setup import setup_all_databases

from config import mongodb_config, neo4j_config, database_setup_needed

# perform database setup if necessary
if database_setup_needed:
    setup_all_databases()

# connect to databases
mongo_instance, _ = get_db(**mongodb_config)

neo4j_driver = get_neo4j_db(**neo4j_config)

# initiate the FastAPI server
app = FastAPI()

'''
a main page for the server - should not need to call this
'''
@app.get("/")
async def root():
    return {"message": "Hello World"}

'''
Retrieves the MongoDB document associated with a faculty name

Sample request URL like 
host:port/profile?faculty_name=Kevin%20Chenchuan%20Chang
'''
@app.get("/profile")
async def get_profile(faculty_name: str):
    
    # get from mongo
    result = get_faculty_profile(mongo_instance, faculty_name)

    if result is None:
        raise HTTPException(status_code=404, detail="No profile found for "+ faculty_name)
    else:
        del(result["_id"])
        return {"status": "ok", "result": result}

'''
A unified endpoint to get the top professors associated with a particular keyword

This can be done by stated interests, number of citations and KRC

Sample request URL like 
host:port/keyword_faculty?keyword=data%20mining&method=krc
'''
@app.get("/keyword_faculty")
async def get_faculty_by_keyword(keyword: str, method:str):

    query_result = []

    #query neo4j
    if method == "interests":
        query_result = faculty_keyword_lookup_stated_interests(neo4j_driver, keyword)

    elif method == "citations":
        query_result = faculty_keyword_lookup_citations(neo4j_driver, keyword)
    # query SQL
    elif method == "krc":
        query_result = lookup_keyword_krc(keyword)

    else:
        raise HTTPException(status_code=400, detail='Invalid method ' + method + 
            '. Must be one of [interests, citations, krc].')

    if query_result is None or len(query_result) == 0:
        raise HTTPException(status_code=404, detail="Keyword " + keyword + " not found in database.")
    
    return {"status": "ok", "result": query_result}

'''
Get the professors who have co-written the most papers with a particular professor
from Neo4j

Sample request URL:
host:port/faculty_coauthors?faculty_name=Kevin%20Chenchuan%20Chang
'''
@app.get("/faculty_coauthors")
async def get_coauthors(faculty_name: str):
    # query Neo4j
    query_result = lookup_faculty_coauthors(neo4j_driver, faculty_name)

    if query_result is None or len(query_result) == 0:
        raise HTTPException(status_code=404, detail="No co-authors found for "+ faculty_name)
    
    return {"status": "ok", "result": query_result}

'''
Retrieves pre-computed Intersection over union values from MYSQL

Does both faculty stated interests and published paper keywords

Sample request URL:
host:port/similar_faculty?faculty_name=Kevin%20Chenchuan%20Chang&method=interests
'''
@app.get("/similar_faculty")
async def get_similar_faculty(faculty_name: str, method: str):

    if method not in ["interests", "publications"]:
        raise HTTPException(status_code=400, detail='Invalid method ' + method + 
            '. Must be one of [interests, publications].')

    query_result = find_similar_faculty_expertise(faculty_name, method)

    if query_result is None or len(query_result) == 0:
        raise HTTPException(status_code=404, detail="Matches for " + faculty_name + " not found in database.")
    
    return {"status":"ok", "result":query_result}

