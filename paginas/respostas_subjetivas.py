import streamlit as st
import pandas as pd
from componentes.graficos.subjetivas.renderers import render_subjetivas_view

def render_page(df_filtered: pd.DataFrame):
    render_subjetivas_view(df_filtered)
