import streamlit as st
import pandas as pd
from componentes.graficos.subjetivas.kmeans_renderers import render_kmeans_view

def render_page(df_filtered: pd.DataFrame):
    render_kmeans_view(df_filtered)
