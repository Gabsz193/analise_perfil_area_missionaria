import pandas as pd
from componentes.graficos.pastorais_unicas import render_pastorais_unicas_view

def render_page(df_filtered: pd.DataFrame):
    render_pastorais_unicas_view(df_filtered)
