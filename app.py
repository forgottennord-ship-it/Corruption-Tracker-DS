"""
AI-Powered UK Corruption Tracker - Data Science Edition
Complete version with Authentication, Database, ML, PDF Export
"""

import streamlit as st
import pandas as pd
from datetime import datetime
from container import Container
from utils.styles import get_main_css, COLORS
from flask import Flask, jsonify, request
from flask_cors import CORS
from groq_integration import analyze_with_deepseek, query_regulations

app = Flask(__name__)
CORS(app)  # Enable CORS for the HTML dashboard


@app.route('/api/deepseek/analyze', methods=['POST'])
def deepseek_analyze():
    """Analyze contract data using DeepSeek"""
    data = request.json
    contract_text = data.get('contract_text', '')

    if not contract_text:
        return jsonify({'error': 'No contract text provided'}), 400

    try:
        analysis = analyze_with_deepseek(contract_text)
        return jsonify(analysis)
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/deepseek/regulations', methods=['POST'])
def deepseek_regulations():
    """Query UK regulations"""
    data = request.json
    question = data.get('question', '')

    if not question:
        return jsonify({'error': 'No question provided'}), 400

    try:
        answer = query_regulations(question)
        return jsonify({'answer': answer})
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/analyze', methods=['POST'])
def analyze():
    # Your ML pipeline from ml_engine.py
    data = request.json
    # Process with your models
    return jsonify({"status": "success", "anomalies": 42})


@app.route('/api/rag/query', methods=['POST'])
def rag_query():
    # Query your RAG system
    query = request.json.get('query')
    # Process with your query_engine.py
    return jsonify({"answer": "Response from RAG", "sources": ["UK Regs"]})

@app.route('/')
def home():
    return "Corruption Tracker API is running. Use the /chat endpoint."

# Force all markdown to allow HTML
_original_markdown = st.markdown


def _patched_markdown(*args, **kwargs):
    kwargs['unsafe_allow_html'] = True
    return _original_markdown(*args, **kwargs)


st.markdown = _patched_markdown

# Initialize container
container = Container()


def main():
    # Page config must be first
    st.set_page_config(
        page_title="AI-Powered Corruption Tracker",
        page_icon="🔍",
        layout="wide",
        initial_sidebar_state="expanded"
    )

    # Apply custom CSS
    st.markdown(get_main_css(), unsafe_allow_html=True)

    # Authentication
    auth = container.auth_service()

    if not auth.render_login_form():
        return

    # User is logged in
    user = auth.get_current_user()

    # Header
    st.markdown("""
        <div style="text-align: center; padding: 1rem 0;">
            <h1 style="
                background: linear-gradient(135deg, #00d4ff 0%, #8a2be2 50%, #00ffcc 100%);
                -webkit-background-clip: text;
                -webkit-text-fill-color: transparent;
                font-size: 2.5rem;
                margin-bottom: 0.5rem;
            ">🔍 UK CORRUPTION TRACKER</h1>
            <p style="color: #a0aec0; letter-spacing: 2px;">AI-POWERED PUBLIC SPENDING ANALYSIS</p>
        </div>
    """, unsafe_allow_html=True)

    # Sidebar
    with st.sidebar:
        # User menu
        auth.render_user_menu()

        st.markdown("---")
        st.header("📁 Data Source")

        data_source = st.radio(
            "Choose data source:",
            ["Upload CSV", "Generate Sample Data"]
        )

        if data_source == "Upload CSV":
            uploaded_file = st.file_uploader("Upload CSV", type=['csv'])
            if uploaded_file:
                df = load_uploaded_data(uploaded_file)
                if df is not None:
                    st.session_state['data'] = df
                    st.success(f"✅ Loaded {len(df):,} rows")
        else:
            if st.button("🎲 Generate Sample Data", use_container_width=True):
                df = generate_sample_data()
                st.session_state['data'] = df
                st.success(f"✅ Generated {len(df):,} transactions")

        st.markdown("---")
        st.header("⚙️ Analysis Options")

        analysis_mode = st.selectbox(
            "Analysis Mode",
            ["Rule-Based", "Machine Learning", "Hybrid"]
        )

        min_amount = st.number_input("Min Amount (£)", value=1000, step=1000)

        if st.session_state.get('data') is not None:
            if st.button("🚀 Run Analysis", type="primary", use_container_width=True):
                run_analysis(analysis_mode, min_amount)

    # Main content
    if st.session_state.get('results') is not None:
        display_results()
    elif st.session_state.get('data') is not None:
        st.info("👈 Click 'Run Analysis' to detect anomalies")
        st.dataframe(st.session_state['data'].head(10))
    else:
        render_welcome_screen(user)


def load_uploaded_data(uploaded_file):
    """Load and validate uploaded CSV"""
    try:
        df = pd.read_csv(uploaded_file)

        # Basic validation
        if 'amount' not in df.columns:
            # Try to find amount column
            amount_cols = [
                c for c in df.columns if 'amount' in c.lower() or 'value' in c.lower()]
            if amount_cols:
                df['amount'] = df[amount_cols[0]]
            else:
                st.error("❌ No 'amount' column found")
                return None

        # Add missing columns
        if 'supplier' not in df.columns:
            df['supplier'] = 'Unknown'
        if 'department' not in df.columns:
            df['department'] = 'Unknown'
        if 'date' not in df.columns:
            df['date'] = pd.Timestamp.now()
        if 'procurement_method' not in df.columns:
            df['procurement_method'] = 'Not Specified'
        if 'location' not in df.columns:
            df['location'] = 'Unknown'
        if 'region' not in df.columns:
            df['region'] = 'Unknown'

        df['transaction_id'] = range(1, len(df) + 1)

        return df
    except Exception as e:
        st.error(f"❌ Error loading file: {e}")
        return None


def generate_sample_data(n_rows=500):
    """Generate sample spending data"""
    import numpy as np
    np.random.seed(42)

    suppliers = [
        'Capita PLC', 'Serco Group', 'G4S', 'Mitie Group', 'Sodexo UK',
        'ISS UK', 'Compass Group', 'Amey', 'Kier Group', 'Balfour Beatty',
        'Local Builder Ltd', 'Tech Solutions UK', 'Suspicious Contracts Ltd'
    ]

    departments = [
        'NHS Trust', 'Local Council', 'Education Authority', 'Police Force',
        'Fire Service', 'Highways Agency', 'Social Services'
    ]

    locations = [
        'London', 'Manchester', 'Birmingham', 'Leeds', 'Glasgow',
        'Liverpool', 'Bristol', 'Sheffield', 'Edinburgh', 'Cardiff'
    ]

    procurement_methods = [
        'Open Tender', 'Single Source', 'Framework Agreement',
        'Direct Award', 'Emergency Procurement'
    ]

    data = {
        'transaction_id': range(1, n_rows + 1),
        'date': pd.date_range(start='2023-01-01', periods=n_rows, freq='D'),
        'supplier': np.random.choice(suppliers, n_rows),
        'department': np.random.choice(departments, n_rows),
        'amount': np.concatenate([
            np.random.exponential(5000, int(n_rows * 0.7)),
            np.random.exponential(50000, int(n_rows * 0.2)),
            np.random.exponential(200000, int(n_rows * 0.1))
        ])[:n_rows].round(2),
        'location': np.random.choice(locations, n_rows),
        'procurement_method': np.random.choice(
            procurement_methods, n_rows,
            p=[0.4, 0.15, 0.25, 0.1, 0.1]
        )
    }

    df = pd.DataFrame(data)

    # Add region mapping
    region_map = {
        'London': 'London', 'Manchester': 'North West', 'Liverpool': 'North West',
        'Birmingham': 'West Midlands', 'Leeds': 'Yorkshire and the Humber',
        'Glasgow': 'Scotland', 'Edinburgh': 'Scotland', 'Cardiff': 'Wales',
        'Bristol': 'South West', 'Sheffield': 'Yorkshire and the Humber'
    }
    df['region'] = df['location'].map(region_map).fillna('Unknown')

    # Inject some anomalies
    anomaly_idx = np.random.choice(df.index, 30, replace=False)
    df.loc[anomaly_idx[:10], 'procurement_method'] = 'Single Source'
    df.loc[anomaly_idx[:10], 'amount'] = np.random.uniform(100000, 500000, 10)
    df.loc[anomaly_idx[10:20], 'amount'] = np.random.choice(
        [50000, 100000, 250000], 10)
    df.loc[anomaly_idx[20:], 'supplier'] = 'Suspicious Contracts Ltd'

    return df


def run_analysis(mode, min_amount):
    """Run anomaly detection analysis"""
    df = st.session_state['data'].copy()

    # Filter by minimum amount
    df = df[df['amount'] >= min_amount]

    with st.spinner("🔍 Analyzing data..."):
        if mode == "Rule-Based":
            detector = container.detection_engine()
            results = detector.detect(df)
            summary = detector.get_summary(results)

        elif mode == "Machine Learning":
            from ml.anomaly_models import MLAnomalyDetector
            ml = MLAnomalyDetector()
            ml_results = ml.fit_predict(df)

            results = df.copy()
            results['risk_score'] = [r.anomaly_score for r in ml_results]
            results['risk_level'] = results['risk_score'].apply(
                lambda x: 'Critical' if x >= 0.8 else 'High' if x >= 0.6 else 'Medium' if x >= 0.4 else 'Low'
            )
            results['anomaly_flags'] = [[r.detection_method]
                                        for r in ml_results]

            summary = {
                'total_transactions': len(results),
                'total_spend': results['amount'].sum(),
                'flagged_transactions': sum(r.is_anomaly for r in ml_results),
                'flagged_percentage': sum(r.is_anomaly for r in ml_results) / len(results) * 100,
                'flagged_spend': results[results['risk_score'] >= 0.5]['amount'].sum(),
                'flagged_spend_percentage': results[results['risk_score'] >= 0.5]['amount'].sum() / results['amount'].sum() * 100,
                'risk_level_counts': results['risk_level'].value_counts().to_dict(),
                'flag_counts': {'ML Detection': sum(r.is_anomaly for r in ml_results)}
            }

        else:  # Hybrid
            from ml.anomaly_models import EnsembleAnomalyDetector
            ensemble = EnsembleAnomalyDetector()
            results = ensemble.detect(df)
            summary = ensemble.get_summary(results)

        st.session_state['results'] = results
        st.session_state['summary'] = summary

        # Save to database
        try:
            db = container.database()
            db.save_analysis(
                df=results,
                summary=summary,
                name=f"{mode} Analysis - {datetime.now().strftime('%Y-%m-%d %H:%M')}",
                source_filename="sample_data" if 'uploaded' not in str(
                    type(df)) else "uploaded"
            )
        except Exception as e:
            st.warning(f"Could not save to database: {e}")

    st.success("✅ Analysis complete!")
    st.balloons()


def display_results():
    """Display analysis results"""
    results = st.session_state['results']
    summary = st.session_state['summary']

    # Metrics row
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("Total Transactions", f"{summary['total_transactions']:,}")
    with col2:
        st.metric("Total Spend", f"£{summary['total_spend']:,.0f}")
    with col3:
        st.metric("Flagged", f"{summary['flagged_transactions']:,}",
                  delta=f"{summary['flagged_percentage']:.1f}%", delta_color="inverse")
    with col4:
        critical = summary.get('risk_level_counts', {}).get('Critical', 0)
        st.metric("Critical", critical)

    st.markdown("---")

    # Tabs
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "📊 Overview", "🗺️ Regional", "🏢 Suppliers", "📋 Data", "📝 Report"
    ])

    with tab1:
        render_overview_tab(results, summary)

    with tab2:
        render_regional_tab(results)

    with tab3:
        render_supplier_tab(results)

    with tab4:
        render_data_tab(results)

    with tab5:
        render_report_tab(results, summary)


def render_overview_tab(results, summary):
    """Render overview charts"""
    viz = container.visualization_engine()

    col1, col2 = st.columns(2)

    with col1:
        st.plotly_chart(viz.create_risk_distribution(
            results), use_container_width=True)

    with col2:
        st.plotly_chart(viz.create_anomaly_chart(
            summary), use_container_width=True)

    st.plotly_chart(viz.create_timeline(results), use_container_width=True)


def render_regional_tab(results):
    """Render regional analysis"""
    viz = container.visualization_engine()

    col1, col2 = st.columns([2, 1])

    with col1:
        st.plotly_chart(viz.create_risk_map(results), use_container_width=True)

    with col2:
        st.subheader("📍 Regional Summary")
        regional = results.groupby('region').agg({
            'amount': 'sum',
            'risk_score': 'mean'
        }).sort_values('risk_score', ascending=False)

        for region, data in regional.head(8).iterrows():
            risk_color = "#ff1744" if data['risk_score'] >= 0.8 else "#ff9100" if data['risk_score'] >= 0.5 else "#00ffcc"
            st.markdown(f"""
                <div style="padding: 0.5rem; margin: 0.25rem 0; background: #1a1a2e; 
                     border-left: 3px solid {risk_color}; border-radius: 4px;">
                    <strong>{region}</strong><br>
                    <small>Risk: {data['risk_score']:.2f} | £{data['amount']:,.0f}</small>
                </div>
            """, unsafe_allow_html=True)


def render_supplier_tab(results):
    """Render supplier analysis"""
    viz = container.visualization_engine()

    col1, col2 = st.columns(2)

    with col1:
        st.plotly_chart(viz.create_supplier_chart(
            results), use_container_width=True)

    with col2:
        st.plotly_chart(viz.create_procurement_pie(
            results), use_container_width=True)


def render_data_tab(results):
    """Render data table"""
    st.subheader("🔍 Filter Transactions")

    col1, col2, col3 = st.columns(3)

    with col1:
        risk_filter = st.multiselect(
            "Risk Level",
            options=['Critical', 'High', 'Medium', 'Low'],
            default=['Critical', 'High']
        )

    with col2:
        regions = results['region'].unique().tolist()
        region_filter = st.multiselect("Region", options=regions)

    with col3:
        min_amt = st.number_input("Min Amount", value=0, step=10000)

    # Filter
    filtered = results.copy()
    if risk_filter:
        filtered = filtered[filtered['risk_level'].isin(risk_filter)]
    if region_filter:
        filtered = filtered[filtered['region'].isin(region_filter)]
    filtered = filtered[filtered['amount'] >= min_amt]

    st.write(f"Showing **{len(filtered):,}** of {len(results):,} transactions")

    # Display
    display_cols = ['transaction_id', 'date', 'supplier', 'department', 'amount',
                    'region', 'risk_score', 'risk_level']
    display_cols = [c for c in display_cols if c in filtered.columns]

    st.dataframe(
        filtered[display_cols].sort_values('risk_score', ascending=False),
        use_container_width=True,
        height=400
    )

    # Export
    csv = filtered.to_csv(index=False).encode('utf-8')
    st.download_button("📥 Download CSV", csv, "export.csv", "text/csv")


def render_report_tab(results, summary):
    """Render report section"""
    st.subheader("📋 Executive Summary")

    critical = summary.get('risk_level_counts', {}).get('Critical', 0)
    high = summary.get('risk_level_counts', {}).get('High', 0)

    st.markdown(f"""
    **Key Findings:**
    - Analyzed **{summary['total_transactions']:,}** transactions totaling **£{summary['total_spend']:,.0f}**
    - **{summary['flagged_transactions']:,}** transactions ({summary['flagged_percentage']:.1f}%) flagged
    - 🔴 **{critical}** Critical | 🟠 **{high}** High Risk
    
    **Recommendations:**
    1. Review all critical risk transactions immediately
    2. Audit suppliers with high concentration
    3. Investigate single-source contracts over £100k
    """)

    # PDF Export
    if st.button("📄 Generate PDF Report"):
        try:
            pdf_gen = container.pdf_generator()
            pdf_bytes = pdf_gen.generate_report(results, summary)
            st.download_button(
                "📥 Download PDF",
                pdf_bytes,
                f"report_{datetime.now().strftime('%Y%m%d')}.pdf",
                "application/pdf"
            )
        except Exception as e:
            st.error(f"PDF generation failed: {e}")


def render_welcome_screen(user):
    """Render welcome screen"""
    user_name = user.name if user else 'User'

    html_content = f'''
        <div style="max-width: 800px; margin: 2rem auto; padding: 2rem;
            background: linear-gradient(145deg, #1a1a2e, #141414);
            border: 1px solid #2d2d44; border-radius: 16px; text-align: center;">
            
            <h2 style="color: #00d4ff;">👋 Welcome, {user_name}!</h2>
            
            <p style="color: #a0aec0;">
                AI-powered analysis of public spending to identify corruption risks
            </p>
            
            <hr style="border: none; height: 1px; 
                background: linear-gradient(90deg, transparent, #8a2be2, #00d4ff, transparent); 
                margin: 1.5rem 0;">
            
            <div style="display: grid; grid-template-columns: repeat(4, 1fr); gap: 1rem;">
                <div style="text-align: center;">
                    <div style="font-size: 2rem;">🔍</div>
                    <strong style="color: #00d4ff;">Rule-Based</strong>
                    <p style="color: #666680; font-size: 0.85rem;">11+ detection rules</p>
                </div>
                <div style="text-align: center;">
                    <div style="font-size: 2rem;">🤖</div>
                    <strong style="color: #8a2be2;">ML Models</strong>
                    <p style="color: #666680; font-size: 0.85rem;">Isolation Forest & more</p>
                </div>
                <div style="text-align: center;">
                    <div style="font-size: 2rem;">⚖️</div>
                    <strong style="color: #00ffcc;">Compliance</strong>
                    <p style="color: #666680; font-size: 0.85rem;">RAG-powered checks</p>
                </div>
                <div style="text-align: center;">
                    <div style="font-size: 2rem;">📊</div>
                    <strong style="color: #ff9100;">Interactive</strong>
                    <p style="color: #666680; font-size: 0.85rem;">PyGWalker explorer</p>
                </div>
            </div>
            
            <hr style="border: none; height: 1px; 
                background: linear-gradient(90deg, transparent, #00d4ff, #8a2be2, transparent); 
                margin: 1.5rem 0;">
            
            <p style="color: #00ffcc; font-weight: bold;">
                👈 Get started by uploading a CSV or generating sample data
            </p>
        </div>
    '''

    st.markdown(html_content, unsafe_allow_html=True)


if __name__ == '__main__':
    app.run(debug=True, port=5000)

# ==============================
# MAIN EXECUTION - DON'T REMOVE, JUST ADD CONDITION
# ==============================
if __name__ == '__main__':
    # Check how we're being run
    import sys

    # If any argument contains 'streamlit', we're running as Streamlit app
    is_streamlit_run = any('streamlit' in arg.lower() for arg in sys.argv)

    if is_streamlit_run:
        print("📊 Running in Streamlit mode - Flask API disabled")
        # Streamlit handles its own server - do nothing
    else:
        print("🌐 Running as Flask API server")
        app.run(debug=True, port=5000)
