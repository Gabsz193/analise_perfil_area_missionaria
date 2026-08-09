import pandas as pd
from componentes.graficos.apoio_necessidades import render_apoio_charts

def render_page(df_filtered: pd.DataFrame):
    render_apoio_charts(df_filtered)
