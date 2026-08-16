# container.py - Cleaned version without LangChain
import os
from dotenv import load_dotenv
from dependency_injector import containers, providers

# Load environment variables
load_dotenv()

# Core components
from implementations.visualizations.maps import RegionalMapVisualizer
from implementations.visualizations.charts import RiskChartVisualizer
from core.detector import AnomalyDetectionEngine
from core.visualizer import VisualizationEngine
from core.analyzer import GroqAnalyzer
from utils.data_processor import DataProcessor
# from implementations.visualizations.pygwalker_viz import PyGWalkerVisualizer
from core.ml_engine import MLEngine
from rag.vector_store import UKRegulationsRAG

class Container(containers.DeclarativeContainer):
    """Dependency injection container for Corruption Tracker DS"""
    
    # Configurations
    config = providers.Configuration()
    
    # Initialize Data Processor
    data_processor = providers.Singleton(DataProcessor)
    
    # Initialize Analyzer (using Groq instead of LangChain)
    analyzer = providers.Singleton(
        GroqAnalyzer
    )
    
    # Initialize ML Engine
    ml_engine = providers.Singleton(
        MLEngine,
        data_processor=data_processor
    )
    
    # Initialize Detector Engine
    detector = providers.Singleton(
        AnomalyDetectionEngine,
        analyzer=analyzer,
        ml_engine=ml_engine
    )
    
    # Initialize Visualization components
    map_visualizer = providers.Factory(RegionalMapVisualizer)
    chart_visualizer = providers.Factory(RiskChartVisualizer)
    # pygwalker_viz = providers.Factory(PyGWalkerVisualizer)
    
    visualization_engine = providers.Singleton(
        VisualizationEngine,
        map_visualizer=map_visualizer,
        chart_visualizer=chart_visualizer,
        # pygwalker_viz=pygwalker_viz
    )
    
    # Initialize RAG system
    rag_system = providers.Singleton(
        UKRegulationsRAG
    )
    
    # Wiring configuration
    wiring_config = containers.WiringConfiguration(
        modules=[
            "core.detector",
            "core.visualizer", 
            "core.analyzer",
            "core.ml_engine"
        ]
    )