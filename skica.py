import pandas as pd
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots


df = pd.read_csv('nba.csv')
df['Season_type'] = df['Season_type'].str.replace('Regular%20Season', 'Regular Season')
df.fillna(0, inplace=True)
df = df[((df['Season_type'] == 'Regular Season') & (df['GP'] >= 20)) | 
        ((df['Season_type'] == 'Playoffs') & (df['GP'] >= 5))]

df['PTS_pg'] = df['PTS'] / df['GP']
df['AST_pg'] = df['AST'] / df['GP']
df['REB_pg'] = df['REB'] / df['GP']
df['STL_pg'] = df['STL'] / df['GP']
df['BLK_pg'] = df['BLK'] / df['GP']
df['MIN_pg'] = df['MIN'] / df['GP']

df['Base_Impact'] = (df['PTS_pg'] * 1.0) + (df['AST_pg'] * 1.5) + (df['REB_pg'] * 1.2) + (df['STL_pg'] * 2.0) + (df['BLK_pg'] * 2.0)
df['Impact_Score'] = np.where(df['Season_type'] == 'Playoffs', df['Base_Impact'] * 1.2, df['Base_Impact'])
df['Godina'] = df['year'].str[:4].astype(int)

# Priprema za Graf 1 (Trend top 5 igrača)
top_5_names = df.groupby('PLAYER')['Impact_Score'].mean().sort_values(ascending=False).head(5).index.tolist()
df_top5 = df[df['PLAYER'].isin(top_5_names)]
df_trend = df_top5.groupby(['PLAYER', 'Godina'])['Impact_Score'].mean().reset_index()

# Priprema za Graf 2 (Top 10 overall)
df_top10 = df.groupby('PLAYER')['Impact_Score'].mean().sort_values(ascending=True).tail(10).reset_index()

# Priprema za Graf 3 (Minute vs Impact) - uzimamo samo najbolje igrače da graf ne bude pretrpan
df_scatter = df.groupby('PLAYER')[['Impact_Score', 'MIN_pg']].mean().sort_values(by='Impact_Score', ascending=False).head(50).reset_index()


fig = make_subplots(
    rows=2, cols=2,
    specs=[[{"colspan": 2}, None],
           [{"type": "bar"}, {"type": "scatter"}]], 
    subplot_titles=("Trend Impact Score-a kroz godine (Top 5)", 
                    "Ukupni poredak desetljeća (Top 10)", 
                    "Efikasnost: Minute vs Impact Score")
)

# Dodavanje Grafa 1 
for player in top_5_names:
    player_data = df_trend[df_trend['PLAYER'] == player]
    fig.add_trace(go.Scatter(x=player_data['Godina'], y=player_data['Impact_Score'], 
                             mode='lines+markers', name=player), row=1, col=1)

# Dodavanje Grafa 2 
fig.add_trace(go.Bar(x=df_top10['Impact_Score'], y=df_top10['PLAYER'], orientation='h', 
                     marker=dict(color='#1f77b4'), showlegend=False), row=2, col=1)

# Dodavanje Grafa 3
fig.add_trace(go.Scatter(x=df_scatter['MIN_pg'], y=df_scatter['Impact_Score'], 
                         mode='markers', text=df_scatter['PLAYER'],
                         marker=dict(size=10, color=df_scatter['Impact_Score'], colorscale='Viridis', showscale=True),
                         showlegend=False), row=2, col=2)


fig.update_layout(
    height=800, 
    width=1200, 
    title_text="NBA Analiza: Potraga za najboljim igračem desetljeća",
    template='plotly_white',
    hovermode='closest'
)


fig.update_xaxes(title_text="Godina", row=1, col=1, tickmode='linear', dtick=1)
fig.update_xaxes(title_text="Prosječni Impact Score", row=2, col=1)
fig.update_xaxes(title_text="Prosječno minuta po utakmici", row=2, col=2)
fig.update_yaxes(title_text="Impact Score", row=1, col=1)
fig.update_yaxes(title_text="Impact Score", row=2, col=2)


fig.show()