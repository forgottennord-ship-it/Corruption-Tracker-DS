import streamlit as st
from typing import List, Any

class VisualizationEngine:
    """Engine for rendering all registered visualizations"""
    
    def __init__(self, visualizers: List[Any]):
        self.visualizers = visualizers
        
    def render_all(self, results):
        """Render all visualizations in sequence"""
        if results is None or results.empty:
            st.warning("No data available for visualization")
            return
            
        for visualizer in self.visualizers:
            try:
                visualizer.render(results)
                st.markdown("---")  # Separator between visualizations
            except Exception as e:
                st.error(f"Error rendering visualization {type(visualizer).__name__}: {str(e)}")
