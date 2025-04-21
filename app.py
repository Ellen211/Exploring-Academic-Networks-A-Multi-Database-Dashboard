# Dashboard specification for the project
from dash import Dash, html, dash_table, dcc, callback, Output, Input
import pandas as pd
import plotly.express as px

from mysql_utils import research_interest, lookup_url

# Call the methods from mysql_utils.py to fetch data from the database
research_interest_data = research_interest()
lookup_url_data = lookup_url()

# Create a Dash application
app = Dash()

# App layout
app.layout = [
    html.Div(className='row', children='SQL Project',
             style={'textAlign': 'center', 'color': 'Purple', 'fontSize': 30}),

    html.Div(className='row', children='Enter webisite URL to look up faculty member',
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
    ])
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
    
# Run the app
if __name__ == '__main__':
    app.run(debug=True)  