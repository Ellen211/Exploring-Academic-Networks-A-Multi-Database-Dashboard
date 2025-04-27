# Dashboard specification for the project
from dash import Dash, html, dash_table, dcc, callback, Output, Input, exceptions
import pandas as pd
import plotly.express as px
import requests
from json import loads
import multiprocessing

from mysql_utils import research_interest, lookup_url

# Call the methods from mysql_utils.py to fetch data from the database
research_interest_data = research_interest()
lookup_url_data = lookup_url()

click_counts = {
    'keyword-submit-button':0,
    'similarity-submit-button':0,
    'profile-submit-button':0
}
# Create a Dash application
app = Dash()

# App layout
app.layout = [
    html.Div(className='row', children='SQL Project',
             style={'textAlign': 'center', 'color': 'Purple', 'fontSize': 30}),

    html.Div(className='row', children='Enter website URL to look up faculty member',
             style={'textAlign': 'center', 'color': 'Blue', 'fontSize': 20}),
            html.Div(className='row', children=[
                dcc.Input(id='website-url-input', type='text', placeholder='Enter website URL',
                          style={'width': '50%', 'margin': '10px auto', 'display': 'block'}),
                html.Button('Submit', id='submit-button', n_clicks=0,
                            style={'display': 'block', 'margin': '10px auto'}),
                html.Div(id='url-output', style={'textAlign': 'center', 'marginTop': '10px'})
            ]),

    html.Div(className='row', children=[
        html.Div(className='three columns', children=[
            html.H3('Faculty Research Interests Visualization'),
            # Display the research interest data in a table
            dash_table.DataTable(id='raw_research_data_table',
                                 columns=[{'name': i, 'id': i} for i in research_interest_data[0].keys()],
                                 data=research_interest_data,
                                 page_size=10,
                                 style_header={'backgroundColor': 'lightgrey', 'fontWeight': 'bold'},
                                 style_cell={'textAlign': 'left', 'padding': '5px'},
                                 style_data={'whiteSpace': 'normal', 'height': 'auto'},
                                 style_cell_conditional=[
                                     {'if': {'column_id': 'id'},
                                      'textAlign': 'center'},
                                     {'if': {'column_id': 'name'},
                                      'textAlign': 'center'},
                                     {'if': {'column_id': 'research_interest'},
                                      'textAlign': 'center'},
                                     {'if': {'column_id': 'university_name'},
                                      'textAlign': 'center'}
                                 ],
                                 style_table={'overflowX': 'auto'}),
            html.P("This table displays the records from the faculty database, showing their ID, name, research interests, and university name.",
                   style={'fontSize': '14px', 'color': 'grey'}) 
        ]),
        html.Div(className='three columns', children=[
            html.H3('Graphical Representation of Research Interests'),
            # Placeholder for a graph, can be updated later
            dcc.Graph(id='histo-chart', figure={})
        ])
    ]),
    # a 3 column layout for keyword search, faculty similarity, and faculty profiles
    html.Div(children=[
        html.Div(children=[
            
                html.H3('Search for Topic Experts', style={'margin':'auto', 'text-align':'center'}),
                html.Div(children=[
                    dcc.Input(id='topic-keyword-input', type='text', placeholder='Enter Keyword',
                          style={'width': '50%'}),
                    html.Button('Submit', id='keyword-submit-button', n_clicks=0)
                ], style={
                'display': 'flex',
                'justifyContent': 'center',
                'alignItems': 'center',
                'marginTop': '10px',
                'marginBottom': '10px'
                }),
                # 3 tabs for the 3 methods: interests, num_ciatations, and krc
                html.Div(id='topic-wrapper', children=[
                dcc.Tabs(id = 'topic-pane', value = 'interests', children=[
                    dcc.Tab(label='Interests', value='interests'),
                    dcc.Tab(label='Citations', value='citations'),
                    dcc.Tab(label='KRC', value='krc')
                ])])
            ], 
            style={'width': '30%', 
                    'display': 'inline-block', 
                    'padding': '10px', 
                    #'border-color':'black', 
                    #'border-style':'solid',
                    'min-height':600,
                    'position':'absolute',
                    'top': 1300,
                    'left':'1%'}),
        html.Div(children=[
            
                html.H3('Find People with Similar Expertise', style={'margin':'auto', 'text-align':'center'}),
                html.Div(children=[
                    dcc.Input(id='similarity-name-input', type='text', placeholder='Enter Faculty Name',
                          style={'width': '50%'}),
                    html.Button('Submit', id='similarity-submit-button', n_clicks=0)
                ], style={
                'display': 'flex',
                'justifyContent': 'center',
                'alignItems': 'center',
                'marginTop': '10px',
                'marginBottom': '10px',
                }),
                # 3 tabs for different metrics: interest overlap, publication overlap, frequent coauthors
                html.Div(id='similarity-wrapper', children=[
                dcc.Tabs(id = 'similarity-pane', value = 'interests', children=[
                    dcc.Tab(label='Interests', value='interests'),
                    dcc.Tab(label='Publications', value='publications'),
                    dcc.Tab(label='Coauthors', value='coauthors')
                ])])
            ], 
            style={'width': '30%', 
                    'display': 'inline-block',
                    'padding': '10px', 
                    'border-color':'black', 
                    'border-style':'solid',
                    'min-height':600,
                    'position':'absolute',
                    'top': 1300,
                    'left':'34%'}),

        html.Div(children=[
                html.H3('Faculty Profile Lookup', style={'margin':'auto', 'text-align':'center'}),
                html.Div(children=[
                    dcc.Input(id='profile-name-input', type='text', placeholder='Enter Faculty Name',
                          style={'width': '50%'}),
                    html.Button('Submit', id='profile-submit-button', n_clicks=0)
                ], style={
                'display': 'flex',
                'justifyContent': 'center',
                'alignItems': 'center',
                'marginTop': '10px',
                'marginBottom': '10px'
                }),
                html.Div(id = 'profile-pane')
            ], 
            style={'width': '30%', 
                    'display': 'inline-block', 
                    'padding': '10px', 
                    'border-color':'black', 
                    'border-style':'solid',
                    'min-height':600,
                    'position':'absolute',
                    'top': 1300,
                    'left':'67%'}),
    ], style={'font-family':'Helvetica'})
]

# Add controls to build the interaction

# Check URL from the database and display the result
@callback(
    Output('url-output', 'children'),
    Input('submit-button', 'n_clicks'),
    Input('website-url-input', 'value')
)
def check_url(n_clicks, url):
    if n_clicks > 0:
        # Check if the URL exists in the database
        matching_records = [record for record in lookup_url_data if url in record]
        if matching_records:
            return f"Faculty member found: {matching_records[0]['name']} at {matching_records[0]['university_name']}"
        else:
            return "No matching faculty member found for the given URL."
    return ""

# Display research interests in a histogram
@callback(
    Output(component_id='histo-chart', component_property='figure'),
    Input(component_id='raw_research_data_table', component_property='data')
)
def update_graph(data):
    # Convert data to DataFrame for plotting
    df = pd.DataFrame(data)
    

    # Create a histogram using Plotly Express
    fig = px.histogram(df, x='research_interest', title='Research Interests Distribution',
                       labels={'research_interest': 'Research Interest'},
                       histfunc='count')
    return fig
    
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