Akhilesh Khambekar and Ellen Siro 


Title: Exploring Academic Networks: A Multi-Database Dashboard for Faculty Expertise, Publications, and Collaboration Insights

Purpose: 
        - Application scenario:
          The application explores and analyzes academic data including faculty profiles, research interests, topic expertise, and institutional affiliations.

        - Target users:
          Target users are students looking for faculty mentorship, academic researchers looking for collaborators, and administrators or analysts interested in university research trends and performance.

        - Objectives:
            1. Match user research interests with faculty expertise.
            2. Explore faculty publication records and citations.
            3. Identify collaboration patterns through co-authorship and research similarity.
            4. Provide a centralized interface to access and manage academic data from multiple data sources.

Demo: Give the link to your video demo. Read the video demo section below to understand what contents are expected in your demo.

Installation: 
             - Install the required dependencies like mysql.connector, plotly, pandas, and dash. They are all listed at the top of the Python files.
             - Input login credentials and connection details in the config.py file.

Usage: How to use the application:
        1. Research Matching: Input university names to find matching research interests using a word cloud and a research table.
        2. Faculty Lookup: Enter URLs to find faculty data from university pages. Other than finding faculty data, the function also scores the results based on how well they match the entered URLs and returns the top 3 results from the database.
        3. Manage Publications: Insert or update publication data for faculty members.
        4. Expert Search: Search by keywords to find experts and explore tabs for interests, citations, or knowledge representation centers.
        5. Similarity Search: Find faculty with similar expertise based on publications, interests, or coauthors.
        6. Profile Lookup: Retrieve a faculty member's detailed academic profile.

Design: Design of the application
        - The application uses a single-page dashboard layout built with Plotly Dash. It includes the following major components:
            - Header/Title section
            - Left Panel: Handles word cloud generation and displays faculty data.
            - Main Dashboard Panel:
                - Faculty URL-based search
                - Publication management forms
                - Three-column layout for:
                    - Keyword-based expert search
                    - Similarity search
                    - Faculty profile lookup
        - Overall Architecture and Components:
            - Frontend: Dash components (html, dcc, dash_table, and dash_bootstrap_components), plotly, requests, json, multi-processing, base64, io, wordcloud
            - Backend:
                - MySQL: Stores structured data (faculty, universities, publications).
                - MongoDB: Likely used for flexible documents like publication metadata or scraped web content.
                - Neo4j: Powers graph-based queries such as co-author networks or similarity calculations.


Implementation: How the application is implemented
                - The application is implemented using the following stack:
                    - Dash: For the frontend dashboard, layout, and interactive components.
                    - Dash Bootstrap Components (dbc): For styled layouts and form management.
                    - MySQL: For storing normalized academic data such as faculty, universities, and publications. 
                    - Neo4j: For storing and querying graph data like faculty collaboration networks.
                    - MongoDB: For storing unstructured or semi-structured data like scraped profile content.
                    - Other frameworks/tools/libraries used to realize the dashboard and functionalities:
                        - wordcloud and matplotlib for word cloud generation.
                        - pandas for data handling and table manipulation.
                        - plotly to create the graphs.
                        - urllib.parse to parse URLs from user input.
                        - rapidfuzz to allow for typos and variations in the URL
                        - networkx or direct Cypher queries (implied) for graph analysis.

Database Techniques: Database techniques that have been implemented and how they are implemented
                        1. Indexing - 
                        2. View - 
                        3. REST API - 
                        4. Trigger - used in the title publication update function (update_publication_title in mysql_utils.py). The trigger is created before the update. In this function, a new SQL table called publication_updates is also created to keep track of all the updates made to the database.
                        5. Transaction - used in the publication insertion function (insert_publication_transaction in mysql_utils.py). Transaction is commited (publication insertion is successful) if the publication does not already exist in the database and if the users enters all the required information; otherwise the transaction is rolled back (publication insertion is unsuccessful).


Extra-Credit Capabilities: What extra-credit capabilities have you developed if any? 

Contributions: Team members' contributions in terms of tasks done and time spent
              - Akhilesh:

              - Ellen:
                - mysql_utils.py - spent about 21 hours
                    - Worked on the following methods:
                        - normalize_url_for_db
                        - lookup_url
                        - research_interest
                        - insert_publication_transaction
                        - update_publication_title
                - app.py - spent about 16 hours 
                    - Worked on:
                        - Initial word cloud widget
                        - Faculty Research Interests widget
                        - Enter URL to Look up Faculty Members widget
                        - Insert New Publication widget
                        - Update Existing Publication widget
                        - Layout and formatting the dashboard with bootstrap components