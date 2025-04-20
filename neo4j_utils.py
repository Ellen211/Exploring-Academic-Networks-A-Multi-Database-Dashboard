from neo4j import GraphDatabase, RoutingControl, Driver, EagerResult
from pprint import pprint

def get_neo4j_db(hostname : str = 'neo4j://localhost', port : int = 7687, 
           name: str = 'neo4j', pw : str = 'ilovecs411') -> Driver:
    uri = hostname + ':' + str(port)
    try:
        driver = GraphDatabase.driver(uri, auth=(name, pw))
        driver.verify_connectivity()

        print('Connected to Neo4j!')
        return driver
    except:
        print('Connection to Neo4j failed')

    return None

def print_neo4j_result(records: EagerResult):
    for record in records:
        pprint(record)

def jsonify_neo4j_result(records: EagerResult):
    json_data = [r.data() for r in records]
    return json_data

def examine_set(driver: Driver, database_name : str, 
    set_name: str, limit : int = 5) -> EagerResult:

    query_str = "MATCH (item:" + set_name +") RETURN item LIMIT " + str(limit)
    records, _, _ = driver.execute_query(query_str, database_=database_name,
        routing_=RoutingControl.READ)
    
    return records

def execute_query(driver: Driver, database_name: str,
    query_str:str) -> EagerResult:
    records, _, _ = driver.execute_query(query_str, database_=database_name,
        routing_=RoutingControl.READ)
    
    return records

def faculty_keyword_lookup_stated_interests(driver: Driver, keyword: str, max_results: int  = 10):
    keyword_query = '''MATCH (f:FACULTY) -[ii:INTERESTED_IN]->(k:KEYWORD{name:"'''+ keyword +'''"}) 
    WITH trim(f.name) AS faculty_name, ii.score AS score 
    RETURN faculty_name, score 
    ORDER BY score DESC
    LIMIT ''' + str(max_results) + ''';'''

    records = jsonify_neo4j_result(execute_query(driver, "academicworld", keyword_query))
    return records

def faculty_keyword_lookup_citations(driver: Driver, keyword: str, max_results: int = 10):
    keyword_query = '''MATCH (f:FACULTY)-[:PUBLISH]->(p:PUBLICATION)-
    [:LABEL_BY]->(k:KEYWORD{name:"''' + keyword + '''"}) 
    WITH trim(f.name) AS faculty_name, sum(p.numCitations) AS num_citations 
    WHERE num_citations > 0 RETURN faculty_name, num_citations 
    ORDER BY num_citations DESC, faculty_name 
    LIMIT ''' + str(max_results) + ''';'''

    records = jsonify_neo4j_result(execute_query(driver, "academicworld", keyword_query))

    return records

def lookup_faculty_coauthors(driver: Driver, faculty_name: str, max_results: int = 10):
    coauthor_query = '''
    MATCH (f:FACULTY{name:"''' + faculty_name + '''"})-[:PUBLISH]->(p:PUBLICATION)<-[:PUBLISH]-(co:FACULTY) 
    RETURN TRIM(co.name) AS coauthor, COUNT(p) AS num_papers 
    ORDER BY num_papers DESC 
    LIMIT ''' + str(max_results) + ''';'''

    records = jsonify_neo4j_result(execute_query(driver, "academicworld", coauthor_query))

    return records


def get_faculty_aggregated_keywords(driver: Driver) -> EagerResult:
    agg_query = '''
    MATCH (f:FACULTY)-[:INTERESTED_IN]->(k:KEYWORD) 
    RETURN TRIM(f.name) AS name, COLLECT(k.name) AS keywords;
    '''

    records = execute_query(driver, "academicworld", agg_query)

    return records

def get_faculty_publication_aggregated_keywords(driver: Driver) -> EagerResult:
    agg_query = '''
    MATCH(f:FACULTY)-[:PUBLISH]->(p:PUBLICATION)-[:LABEL_BY]->(k:KEYWORD) 
    RETURN TRIM(f.name) AS name, COLLECT(DISTINCT k.name) AS keywords
    LIMIT 3000;
    '''

    records = execute_query(driver, "academicworld", agg_query)

    return records

if __name__ == "__main__":
    
    print('test neo4j')

    db = get_neo4j_db()
    
    univs = examine_set(db, "academicworld", "FACULTY")

    print('First 5 faculty items:')
    print_neo4j_result(univs)

    uiuc_profs_query = '''MATCH (f:FACULTY)-[:AFFILIATION_WITH]->
        (u:INSTITUTE{name:"University of illinois at Urbana Champaign"}) 
        RETURN f LIMIT 5'''

    print('Some UIUC Professors:')
    uiuc_profs = execute_query(db, "academicworld", uiuc_profs_query)

    print_neo4j_result(uiuc_profs)

    print('Keywork prof lookup - stated interests:')
    data_mining_stated = faculty_keyword_lookup_stated_interests(db, "data mining") 

    print_neo4j_result(data_mining_stated)

    print('Keywork prof lookup - by num citations:')
    data_mining_citations = faculty_keyword_lookup_citations(db, "data mining") 

    print_neo4j_result(data_mining_citations)   

    print('test neo4j complete')
    