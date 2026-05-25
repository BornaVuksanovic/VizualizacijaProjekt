import pandas as pd
import plotly.express as px
import numpy as np

# 1. Učitavanje i čišćenje 
df = pd.read_csv('nba.csv')
df['Season_type'] = df['Season_type'].str.replace('Regular%20Season', 'Regular Season')

df.to_csv('nba.csv', index=False)

df.fillna(0, inplace=True)
df = df[((df['Season_type'] == 'Regular Season') & (df['GP'] >= 20)) | 
        ((df['Season_type'] == 'Playoffs') & (df['GP'] >= 5))]

# 2. Računanje Impact Score-a
df['PTS_per_game'] = df['PTS'] / df['GP']
df['AST_per_game'] = df['AST'] / df['GP']
df['REB_per_game'] = df['REB'] / df['GP']
df['STL_per_game'] = df['STL'] / df['GP']
df['BLK_per_game'] = df['BLK'] / df['GP']

df['Base_Impact'] = (df['PTS_per_game'] * 1.0) + (df['AST_per_game'] * 1.5) + \
                    (df['REB_per_game'] * 1.2) + (df['STL_per_game'] * 2.0) + \
                    (df['BLK_per_game'] * 2.0)

df['Impact_Score'] = np.where(df['Season_type'] == 'Playoffs', 
                              df['Base_Impact'] * 1.2, 
                              df['Base_Impact'])

# 3. Odabir Top 10 igrača
top_players = df.groupby('PLAYER')['Impact_Score'].mean().sort_values(ascending=False).head(10).index.tolist()
df_top10 = df[df['PLAYER'].isin(top_players)].copy()


df_top10['Godina'] = df_top10['year'].str[:4].astype(int)

# Spajamo regularnu sezonu i playoff u jednu točku po godini
df_yearly_impact = df_top10.groupby(['PLAYER', 'Godina'])['Impact_Score'].mean().reset_index()

fig = px.line(
    df_yearly_impact, 
    x='Godina', 
    y='Impact_Score', 
    color='PLAYER', 
    markers=True,
    title='Analiza Top 10 NBA igrača: Impact Score kroz godine',
    labels={'Godina': 'Sezona (Godina početka)', 'Impact_Score': 'Prosječni godišnji Impact Score'}
)


fig.update_layout(
    template='plotly_white', 
    hovermode='x unified',
    xaxis=dict(tickmode='linear', dtick=1) # Prisiljavamo ga da prikaže svaku godinu (2012, 2013, 2014...)
)

fig.show()