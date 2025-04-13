from googlesearch import search
from mongodb_utils import get_db, get_collection, mongo_aggregate, print_mongo_result_docs
from time import sleep

'''
import requests

response = requests.get("https://scholar.google.com/citations?user=aO8KpGcAAAAJ&hl=en")
print(response.status_code)
print(response.text)
'''

academicworld = get_db()

faculty = get_collection(academicworld, "faculty")

pipeline = [{"$project": {"_id": 0, "id": 1, "name":1, "univ":"$affiliation.name"}}, {"$limit": 5}]

mongo_result = mongo_aggregate(faculty, pipeline)

file = open("faculty_websites.csv", 'w')

for professor in mongo_result:
    query_str = professor['name'] + " " + professor['univ'] + " Website"
    search_res = search(query_str, num_results=1 )
    sleep(0.05)
    file.write(str(professor['id']) + ","+ next(search_res) + "\n")

