**Akhilesh Khambekar** and **Ellen Siro** 

  
### Exploring Academic Networks: A Multi-Database Dashboard for Faculty Expertise, Publications, Research, and Collaboration Insights

### Purpose:
#### Application scenario:
The application analyzes academic data, including faculty profiles, research interests, topic expertise, and institutional affiliations.

#### Target users:
Target users are students looking for faculty mentorship, graduate students choosing programs, academic researchers looking for collaborators or additional expertise on a topic, and administrators or analysts interested in university research trends and performance.

#### Objectives:
1. Match user research interests with faculty expertise.
2. Explore faculty publication records and citations.
3. Identify collaboration patterns through co-authorship and research similarity.
4. Provide a centralized interface to access and manage academic data from multiple data sources.

### Demo Link: 
https://drive.google.com/file/d/1_enAHyYVkgv6nQAxuwhWVS4OI0cVzdUO/view?usp=drive_link

### Installation:
1. Install the required dependencies like mysql.connector, plotly, pandas, and dash. They are all listed at the top of the Python files. All dependencies can be installed from `requirements.txt` using the command `pip install -r /path/to/requirements.txt`
2. Input login credentials and connection details in the `config.py` file.

### Usage: 
#### Application Startup
1. Run the server with `fastapi run server.py`
2. Add the server URL to the `backend_url` field of `config.py`
3. Start the frontend by running `app.py`
4. Navigate to the URL in the output of running `app.py`

#### How to use the application:  
1. Research Matching: Input university names to find matching research interests using a word cloud and a research table. Topics that are most researched at a university appear more prominent in the word cloud
2. Faculty Lookup: Enter URLs to find faculty data from university pages. Besides finding faculty data, the function also scores the results based on how well they match the entered URLs and returns the top 3 results from the database. This input uses a fuzzy search algorithm to match similar but not exact queries
3. Manage Publications: Insert or update publication data for faculty members.
4. Expert Search: Search by keywords to find topic experts and explore tabs for interests, citations, or knowledge representation centers.
5. Similarity Search: Find faculty with similar expertise based on publications, interests, or coauthors.
6. Profile Lookup: Retrieve a faculty member's detailed academic profile. Find contact information, keywords, and publications.

### Design: 
* The application uses a single-page dashboard layout built with Plotly Dash. It includes the following major components:
  * Header/Title section
  * Word Cloud Panel: Handles word cloud generation and displays faculty data. This widget takes the name of a University as input, and generates the word cloud based on the research of all professors at that university.
  * Faculty Research Table: Allows users to see each professor's research individually and more closely.
  * Faculty URL-based search: To find out more about a particular professor, users can easily locate the personal websites of professors. This widget uses a fuzzy search algorithm to get the best matches for the queried professors.
  * Publication insert Widget: Adds new publications to the database in a secure and consistent manner.
  * Publication Update Widget: Allows users to amend the data by updating the titles for papers in the database.
  * Three-column layout for:
    * Keyword-based expert search: Find the top experts for a topic by entering a keyword. Rank the results by interest score, total number of citations, or a weighted metric based on scores and citations.
    * Similarity search: If you know the area of expertise of a professor, and want to find out more, you can find others who have the most experience in a similar domain. Rank the results by overlapping interests, similar topic publications, and number of co-authored publications.
    * Faculty profile lookup: Get the important information about a professor at a glance - contact information, research interests and publications.
* Overall Architecture and Components:
  * Frontend: Dash components (html, dcc, dash_table, and dash_bootstrap_components), plotly, requests, json, multi-processing, base64, io, wordcloud
  * Backend:
    * MySQL: Stores structured data (faculty, universities, publications).
    * MongoDB: Likely used for flexible documents like publication metadata or scraped web content.
    * Neo4j: Powers graph-based queries such as co-author networks or similarity calculations.
    * FastAPI: to provide a REST interface to Neo4J and MongoDB.


### Implementation:  
* The application is implemented using the following stack:
  * Dash: For the frontend dashboard, layout, and interactive components.
  * Dash Bootstrap Components (dbc): For styled layouts and form management.
  * MySQL: For storing normalized academic data such as faculty, universities, and publications. Libraries used: mysql_connector_python, sqlalchemy
  * Neo4j: For storing and querying graph data like faculty collaboration networks. Library used: neo4j
  * MongoDB: For storing unstructured or semi-structured data like scraped profile content. Library used: pymongo
  * FastAPI: Handles REST API requests to the backend to query MongoDB, Neo4J and MySQL.
  * Other frameworks/tools/libraries used to realize the dashboard and functionalities:
    * wordcloud and matplotlib for word cloud generation.
    * pandas for data handling and table manipulation.
    * plotly to create the graphs.
    * urllib.parse to parse URLs from user input.
    * rapidfuzz to allow for typos and variations in the URL
    * networkx or direct Cypher queries (implied) for graph analysis.

### Database Techniques:
Database techniques that have been implemented and how they are implemented
1. Indexing - Used in MySQL on the keyword field to efficiently retrieve the Keyword relevant Citation Value as we frequently make requests by keyword from table `computed_krcs_materialized`. For the similar faculty tables, both keyword and publication similarity (tables `faculty_keyword_matches` and `faculty_publication_matches` ), we use an index on the faculty name field to quickly retrieve data from a table with over 8 million items. We also use an index on the faculty name field in MongoDB to retrieve profile information of a professor based on name.
2. View - On database setup, we use a view to calculate keyword relevant citations for the various keywords in the database. This is done to pre-compute the values, and then we materialize the view into the table `computed_krcs_materialized`
3. REST API - We use the FastAPI Framework to create 4 endpoints: `/profile` to query MongoDB to get the profile information about a professor by name, `/keyword_faculty` to get the top ranked faculty for that keyword. We can specify 3 ranking criteria, which are Interest Keyword Score, Total number of citations, and Keyword-Relevant Citations, `/faculty_coauthors` to find the authors that a faculty member has most often colllaborated with on a publication, `/similar_faculty` to find pairs of faculty with the most similar sets of expertise, with the criterion being Intersection Over Union on either the Interests and Published Keyword Sets.
4. Trigger - used in the title publication update function (update_publication_title in mysql_utils.py). The trigger is created before the update. In this function, a new SQL table called publication_updates is also created to keep track of all the updates made to the database.
5. Transaction - used in the publication insertion function (insert_publication_transaction in mysql_utils.py). Transaction is commited (publication insertion is successful) if the publication does not already exist in the database and if the users enters all the required information; otherwise the transaction is rolled back (publication insertion is unsuccessful).

### Contributions:
* Team members' contributions in terms of tasks done and time spent
  * Akhilesh:
    * mongodb_utils.py - Spent about 4 hours
        * Worked on the following methods:
          * get_db
          * setup_database
          * mongo_find
          * get_faculty_profile
          * mongo_aggregate
          * Other debugging utils
    * neo4j_utils.py - SOent about 6 hours
      * Worked on the following methods:
          * get_neo4j_db
          * jsonify_neo4j_result
          * execute_query
          * faculty_keyword_lookup_stated_interests
          * faculty_keyword_lookup_citations
          * lookup_faculty_coauthors
          * get_faculty_aggregated_keywords
          * get_faculty_publication_aggregated_keywords
          * Other debugging utils
    * mysql_utils.py - Spent About 4 hours
      * Worked on the following methods:
        * get_univ_research_interests
        * setup_database
        * lookup_keyword_krc
        * find_similar_faculty_expertise
    * database_setup.py - Spent about 4 hours
      * Worked on the following methods:
        * setup_all_databases
        * setup_faculty_interest_overlaps
    * server.py - Spent about 8 hours
      * Worked on the following methods:
        * get_profile
        * get_faculty_by_keyword
        * get_coauthors
        * get_similar_faculty
    * app.py - Spent about 11 hours
      * Worked on:
        * Adding the topic expertise widget, similar faculty widget, and faculty profile widget
        * update_profile, update_topic_graphs, update_similarity_graphs, generate_fig
  * Ellen:
    * mysql_utils.py - spent about 21 hours
      * Worked on the following methods:
        * normalize_url_for_db
        * lookup_url
        * research_interest
        * insert_publication_transaction
        * update_publication_title
    * app.py - spent about 16 hours 
      * Worked on:
        * Initial word cloud widget
        * Faculty Research Interests widget
        * Enter URL to Look up Faculty Members widget
        * Insert New Publication widget
        * Update Existing Publication widget
        * Layout and formatting the dashboard with bootstrap components
    * config.py
    * Links to Faculty's Websites
