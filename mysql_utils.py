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
fetch_faculty_data()  