# This file contains utility methods for MySQL operations.
import mysql.connector
from mysql.connector import Error 
from config import database_config  

# Connect to the MySQL database
def connect_to_database():
    try:
        connection = mysql.connector.connect(**database_config)
        if connection.is_connected():
            print("Connected to MySQL database successfully\n")
            return connection
    except Error as error:
        print(f"Error: {error}")
        return None
    
# database_connection = connect_to_database()

# Return a simple query to fetch data from the 'faculty' table
def fetch_faculty_data():
    try:
        # Establish a connection to the database
        connection = mysql.connector.connect(**database_config)
        cursor = connection.cursor()
        
        # Execute a simple query to fetch data from the 'faculty' table
        cursor.execute("SELECT * FROM faculty LIMIT 1")
        
        # Fetch and print the result of the query
        for row in cursor.fetchall():
            print(row)
    
    except Error as error:
        print(f"Error: {error}")
    
    finally:
        # Close the cursor and connection
        if connection.is_connected():
            cursor.close()
            connection.close()
            print("MySQL connection is closed\n")

# Call the function to fetch faculty data
# fetch_faculty_data()  

# Look up a faculty member's research interest given their faculty name and a link
def lookup_research_interest():
    try:
        # Establish a connection to the database
        connection = mysql.connector.connect(**database_config)
        cursor = connection.cursor()
        
        # Execute a simple query to fetch data from the 'faculty' table
        cursor.execute("SELECT id, name, research_interest FROM faculty WHERE photo_url = https://www.cs.rochester.edu/u/www/u/james/home_files/image004.gif")
        
        # Fetch and print the result of the query
        for row in cursor.fetchall():
            print(row)
    
    except Error as error:
        print(f"Error: {error}")
    
    finally:
        # Close the cursor and connection
        if connection.is_connected():
            cursor.close()
            connection.close()
            print("MySQL connection is closed\n")

# Call the function to fetch faculty data
# lookup_research_interest()

# Method to insert new publication to the database using a transaction
# Only commit and insert if the publication does not already exist
# otherwise rollback if the publication already exists or in case of error
def insert_publication_transaction(id, title, venue, year, num_citations):
    try:
        # Establish a connection to the database
        connection = mysql.connector.connect(**database_config)
        cursor = connection.cursor()
        
        # Start a transaction
        connection.start_transaction()
        
        # Check if the publication already exists
        cursor.execute("SELECT * FROM publications WHERE title = %s", (title,))
        result = cursor.fetchone()
        
        if result:
            print(f"Publication '{title}' already exists in the database.")
            # Rollback the transaction
            connection.rollback()
            return
        
        # Insert the new publication
        cursor.execute(
            "INSERT INTO publication (id, title, venue, year, num_citations) VALUES (%s, %s, %s, %s, %s)",
            (id, title, venue, year, num_citations)
        )
        
        # Commit the transaction
        connection.commit()
        print(f"Publication '{title}' inserted successfully.")
    
    except Error as error:
        print(f"Error: {error}")
        # Rollback the transaction in case of error
        if connection.is_connected():
            connection.rollback()
    
    finally:
        # Close the cursor and connection
        if connection.is_connected():
            cursor.close()
            connection.close()
            print("MySQL connection is closed\n")

# Call the function to insert a publication
# insert_publication_transaction(1, "Sample Title", "Sample Venue", 2023, 10)

# Method to update publcation title given the publication ID using a trigger and a transaction
# Only commit and update if the publication already exists
# otherwise rollback if the publication does not exist or in case of error
def update_publication_trigger(id, new_title):
    try:
        # Establish a connection to the database
        connection = mysql.connector.connect(**database_config)
        cursor = connection.cursor()
        
        # Start a transaction
        connection.start_transaction()

        # Create a trigger to update the publication title
        # Create the trigger
        trigger_name = update_publication_trigger

        trigger_query = f'''CREATE TRIGGER {trigger_name}
        BEFORE UPDATE ON publication
        FOR EACH ROW
            IF ... #publication exists
                SET NEW.title = 
            END IF
        END'''
        
        # Check if the publication already exists
        cursor.execute("SELECT * FROM publication WHERE id = %s", (id,))
        result = cursor.fetchone()
        
        if not result:
            print(f"Publication with ID '{id}' does not exist in the database.")
            # Rollback the transaction
            connection.rollback()
            return
        
        # Update the publication title
        cursor.execute(
            "UPDATE publication SET title = %s WHERE id = %s",
            (new_title, id)
        )
        
        # Commit the transaction
        connection.commit()
        print(f"Publication with ID '{id}' updated successfully.")
    
    except Error as error:
        print(f"Error: {error}")
        # Rollback the transaction in case of error
        if connection.is_connected():
            connection.rollback()
    
    finally:
        # Close the cursor and connection
        if connection.is_connected():
            cursor.close()
            connection.close()
            print("MySQL connection is closed\n")

# Call the function to update a publication
# update_publication_trigger(1, "Updated Title")