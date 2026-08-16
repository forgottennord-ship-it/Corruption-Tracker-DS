# utils/styles.py

"""Styling utilities for the Streamlit dashboard"""

# Color palette for the corruption tracker
COLORS = {
    'primary': '#1f77b4',
    'secondary': '#ff7f0e',
    'success': '#2ca02c',
    'danger': '#d62728',
    'warning': '#ffbb78',
    'info': '#17becf',
    'dark': '#2c3e50',
    'light': '#ecf0f1',
    
    # Risk level colors
    'high_risk': '#d62728',
    'medium_risk': '#ff7f0e',
    'low_risk': '#2ca02c',
    
    # Background
    'background': '#f5f6fa',
    'card_bg': '#ffffff',
}

def get_main_css() -> str:
    """Return the main CSS styling for the Streamlit app"""
    return f"""
    <style>
        /* Main container */
        .main {{
            background-color: {COLORS['background']};
        }}
        
        /* Cards */
        .stCard {{
            background-color: {COLORS['card_bg']};
            border-radius: 10px;
            padding: 20px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }}
        
        /* Headers */
        h1 {{
            color: {COLORS['dark']};
        }}
        
        h2, h3 {{
            color: {COLORS['primary']};
        }}
        
        /* Risk badges */
        .risk-high {{
            background-color: {COLORS['high_risk']};
            color: white;
            padding: 5px 10px;
            border-radius: 5px;
            font-weight: bold;
        }}
        
        .risk-medium {{
            background-color: {COLORS['medium_risk']};
            color: white;
            padding: 5px 10px;
            border-radius: 5px;
            font-weight: bold;
        }}
        
        .risk-low {{
            background-color: {COLORS['low_risk']};
            color: white;
            padding: 5px 10px;
            border-radius: 5px;
            font-weight: bold;
        }}
        
        /* Tables */
        .dataframe {{
            border: none !important;
        }}
        
        .dataframe th {{
            background-color: {COLORS['primary']} !important;
            color: white !important;
        }}
        
        /* Buttons */
        .stButton > button {{
            background-color: {COLORS['primary']};
            color: white;
            border-radius: 5px;
            border: none;
            padding: 10px 20px;
        }}
        
        .stButton > button:hover {{
            background-color: {COLORS['dark']};
        }}
        
        /* Metrics */
        .metric-card {{
            background: linear-gradient(135deg, {COLORS['primary']}, {COLORS['dark']});
            color: white;
            padding: 20px;
            border-radius: 10px;
            text-align: center;
        }}
        
        /* Sidebar */
        .css-1d391kg {{
            background-color: {COLORS['dark']};
        }}
    </style>
    """

def get_risk_badge(risk_level: str) -> str:
    """Return HTML for a risk level badge"""
    risk_level = risk_level.lower()
    css_class = f"risk-{risk_level}"
    return f'<span class="{css_class}">{risk_level.upper()}</span>'

def format_currency(amount: float) -> str:
    """Format a number as GBP currency"""
    return f"£{amount:,.2f}"