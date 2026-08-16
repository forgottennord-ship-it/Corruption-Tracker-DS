"""PyGWalkerVisualizer - PyGWalker integration for Tableau-like exploration."""

import pygwalker as pyg
import streamlit as st
import pandas as pd
from interfaces.ivisualizer import IVisualizer

class PyGWalkerVisualizer(IVisualizer):
    """PyGWalker integration for Tableau-like exploration"""
    
    def __init__(self, dark_mode: bool = False):
        self.dark_mode = dark_mode
        self.walker = None
    
    def render(self, df: pd.DataFrame, **kwargs):
        """Render PyGWalker interface"""
        try:
            # Generate the HTML for PyGWalker
            self.walker = pyg.walk(df, **kwargs)
            return self.walker
        except Exception as e:
            st.error(f"PyGWalker rendering error: {e}")
            return None
    
    def save(self, filename: str):
        """Save the visualization to an HTML file"""
        if self.walker:
            try:
                # PyGWalker HTML export
                html_content = self.walker.to_html()
                with open(filename, "w", encoding="utf-8") as f:
                    f.write(html_content)
                return True
            except Exception as e:
                st.error(f"Save failed: {e}")
                return False
        return False
    
    def display(self):
        """Display the visualization in Streamlit"""
        if self.walker:
            try:
                # Display in Streamlit
                st.pygwalker(self.walker)
                return True
            except Exception as e:
                st.error(f"Display error: {e}")
                return False
        return False
    
    def get_config(self) -> dict:
        """Get visualization configuration"""
        return {
            "type": "pygwalker",
            "dark_mode": self.dark_mode,
            "features": ["drag-and-drop", "chart-recommendation", "data-profiling"]
        }
