# Run Flask app in background
Start-Job -ScriptBlock {
    cd C:\Path\To\Flask\App
    python app.py
}

# Run Streamlit app
cd C:\Users\ccuk\Release_Features
streamlit run app.py