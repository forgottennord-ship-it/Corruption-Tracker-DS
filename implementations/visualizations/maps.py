import pandas as pd
import streamlit as st
import pydeck as pdk

class RegionalMapVisualizer:
    """Visualizes spending risks on a map"""
    
    def render(self, df: pd.DataFrame):
        """Render a map of spending by region"""
        st.subheader("🗺️ Regional Risk Map")
        
        if 'lat' in df.columns and 'lon' in df.columns:
            # Basic PyDeck map
            layer = pdk.Layer(
                'ScatterplotLayer',
                data=df,
                get_position='[lon, lat]',
                get_color='[200, 30, 0, 160]',
                get_radius=2000,
                pickable=True
            )
            
            view_state = pdk.ViewState(
                latitude=54.0,
                longitude=-2.0,
                zoom=5,
                pitch=0
            )
            
            st.pydeck_chart(pdk.Deck(
                layers=[layer],
                initial_view_state=view_state,
                tooltip={"text": "{supplier}\nAmount: £{amount}"}
            ))
        else:
            st.info("No geospatial data (lat/lon) available for map visualization.")
