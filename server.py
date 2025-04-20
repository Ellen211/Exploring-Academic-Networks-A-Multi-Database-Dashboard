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

setup_needed = False

if setup_needed:
    setup_all_databases()

mongo_instance, _ = get_db()

neo4j_driver = get_neo4j_db()

app = FastAPI()


@app.get("/")
async def root():
    return {"message": "Hello World"}

@app.get("/profile")
async def get_profile(faculty_name: str):
    
    result = get_faculty_profile(mongo_instance, faculty_name)

    if result is None:
        raise HTTPException(status_code=404, detail="No profile found for "+ faculty_name)
    else:
        del(result["_id"])
        return {"status": "ok", "result": result}
    
@app.get("/keyword_faculty")
async def get_faculty_by_keyword(keyword: str, method:str):

    query_result = []

    if method == "interests":
        query_result = faculty_keyword_lookup_stated_interests(neo4j_driver, keyword)

    elif method == "citations":
        query_result = faculty_keyword_lookup_citations(neo4j_driver, keyword)

    elif method == "krc":
        query_result = lookup_keyword_krc(keyword)

    else:
        raise HTTPException(status_code=400, detail='Invalid method ' + method + 
            '. Must be one of [interests, citations, krc].')

    if query_result is None or len(query_result) == 0:
        raise HTTPException(status_code=404, detail="Keyword " + keyword + " not found in database.")
    
    return {"status": "ok", "result": query_result}

@app.get("/faculty_coauthors")
async def get_coauthors(faculty_name: str):
    
    query_result = lookup_faculty_coauthors(neo4j_driver, faculty_name)

    if query_result is None or len(query_result) == 0:
        raise HTTPException(status_code=404, detail="No co-authors found for "+ faculty_name)
    
    return {"status": "ok", "result": query_result}

@app.get("/similar_faculty")
async def get_similar_faculty(faculty_name: str, type: str):

    if type not in ["interests", "publications"]:
        raise HTTPException(status_code=400, detail='Invalid type ' + type + 
            '. Must be one of [interests, publications].')

    query_result = find_similar_faculty_expertise(faculty_name, type)

    if query_result is None or len(query_result) == 0:
        raise HTTPException(status_code=404, detail="Matches for " + faculty_name + " not found in database.")
    
    return {"status":"ok", "result":query_result}

