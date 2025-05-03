'''
Provides an interface to MongoDB
to enable querying of the backend document database MongoDB

Performs MongoDB setup
and responds to queries for faculty profiles by name
'''

from pymongo import MongoClient
from pprint import pprint


def get_db(database_name : str = 'academicworld', host: str = 'localhost', port: int = 27017) :
    client = MongoClient(host, port)

    db = client[database_name]

    return db, client

def setup_database(database_name : str = 'academicworld', host: str = 'localhost', port: int = 27017):
    #perform setup like indexes
    db, client = get_db(database_name, host, port)

    faculty_coll = get_collection(db, "faculty")

    faculty_coll.create_index({"name": 1})

    client.close()
    

def get_collection(db, collection_name : str):
    return db[collection_name]

def print_document(doc):
    pprint(doc)

def print_mongo_result_docs(result_docs):
    for doc in result_docs:
        print_document(doc)

'''
A function to examine the first few items of a collection
to get a feel of the data
similar to Pandas' head() funcion
'''
def head(collection, limit : int = 10):
    collection_items = collection.find().limit(limit)

    for doc in collection_items:
        print_document(doc)

'''
Use the debug flag to test proof of concept
so that a query criterion can be checked without having to
traverse the entire database
'''
def mongo_find(collection, criterion : dict, use_limit: bool = False, debug_limit = 10) :
    
    if use_limit:
        return collection.find(criterion).limit(debug_limit)
    
    return collection.find(criterion)

'''
Get the complete document associated with a faculty member
'''
def get_faculty_profile(db, faculty_name: str):
    faculty_coll = get_collection(db, "faculty")
    match_criterion = {"name": faculty_name}
    
    #should project actual attributes we want
    result = faculty_coll.find_one(match_criterion)

    return result  


def mongo_aggregate(collection, pipeline: list[dict]):
    return collection.aggregate(pipeline)

if __name__ == "__main__":
    print('test mongodb')

    setup_database()

    academicWorld, _ = get_db()
    
    faculty = get_collection(academicWorld, "faculty")
    
    print("First 5 faculty items:")
    head(faculty, 5)

    kcchang = mongo_find(faculty, {"name": "Kevin Chenchuan Chang"})

    print("Finding Kevin Chang in Faculty ...")
    print_mongo_result_docs(kcchang)

    match_unwind_pipeline = [{"$match":{"name": "Kevin Chenchuan Chang"}}, 
                    {"$project":{"_id": 0, "name":1, "publication":"$publications"}},
                    {"$unwind":{"path":"$publication"}}]
    
    kcchang_pubs = mongo_aggregate(faculty, match_unwind_pipeline)

    print('What are Kevin\'s publications?')
    print_mongo_result_docs(kcchang_pubs)

    print('Get professor profile for Kevin Chenchuan Chang')

    kcchang_profile = get_faculty_profile(academicWorld, "Kevin Chenchuan Chang")
    print_document(kcchang_profile)

    print('completed mongodb test')