# Database login credentials and connection details are stored in this file

# Database connection configuration
database_config = {
    'host': 'your_host',            # Database host
    'user': 'root',                 # Database username
    'password': 'your_password',    # Database password
    'database': 'academicworld'     # Name of the database to connect to
}

mongodb_config = {
    'host': 'your_host',
    'port': 27017,
    'database_name': 'academicworld'
}

neo4j_config = {
    'host':'neo4j://your_host', 
    'port' : 7687, 
    'name': 'your_username',
    'password': 'your_password'
}

database_setup_needed = False

backend_url = 'http://localhost:8000'