from fastapi import FastAPI, HTTPException
from mongodb_utils import get_db, get_faculty_profile
from neo4j_utils import (
    get_neo4j_db,  
    faculty_keyword_lookup_citations, 
    faculty_keyword_lookup_stated_interests,
    jsonify_neo4j_result
)

from mysql_utils import setup_database, lookup_keyword_krc

#setup_database()

mongo_instance = get_db()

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
        query_result = jsonify_neo4j_result(
            faculty_keyword_lookup_stated_interests(neo4j_driver, keyword))

    elif method == "citations":
        query_result = jsonify_neo4j_result(
            faculty_keyword_lookup_citations(neo4j_driver, keyword))

    elif method == "krc":
        query_result = lookup_keyword_krc(keyword)

    else:
        raise HTTPException(status_code=400, detail='Invalid method ' + method + 
            '. Must be one of "interests", "citations", "krc".')

    if query_result is None or len(query_result) == 0:
        raise HTTPException(status_code=404, detail="Keyword " + keyword + " not found in database.")
    
    return {"status": "ok", "result": query_result}
