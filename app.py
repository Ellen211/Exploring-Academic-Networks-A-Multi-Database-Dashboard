# Dashboard specification for the project
from dash import Dash, html, dash_table, dcc, callback, Output, Input, exceptions, State
import pandas as pd
import plotly.express as px
import requests
from json import loads
import multiprocessing
import dash_bootstrap_components as dbc
import base64
from io import BytesIO
from wordcloud import WordCloud
import matplotlib.pyplot as plt

from mysql_utils import research_interest, get_faculty_with_same_research_interest, lookup_url, insert_publication_transaction, update_publication_title, get_univ_research_interests

# Call the methods from mysql_utils.py to fetch data from the database
research_interest_data = research_interest()

# Initialize a dictionary to keep track of button click counts
click_counts = {
    'keyword-submit-button':0,
    'similarity-submit-button':0,
    'profile-submit-button':0,
    'submit-button': 0
}

# Create a Dash application
app = Dash(__name__, external_stylesheets=[dbc.themes.BOOTSTRAP])

'''
# App layout
app.layout = html.Div([
    # Title
    html.Div(
        style={'display': 'flex', 'justifyContent': 'center', 'width': '100%'},
        children=html.Div(
            children='Navigating the Academic World: Matching your Interests with Faculty Expertise',
            style={'textAlign': 'center', 'color': 'darkblue', 'fontSize': 30}
        )
    ),

    html.Div(style={'display': 'flex', 'width': '100%'}, children=[
        # Left-side layout
        html.Div(style={
            'width': '30%',
            'padding': '10px',
            'verticalAlign': 'top'
        }, children=[

            # Word Cloud for Faculty Members with similar research interests
            html.Div([
                # change this to placeholder='Enter research interest (e.g., Natural language understanding)',
                # style={'width': '100%', 'marginBottom': '10px'}
                dcc.Input(id='research-input', type='text', value='Natural language understanding; Discourse; Knowledge representation'),
                html.Button("Generate Word Cloud", id="generate-wordcloud-button"),
                html.Br(),
                html.Img(id="wordcloud-output")
            ]),

            # Faculty Research Interests table
            html.H3('Faculty Research Interests Table'),
            dash_table.DataTable(
                id='raw_research_data_table',
                columns=[{'name': i, 'id': i} for i in research_interest_data[0].keys()],
                data=research_interest_data,
                page_size=10,
                style_header={'backgroundColor': 'lightgrey', 'fontWeight': 'bold'},
                style_cell={'textAlign': 'left', 'padding': '5px'},
                style_data={'whiteSpace': 'normal', 'height': 'auto'},
                style_cell_conditional=[
                    {'if': {'column_id': 'ID'}, 'textAlign': 'center'},
                    {'if': {'column_id': 'Name'}, 'textAlign': 'center'},
                    {'if': {'column_id': 'Research Interest'}, 'textAlign': 'center'},
                    {'if': {'column_id': 'University Name'}, 'textAlign': 'center'}
                ],
                style_table={'overflowX': 'auto'}
            ),
            html.P(
                "This table displays the records from the faculty table where the research interest is not empty, "
                "showing their ID, name, research interests, and university name.",
                style={'fontSize': '14px', 'color': 'grey'}
            )
        ]),

        # Right-side layout
        html.Div(style={
            'width': '70%',
            'padding': '10px',
            'verticalAlign': 'top'
        }, children=[

            # URL input section
            html.Div(children=[
                html.Div('Enter URL to look up faculty members',
                         style={'textAlign': 'center', 'color': 'black', 'fontSize': 20}),
                html.Div(children=[
                    dcc.Input(
                        id='website-url-input', type='text', placeholder='Enter website URL',
                        style={'width': '50%', 'margin': '10px auto', 'display': 'block'}
                    ),
                    html.Button('Submit', id='submit-button', n_clicks=0,
                                style={'display': 'block', 'margin': '10px auto'}),
                    dcc.Graph(id='result-graph')
                ])
            ]),

            # Insert and update publications section
            html.Div(style={'border': '1px solid black', 'padding': '10px', 'margin': '10px'}, children=[
                dbc.Container([
                    html.H2("Manage Faculty Publications"),
                    html.Br(),
                    dbc.Row([
                        dbc.Col([
                            html.H4("Insert New Publication"),
                            dbc.Input(id='faculty-id', placeholder='Faculty ID', type='number'),
                            dbc.Input(id='publication-id', placeholder='Publication ID', type='number'),
                            dbc.Input(id='title', placeholder='Title', type='text'),
                            dbc.Input(id='venue', placeholder='Venue', type='text'),
                            dbc.Input(id='year', placeholder='Year', type='number'),
                            dbc.Input(id='num-citations', placeholder='Number of Citations', type='number'),
                            html.Br(),
                            dbc.Button("Insert Publication", id='insert-button', color='primary'),
                            html.Div(id='insert-output', className='mt-2')
                        ], width=6),
                        dbc.Col([
                            html.H4("Update Existing Publication"),
                            dbc.Input(id='update-id', placeholder='Publication ID to Update', type='number'),
                            dbc.Input(id='new-title', placeholder='New Title', type='text'),
                            html.Br(),
                            dbc.Button("Update Publication", id='update-button', color='warning'),
                            html.Div(id='update-output', className='mt-2')
                        ], width=6)
                    ])
                ], fluid=True),
            ]),

            # Search sections
            html.Div(style={
                'display': 'flex',
                'justifyContent': 'space-between',
                'marginTop': '20px',
                'fontFamily': 'Helvetica'
            }, children=[
                html.Div(style={
                    'width': '32%', 'padding': '10px',
                    'border': '1px solid black', 'minHeight': 600
                }, children=[
                    html.H3('Search for Topic Experts', style={'textAlign': 'center'}),
                    html.Div(style={
                        'display': 'flex', 'justifyContent': 'center', 'alignItems': 'center',
                        'margin': '10px 0'
                    }, children=[
                        dcc.Input(id='topic-keyword-input', type='text', placeholder='Enter Keyword', style={'width': '50%'}),
                        html.Button('Submit', id='keyword-submit-button', n_clicks=0)
                    ]),
                    html.Div(id='topic-wrapper', children=[
                        dcc.Tabs(id='topic-pane', value='interests', children=[
                            dcc.Tab(label='Interests', value='interests'),
                            dcc.Tab(label='Citations', value='citations'),
                            dcc.Tab(label='KRC', value='krc')
                        ])
                    ])
                ]),

                html.Div(style={
                    'width': '32%', 'padding': '10px',
                    'border': '1px solid black', 'minHeight': 600
                }, children=[
                    html.H3('Find People with Similar Expertise', style={'textAlign': 'center'}),
                    html.Div(style={
                        'display': 'flex', 'justifyContent': 'center', 'alignItems': 'center',
                        'margin': '10px 0'
                    }, children=[
                        dcc.Input(id='similarity-name-input', type='text', placeholder='Enter Faculty Name', style={'width': '50%'}),
                        html.Button('Submit', id='similarity-submit-button', n_clicks=0)
                    ]),
                    html.Div(id='similarity-wrapper', children=[
                        dcc.Tabs(id='similarity-pane', value='interests', children=[
                            dcc.Tab(label='Interests', value='interests'),
                            dcc.Tab(label='Publications', value='publications'),
                            dcc.Tab(label='Coauthors', value='coauthors')
                        ])
                    ])
                ]),

                html.Div(style={
                    'width': '32%', 'padding': '10px',
                    'border': '1px solid black', 'minHeight': 600
                }, children=[
                    html.H3('Faculty Profile Lookup', style={'textAlign': 'center'}),
                    html.Div(style={
                        'display': 'flex', 'justifyContent': 'center', 'alignItems': 'center',
                        'margin': '10px 0'
                    }, children=[
                        dcc.Input(id='profile-name-input', type='text', placeholder='Enter Faculty Name', style={'width': '50%'}),
                        html.Button('Submit', id='profile-submit-button', n_clicks=0)
                    ]),
                    html.Div(id='profile-pane')
                ])
            ])
        ])
    ])
])
'''

# App Layout
app.layout = html.Div([
    # Title
    html.Div(
        children="Navigating the Academic World: Matching your Interests with Faculty Expertise",
        style={'textAlign': 'center', 'color': 'darkblue', 'fontSize': 30, 'marginBottom': '20px'}
    ),

    dbc.Container(fluid=True, children=[

        # Word Cloud + Faculty Table
        dbc.Row([
            dbc.Col(width=12, children=[
                html.H4("Generate Word Cloud for University Research Programs"),
                dcc.Input(
                    id='research-input',
                    type='text',
                    placeholder='Enter University Name (e.g., University of illinois at Urbana Champaign)',
                    style={'width': '100%', 'marginBottom': '10px'}
                ),
                html.Button("Generate Word Cloud", id="generate-wordcloud-button", style={'marginBottom': '10px'}),
                html.Img(id="wordcloud-output", style={'width': '70%', 'marginBottom': '30px', 'marginLeft': '15%', 'marginRight': '15%'}),

                html.H4('Faculty Research Interests Table'),
                dash_table.DataTable(
                    id='raw_research_data_table',
                    columns=[{'name': i, 'id': i} for i in research_interest_data[0].keys()],
                    data=research_interest_data,
                    page_size=10,
                    style_header={'backgroundColor': 'lightgrey', 'fontWeight': 'bold'},
                    style_cell={'textAlign': 'left', 'padding': '5px'},
                    style_data={'whiteSpace': 'normal', 'height': 'auto'},
                    style_cell_conditional=[
                        {'if': {'column_id': 'ID'}, 'textAlign': 'center'},
                        {'if': {'column_id': 'Name'}, 'textAlign': 'center'},
                        {'if': {'column_id': 'Research Interest'}, 'textAlign': 'center'},
                        {'if': {'column_id': 'University Name'}, 'textAlign': 'center'}
                    ],
                    style_table={'overflowX': 'auto'}
                ),
                html.P(
                    "This table displays the records from the faculty table where the research interest is not empty, "
                    "showing their ID, name, research interests, and university name.",
                    style={'fontSize': '14px', 'color': 'grey'}
                )
            ])
        ]),

        html.Hr(),

        # URL Input + Graph
        dbc.Row([
            dbc.Col(width=12, children=[
                html.H4("Enter URL to Look Up Faculty Members", style={'textAlign': 'center'}),
                dcc.Input(
                    id='website-url-input',
                    type='text',
                    placeholder='Enter website URL',
                    style={'width': '100%', 'marginBottom': '10px'}
                ),
                html.Button('Submit', id='submit-button', n_clicks=0, style={'marginBottom': '20px'}),
                dcc.Graph(id='result-graph')
            ])
        ]),

        html.Hr(),

        # Publication Management
        dbc.Row([
            dbc.Col(width=12, children=[
                html.Div(style={'border': '1px solid black', 'padding': '15px'}, children=[
                    html.H4("Manage Faculty Publications", style={'textAlign': 'center'}),
                    dbc.Row([
                        dbc.Col(md=6, children=[
                            html.H5("Insert New Publication"),
                            dbc.Input(id='faculty-id', placeholder='Faculty ID', type='number', style={'marginBottom': '10px'}),
                            dbc.Input(id='publication-id', placeholder='Publication ID', type='number', style={'marginBottom': '10px'}),
                            dbc.Input(id='title', placeholder='Title', type='text', style={'marginBottom': '10px'}),
                            dbc.Input(id='venue', placeholder='Venue', type='text', style={'marginBottom': '10px'}),
                            dbc.Input(id='year', placeholder='Year', type='number', style={'marginBottom': '10px'}),
                            dbc.Input(id='num-citations', placeholder='Number of Citations', type='number', style={'marginBottom': '10px'}),
                            dbc.Button("Insert Publication", id='insert-button', color='primary'),
                            html.Div(id='insert-output', className='mt-2')
                        ]),
                        dbc.Col(md=6, children=[
                            html.H5("Update Existing Publication"),
                            dbc.Input(id='update-id', placeholder='Publication ID to Update', type='number', style={'marginBottom': '10px'}),
                            dbc.Input(id='new-title', placeholder='New Title', type='text', style={'marginBottom': '10px'}),
                            dbc.Button("Update Publication", id='update-button', color='warning'),
                            html.Div(id='update-output', className='mt-2')
                        ])
                    ])
                ])
            ])
        ]),

        html.Hr(),

        # Three Search Sections: Topic Experts | Similar Expertise | Faculty Profile
        dbc.Row([
            dbc.Col(md=12, lg=4, children=[
                html.Div(style={'border': '1px solid black', 'padding': '10px', 'minHeight': '600px'}, children=[
                    html.H4('Search for Topic Experts', style={'textAlign': 'center'}),
                    dcc.Input(id='topic-keyword-input', type='text', placeholder='Enter Keyword', style={'width': '100%', 'marginBottom': '10px'}),
                    html.Button('Submit', id='keyword-submit-button', n_clicks=0, style={'width': '100%', 'marginBottom': '10px'}),
                    html.Div(id='topic-wrapper', children=[
                        dcc.Tabs(id='topic-pane', value='interests', children=[
                            dcc.Tab(label='Interests', value='interests'),
                            dcc.Tab(label='Citations', value='citations'),
                            dcc.Tab(label='KRC', value='krc')
                        ])
                    ])
                ])
            ]),
            dbc.Col(md=12, lg=4, children=[
                html.Div(style={'border': '1px solid black', 'padding': '10px', 'minHeight': '600px'}, children=[
                    html.H4('Find People with Similar Expertise', style={'textAlign': 'center'}),
                    dcc.Input(id='similarity-name-input', type='text', placeholder='Enter Faculty Name', style={'width': '100%', 'marginBottom': '10px'}),
                    html.Button('Submit', id='similarity-submit-button', n_clicks=0, style={'width': '100%', 'marginBottom': '10px'}),
                    html.Div(id='similarity-wrapper', children=[
                        dcc.Tabs(id='similarity-pane', value='interests', children=[
                            dcc.Tab(label='Interests', value='interests'),
                            dcc.Tab(label='Publications', value='publications'),
                            dcc.Tab(label='Coauthors', value='coauthors')
                        ])
                    ])
                ])
            ]),
            dbc.Col(md=12, lg=4, children=[
                html.Div(style={'border': '1px solid black', 'padding': '10px', 'minHeight': '600px'}, children=[
                    html.H4('Faculty Profile Lookup', style={'textAlign': 'center'}),
                    dcc.Input(id='profile-name-input', type='text', placeholder='Enter Faculty Name', style={'width': '100%', 'marginBottom': '10px'}),
                    html.Button('Submit', id='profile-submit-button', n_clicks=0, style={'width': '100%', 'marginBottom': '10px'}),
                    html.Div(id='profile-pane')
                ])
            ])
        ])
    ])
])


# Add controls to build the interaction

# Word Cloud for similar research interests
@app.callback(
    Output("wordcloud-output", "src"),
    Input("generate-wordcloud-button", "n_clicks"),
    State("research-input", "value")
)
def generate_wordcloud(n_clicks, research_int):
    if not n_clicks or not research_int:
        return None

    # Get matching faculty
    research_data = get_univ_research_interests(research_int)

    if not research_data:
        return None

    # Combine names and university for frequency-like input
    text_blob = ", ".join([f['research_interest'] for f in research_data])

    # Generate word cloud image
    wordcloud = WordCloud(width=800, height=400, background_color='white').generate(text_blob)

    # Convert to image bytes
    img_buffer = BytesIO()
    wordcloud.to_image().save(img_buffer, format='PNG')
    img_base64 = base64.b64encode(img_buffer.getvalue()).decode()

    return f"data:image/png;base64,{img_base64}"

# Check URL from the database and display the result
@callback(
    Output('result-graph', 'figure'),
    Input('submit-button', 'n_clicks'),
    State('website-url-input', 'value')
)
def check_url_graph(n_clicks, url):
    if n_clicks and url:
        matches = lookup_url(url)
        if matches:
            # Sort matches by score
            matches = sorted(matches, key=lambda x: x['score'], reverse=True)

            # Add gold/lightblue color per match
            for index, match in enumerate(matches):
                if index == 0:
                    match['color'] = 'gold'
                    match['name'] = f"⭐ {match['name']}"  # add star to the top match
                else:
                    match['color'] = 'lightblue' # add light blue to other matches

            # Limit to top 3 matches
            # Hovering on the bars will show faculty name, university name, and the scorre
            fig = px.bar(
                matches,
                x='name',
                y='score',
                color='color', 
                color_discrete_map={
                    'gold': 'gold',
                    'lightblue': 'lightblue'
                },
                title="Top 3 Faculty Matches",
                labels={'score': 'Match Score', 'name': 'Faculty Name'},
                text_auto='.2s',
                hover_data={
                    'name': True,
                    'university_name': True,
                    'score': True
                }
            )

            # Customize the layout and appearance of the bar chart
            fig.update_traces(
                texttemplate='%{y}',
                textposition='outside',
                hovertemplate="<b>%{x}</b><br>University: %{customdata[0]}<br>Score: %{y}<extra></extra>",
                marker_line_color='black',
                marker_line_width=1
            )

            # Set the y-axis range and other layout properties
            fig.update_layout(
                yaxis_range=[0, 12],
                uniformtext_minsize=8,
                uniformtext_mode='hide',
                plot_bgcolor='white',
                paper_bgcolor='white',
                xaxis_title="Faculty Member",
                yaxis_title="Match Score",
                bargap=0.5,
                showlegend=False # Hide legend since we are using colors for styling only
            )

            return fig
        
    # If no input or no matches, return an empty figure
    return px.bar(title="No matches found.")

# Insert a publication in the database
@app.callback(
    Output('insert-output', 'children'),
    Input('insert-button', 'n_clicks'),
    State('faculty-id', 'value'),
    State('publication-id', 'value'),
    State('title', 'value'),
    State('venue', 'value'),
    State('year', 'value'),
    State('num-citations', 'value')
)

def insert_publication_callback(n_clicks, faculty_id, pub_id, title, venue, year, num_citations):
    if n_clicks:
        if not all([faculty_id, pub_id, title, venue, year, num_citations]):
            return "Please fill out all fields before submitting."

        insert_result = insert_publication_transaction(faculty_id, pub_id, title, venue, year, num_citations)
        return insert_result
    return ""
   

# Update a publication in the database
@app.callback(
    Output('update-output', 'children'),
    Input('update-button', 'n_clicks'),
    State('update-id', 'value'),
    State('new-title', 'value')
)
def update_title_callback(n_clicks, publication_id, new_title):
    if n_clicks:
        if not publication_id or not new_title: # Check if both fields are provided
            return "Please provide both a publication ID and a new title."

        result = update_publication_title(publication_id, new_title)
        return result  # This already returns a formatted message
    return ""

# For the facult profile section
@callback(
    Output(component_id='profile-pane', component_property='children'),
    Input(component_id='profile-submit-button', component_property='n_clicks'),
    Input(component_id='profile-name-input', component_property='value')
)
def update_profile(n_clicks, faculty_name):
    
    #track clicks - only update if submit is clicked
    if n_clicks == click_counts['profile-submit-button']:
        raise exceptions.PreventUpdate()
    
    click_counts['profile-submit-button'] = n_clicks

    if n_clicks < 1:
        return None

    #make the request to the api
    resp = requests.get("http://localhost:8000/profile", {"faculty_name":faculty_name})

    if resp.status_code != 200:
        return None
    
    data = loads(resp.content)['result']

    ret_div = []

    imgsrc = data['photoUrl']
    
    # show an image of the prof   
    if imgsrc is not None:
        ret_div.append(html.Img(src=imgsrc, style={'height': 150, 'display':'block', 'margin':'auto'}))
    
    #process all other fields
    id = data['id']
    if id is not None:
        ret_div.append(html.Div(children=[
            html.Span(children='ID: ', style={'font-weight':'bold'}),
            html.Span(children=str(id))
        ]))
    
    name = data['name']
    if name is not None:
        ret_div.append(html.Div(children=[
            html.Span(children='Name: ', style={'font-weight':'bold'}),
            html.Span(children=name)
        ]))

    position = data['position']
    if position is not None:
        ret_div.append(html.Div(children=[
            html.Span(children='Position: ', style={'font-weight':'bold'}),
            html.Span(children=position)
        ]))

    affiliation = data['affiliation']
    if affiliation is not None:

        univ = affiliation['name']
        univurl = affiliation['photoUrl']

        ret_div.append(html.Div(children=[
            html.Div(children="Teaches at:", style={'font-weight':'bold'}),
            html.Img(src=univurl, style={'height': 50, 'display':'block', 'margin':'auto', 'margin-bottom':'5px'}),
            html.Div(children=univ, style={'text-align':'center', 'margin-bottom':'5px'})
        ]))

    keywords = data['keywords']
    if keywords is not None:
        sorted_kws = sorted(keywords, key = lambda item: item['score'], reverse=True)[:10]

        ret_div.append(html.Div(children=[
            html.Span(children='Top Keywords: ', style={'font-weight':'bold'}),
            html.Span(children=(", ".join([k['name'] for k in sorted_kws]))), 
                                
        ], style ={'margin-bottom':'5px'}))

    pubs = data['publications']
    if pubs is not None:
        ret_div.append(html.Div(children=[
            html.Span(children='Selected Publications: ', style={'font-weight':'bold'}),
            html.Span(children=(", ".join([str(p) for p in pubs][:10])))
        ]))

    return ret_div

# for the keyword search pane
@callback(
    Output(component_id='topic-wrapper', component_property='children'),
    Input(component_id = 'topic-keyword-input', component_property='value'),
    Input(component_id='keyword-submit-button', component_property='n_clicks'),
    Input(component_id ='topic-pane', component_property='value')
)
def update_topic_graphs(keyword, n_clicks, active_tab):


    if n_clicks == click_counts['keyword-submit-button']:
        raise exceptions.PreventUpdate()
    click_counts['keyword-submit-button'] = n_clicks

    if n_clicks < 1:
        return None
    
    if active_tab is None:
        active_tab = 'interests'

    # make 3 concurrent requests to populate the 3 tabs
    with multiprocessing.Pool(processes=3) as pool:
        result_figures = pool.starmap(generate_fig, [("http://localhost:8000/keyword_faculty", 
                       {"keyword":keyword, "method":'interests'}, 
                       'score',
                       'Interests',
                       keyword), 
                       ("http://localhost:8000/keyword_faculty", 
                       {"keyword":keyword, "method":'citations'}, 
                       'num_citations',
                       'Citations',
                       keyword), 
                       ("http://localhost:8000/keyword_faculty", 
                       {"keyword":keyword, "method":'krc'},
                       'krc', 
                       'KRC',
                       keyword)])


    ret_tabs = []

    for rf in result_figures:
        if rf is not None:
            ret_tabs.append(rf)
    #generate the pane
    ret_div = dcc.Tabs(id = 'topic-pane', value = active_tab, children=ret_tabs)

    return ret_div

@callback(
    Output(component_id='similarity-wrapper', component_property='children'),
    Input(component_id = 'similarity-name-input', component_property='value'),
    Input(component_id='similarity-submit-button', component_property='n_clicks'),
    Input(component_id ='similarity-pane', component_property='value')
)
def update_similarity_graphs(faculty_name, n_clicks, active_tab):


    if n_clicks == click_counts['similarity-submit-button']:
        raise exceptions.PreventUpdate()
    click_counts['similarity-submit-button'] = n_clicks

    if n_clicks < 1:
        return None
    
    if active_tab is None:
        active_tab = 'interests'

    # make 3 concurrent requests for the 3 tabs
    with multiprocessing.Pool(processes=3) as pool:
        result_figures = pool.starmap(generate_fig, [("http://localhost:8000/similar_faculty", 
                       {"faculty_name":faculty_name, "method":'interests'}, 
                       'score',
                       'Interests',
                       faculty_name,
                       True), 
                       ("http://localhost:8000/similar_faculty", 
                       {"faculty_name":faculty_name, "method":'publications'}, 
                       'score',
                       'Publications',
                       faculty_name,
                       True), 
                       ("http://localhost:8000/faculty_coauthors", 
                       {"faculty_name":faculty_name, "method":'coauthors'},
                       'num_papers', 
                       'Coauthors',
                       faculty_name)])


    ret_tabs = []

    for rf in result_figures:
        if rf is not None:
            ret_tabs.append(rf)

    ret_div = dcc.Tabs(id = 'similarity-pane', value = active_tab, children=ret_tabs)

    return ret_div

# makes an API call and generates a bar graph from the result
def generate_fig(url, args, score_name, tab_title, title_item, do_hover = False):

    #make the request
    resp = requests.get(url, args)

    if resp.status_code != 200:
        return None
    
    data = loads(resp.content)['result'][::-1]

    if data is None or len(data) < 1:
        return None
    
    # for the purpose of customizing tne hover functionality
    all_cols = ['faculty_name', score_name]

    if do_hover:
        all_cols.append('shared_keywords')

    # create the basic chart
    fig = px.bar(data, x=score_name, y = 'faculty_name', orientation='h', text=score_name,
                 title="Top matches for "+title_item, custom_data=all_cols)
    
    #tune the look and feel
    fig.update_layout(xaxis_showgrid=False, yaxis_showgrid=False, 
                      xaxis_title=None, yaxis_title=None,
                      plot_bgcolor='rgba(0, 0, 0, 0)', paper_bgcolor='rgba(0, 0, 0, 0)',
                      margin_pad = 10, title_x = 0.5,
                      hoverlabel = dict(bgcolor='white'))
    
    fig.update_xaxes(showline=False, showticklabels=False)

    # for the faculty similarity graphs, display the shared keywords on hover
    if do_hover:
        fig.update_traces(hovertemplate="<b>Shared Keywords:</b><br>%{customdata[2]}")
    else:
        fig.update_traces(hovertemplate=None, hoverinfo='skip')

    return dcc.Tab(label=tab_title, value=args['method'], children=[
                            dcc.Graph(figure=fig) 
                        ])


# Run the app
if __name__ == '__main__':
    app.run(debug=True)  