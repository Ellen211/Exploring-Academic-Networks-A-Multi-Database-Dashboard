# This file contains utility methods for MySQL operations
import mysql.connector
from mysql.connector import Error 
from config import database_config 
import pandas as pd
from urllib.parse import urlparse
from rapidfuzz import fuzz

# Method to normalize URLs for database storage
# This method removes 'www.' from the netloc and removes trailing slashes from the path
def normalize_url_for_db(url):
    if not url:
        return '', '', ''
    parsed = urlparse(url)
    domain = parsed.netloc.replace('www.', '').lower()
    path = parsed.path.rstrip('/')
    last_path = path.split('/')[-1].lower()
    normalized = f"{domain}{path}".lower()
    return normalized, domain, last_path

'''
Method to look up a faculty member given their website_url or photo_url,
then rank the results from the database
by how well they match the given website_url or photo_url.

This method finds the faculty members whose:
1. Website or photo URL is a close/perfect match or
2. Name matches part of the URL or
3. University domain (rochester.edu) matches university name (eg., University of Rochester)

Score for each of the results match to the URL is as follows:
+5 points if photo_url or website_url matches
+3 points if name is found in URL
+2 points if university domain matches university name

Also use fuzzy matching to allow for typos and variations in the URL
Finally, rank all professors by score
Then Return the top 3 highest-scoring matches with the score included

'''

'''
Example input:
photo_url = "https://www.cs.rochester.edu/u/www/u/james/home_files/image004.gif"
website_url = "https://www.cs.rochester.edu/u/www/u/james/"
'''

def lookup_url(photo_url):
    connection = None 
    cursor = None
    try:
        # Normalize the photo URL to prepare for matching
        normalized_url, domain, last_path = normalize_url_for_db(photo_url)

        connection = mysql.connector.connect(**database_config)
        cursor = connection.cursor()

        # Fetch all faculty members and their associated universities 
        select_query = ("SELECT f.name, u.name as university_name, f.photo_url "
                        "FROM faculty f "
                        "JOIN university u ON f.university_id = u.id ") 

        cursor.execute(select_query)
        lookup_rows = cursor.fetchall()

        labels = ['name', 'university_name', 'photo_url']
        lookup_data = pd.DataFrame(lookup_rows, columns=labels)

        # Score the results based on the matching criteria
        scored_results = []

        for index, row in lookup_data.iterrows():
            score = 0
            faculty_name = row['name'].lower()
            faculty_univ = row['university_name'].lower()
            faculty_photo = (row['photo_url'] or '').lower()

            faculty_photo_normalized, _, _ = normalize_url_for_db(faculty_photo)

            # Photo URL exact match
            if normalized_url == faculty_photo_normalized:
                score += 5

            # Fuzzy match for name
            if last_path:
                similarity = fuzz.partial_ratio(last_path, faculty_name)
                if similarity > 80:
                    score += 3
                elif similarity > 60:
                    score += 2

            # University domain match
            if domain and domain.split('.')[-2] in faculty_univ:
                score += 2
            
            if score > 0:
                scored_results.append({
                    'name': row['name'],
                    'university_name': row['university_name'],
                    'score': score
                })

        # Sort by descending order with the highest score first
        scored_results = sorted(scored_results, key=lambda x: x['score'], reverse=True)

        # Get the top 3 faculty members based on score
        return scored_results[:3]
    
    except Error as error:
        print(f"Error: {error}")
    
    finally:
        # Close the cursor and connection
        if connection.is_connected():
            cursor.close()
            connection.close()
            

# Method to return research interests of faculty members
def research_interest():
    sql_data = []   # empty list to store SQL data
    global data 
    connection = None 
    cursor = None 

    try:
        # Establish a connection to the database
        connection = mysql.connector.connect(**database_config)
        cursor = connection.cursor()
        
        select_query = ("SELECT f.id, f.name, f.research_interest, u.name "
                        "FROM faculty f "
                        "JOIN university u ON f.university_id = u.id "
                        "WHERE f.research_interest IS NOT NULL "
                        "AND f.research_interest != '' "
                        "LIMIT 20")  
        
        # Execute a simple query to fetch data from the 'faculty' table
        cursor.execute(select_query)

        # Fetch and print the result of the query
        rows = cursor.fetchall()
        
        for row in rows:
            sql_data.append(row)
            labels = ['ID', 'Name', 'Research Interest', 'University Name']
            data = pd.DataFrame(sql_data, columns=labels)
            data = data.to_dict('records')
            #print("Data fetched from the database:", data)

        return data
    
    except Error as error:
        print(f"Error: {error}")
    
    finally:
        # Close the cursor and connection
        if connection.is_connected():
            cursor.close()
            connection.close()
# Call the method to fetch research interests
# research_interest()

# Method to call a stored procedure 
def call_stored_procedure():
    try:
        # Establish a connection to the database
        connection = mysql.connector.connect(**database_config)
        cursor = connection.cursor()
        
        # Call the stored procedure
        cursor.callproc('researchInterestPublication')
        
        # Fetch and print the result of the stored procedure
        for result in cursor.stored_results():
            for row in result.fetchall():
                print(row)
    
    except Error as error:
        print(f"Error: {error}")
    
    finally:
        # Close the cursor and connection
        if connection.is_connected():
            cursor.close()
            connection.close()

# Call the method
# call_stored_procedure()

'''
Method to insert a new publication to the database using a transaction
Only commit and insert if the publication does not already exist
Rollback if the publication already exists or in case of an error
'''

# Sample data to insert that already exists in the database
'''
faculty_id = 27
id = 2696813
title = "Integrating programming by example and natural language programming"
venue = "AAAI'13 Proceedings of the Twenty-Seventh AAAI Conference on Artificial Intelligence"
year = 2013
num_citations = 32
'''

# Sample data to insert that does not exist in the database
faculty_id = 27
id = 1111111
title = "Planning as Temporal Reasoning"
venue = "Second International Conference on Principles of Knowledge Representation and Reasoning (KR)"
year = 1991
num_citations = 73

def insert_publication_transaction(faculty_id, id, title, venue, year, num_citations):
    try:
        # Establish a connection to the database
        connection = mysql.connector.connect(**database_config)
        cursor = connection.cursor()
        
        # Start a transaction
        connection.start_transaction()

        '''
        (this also deletes entries already in the database that's why it's commented out)
        # Delete the inserted publication
        # from faculty_publication table and publication table if it already exists
        cursor.execute("DELETE FROM faculty_publication WHERE publication_id = %s", (id,))
        cursor.execute("DELETE FROM publication WHERE id = %s", (id,))

        # Commit the deletion
        connection.commit()
        print(f"Publication '{title}' deleted successfully if it existed.")

        # Re-check if the publication already exists after deletion
        cursor.execute("SELECT * FROM publication WHERE title = '%s'" % title)
        result = cursor.fetchone()

        if result:
            print(f"Publication '{title}' already exists in the database after deletion.")
            # Rollback the transaction
            connection.rollback()
            return
        print(f"Inserting publication '{title}' into the database.")
        '''
        
        
        # Check if the publication already exists
        cursor.execute("SELECT * FROM publication WHERE title = '%s'" % title)
        result = cursor.fetchone()
        
        if result:
            print(f"Publication '{title}' already exists in the database.")
            # Rollback the transaction
            connection.rollback()
            return
        print(f"Inserting publication '{title}' into the database.")

        # If the publication does not exist, 
        # insert insert it into the publication table
        cursor.execute(
            "INSERT INTO publication (id, title, venue, year, num_citations) VALUES (%s, %s, %s, %s, %s)",
            (id, title, venue, year, num_citations)
        )
        
        # Check if the publication was inserted successfully
        cursor.execute("SELECT * FROM publication WHERE id = %s", (id,))
        result = cursor.fetchone()
        if not result:
            print(f"Failed to insert publication '{title}' into the database.")
            # Rollback the transaction
            connection.rollback()
            return
        print(f"Publication '{title}' inserted successfully into the database.")

        # If the publication was inserted successfully, proceed to insert into faculty_publication
        cursor.execute(
            "INSERT INTO faculty_publication (faculty_id, publication_id) VALUES (%s, %s)",
            (faculty_id, id)
        )

        # Check if the faculty_publication was inserted successfully
        cursor.execute("SELECT * FROM faculty_publication WHERE faculty_id = %s AND publication_id = %s", (faculty_id, id))
        result = cursor.fetchone()
        if not result:
            print(f"Failed to insert faculty_publication for faculty_id '{faculty_id}' and publication_id '{id}'.")
            # Rollback the transaction
            connection.rollback()
            return
        print(f"Faculty publication for faculty_id '{faculty_id}' and publication_id '{id}' inserted successfully.")
        
        # If everything is successful, commit the transaction
        connection.commit()
        print(f"Transaction committed successfully for publication '{title}'.")

    except Error as error:
        print(f"Error: {error}")
    
    finally:
        # Close the cursor and connection
        if connection.is_connected():
            cursor.close()
            connection.close()

# Call the function to insert a publication
# insert_publication_transaction(faculty_id, id, title, venue, year, num_citations)

'''
Method to update the publication title using a trigger and a transaction.
Create a new table called publication_updates before the trigger
to keep track of old and new titles during updates
Insert the old and new titles into the publication_updates table
after successfully updating the publication title
'''

'''
# Sample data to update
id = 2696813
title = "Integrating programming by example and natural language programming"
new_title = "Updated - Integrating programming by example and natural language programming"
'''

def update_publication_title(id, new_title):
    connection = None
    cursor = None

    try:
        # Connect to the database
        connection = mysql.connector.connect(**database_config)
        cursor = connection.cursor()

        # Create the publication_updates table if it doesn't exist
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS publication_updates (
                id INT AUTO_INCREMENT PRIMARY KEY,
                publication_id INT,
                old_title VARCHAR(255),
                new_title VARCHAR(255),
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Drop existing trigger to avoid duplication
        cursor.execute("DROP TRIGGER IF EXISTS before_publication_update")

        # Create a single statement trigger without BEGIN/END
        trigger_sql = """
            CREATE TRIGGER before_publication_update
            BEFORE UPDATE ON publication
            FOR EACH ROW
            INSERT INTO publication_updates (publication_id, old_title, new_title)
            SELECT OLD.id, OLD.title, NEW.title FROM DUAL
            WHERE OLD.title != NEW.title
        """
        cursor.execute(trigger_sql)

        # Check if the publication exists and get its current title
        cursor.execute("SELECT * FROM publication WHERE id = %s", (id,))
        row = cursor.fetchone()

        if not row:
            return f"Publication with ID '{id}' does not exist."

        # Update the title
        cursor.execute("UPDATE publication SET title = %s WHERE id = %s", (new_title, id))
        connection.commit()

        # Check if the update was successful
        old_title = row[1] # Assume title is the second column in the publication table
        return f"Successfully updated publication ID '{id}' from '{old_title}' to '{new_title}'."

    except Error as error:
        print(f"Error: {error}")
    
    finally:
        # Close the cursor and connection
        if connection.is_connected():
            cursor.close()
            connection.close()

'''
The KRC calculation is computationally intensive so we pre-compute 
the rankings for each keyword on startup.
We add the calculated krcs into a view and then load the data 
into a materialized view called computed_krcs_materialized

To aid faster lookups, we add an index on the 'keyword' field

This step should take 1-2 minutes
'''
def setup_database():
    try:
        connection = mysql.connector.connect(**database_config)
        cursor = connection.cursor()

        cursor.execute("DROP VIEW IF EXISTS computed_krcs;")

        #create the view which contains the results of the krc calculation
        cursor.execute('''
            CREATE view computed_krcs AS SELECT * FROM 
                (WITH prekrcs AS (SELECT publication_id, keyword_id, (score * num_citations) AS pre_krc FROM publication_keyword INNER join publication ON publication_keyword.publication_id = publication.ID WHERE num_citations > 0), 
                faculty_prekrcs AS (SELECT prekrcs.publication_id, keyword_id, pre_krc, faculty_id FROM prekrcs INNER JOIN faculty_publication ON faculty_publication.publication_Id = prekrcs.publication_Id), 
                faculty_krcs AS ( SELECT faculty_id, keyword_id, SUM(pre_krc) AS krc FROM faculty_prekrcs GROUP BY faculty_id, keyword_id), 
                named_krcs AS (SELECT name, keyword_id, krc FROM faculty_krcs INNER JOIN faculty ON faculty_krcs.faculty_id = faculty.id), 
                full_krcs AS (SELECT TRIM(named_krcs.name) AS faculty_name, keyword.name AS keyword, krc FROM named_krcs INNER JOIN keyword ON named_krcs.keyword_id = keyword.id) 
                SELECT * FROM full_krcs) 
                as krc_cte;
            ''')
        
        cursor.execute("DROP TABLE IF EXISTS computed_krcs_materialized;")

        # add the pre-computed results to a persistent table
        cursor.execute("CREATE TABLE computed_krcs_materialized AS SELECT * FROM computed_krcs;")

        # create the index on the keyword field
        cursor.execute("CREATE INDEX idx_keyword ON computed_krcs_materialized(keyword);")

    except Error as error:
        print(f"Error: {error}")

    finally:
        if connection.is_connected():
            cursor.close()
            connection.close()

'''
Find the top 10 professors associated with an input keyword

The ranking metric is krc on the professors' publications

The data is returned in a JSON compatible format for sending over REST
'''
def lookup_keyword_krc(keyword: str):
    try:
        # Establish a connection to the database
        connection = mysql.connector.connect(**database_config)
        cursor = connection.cursor()
        
        select_query = ('''SELECT faculty_name, krc FROM computed_krcs_materialized 
            WHERE keyword = '%s' ORDER BY krc DESC LIMIT 10;''' % keyword)
        # Execute a simple query to fetch data from the table
        cursor.execute(select_query)
        
        # Fetch the result of the query
        result = [{"faculty_name":row[0], "krc":round(row[1], 2)} for row in cursor.fetchall()]

    except Error as error:
        print(f"Error: {error}")
    
    finally:
        # Close the cursor and connection
        if connection.is_connected():
            cursor.close()
            connection.close()
            print("MySQL connection is closed\n")

    return result

'''
Given the name of a faculty member
this function finds the other faculty members with similar expertise

If the type is 'interests' we look at the faculty INTERESTED_IN keywords
and the data is retrieved from table faculty_keyword_matches

If the type if 'publications' we look for keywords associated with their paper
and the data is retrieved from table faculty_publication_matches
Note: This table only uses the first 3000 professors for a smaller table

In both cases, the ranking is in descending order of 
Intersection over Union, expressed as a percentage
'''
def find_similar_faculty_expertise(faculty_name: str, type: str):
    try:
        # Establish a connection to the database
        connection = mysql.connector.connect(**database_config)
        cursor = connection.cursor()

        table_name = ""

        if type == "interests":
            table_name = "faculty_keyword_matches"
        elif type == "publications":
            table_name = "faculty_publication_matches"
        else:
            return []
        
        select_query = ('''SELECT matched_faculty, score, shared FROM %s 
                        WHERE name = '%s' ORDER BY score DESC LIMIT 10;''' 
                        % (table_name, faculty_name))
        # Execute  query to fetch data
        cursor.execute(select_query)
        
        # Fetch the result of the query 
        # add br tags and limit the number of items for display
        result = [{"faculty_name":row[0], "score":row[1], "shared_keywords":"<br>".join((row[2].split(",")[:10]))} 
                  for row in cursor.fetchall()]

    except Error as error:
        print(f"Error: {error}")
    
    finally:
        # Close the cursor and connection
        if connection.is_connected():
            cursor.close()
            connection.close()
            print("MySQL connection is closed\n")

    return result

'''
Get an instance of a connection to the database for setup purposes
'''
def get_sql_connection():
    connection = mysql.connector.connect(**database_config)

    return connection