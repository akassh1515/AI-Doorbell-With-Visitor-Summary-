from flask import Flask, render_template, send_from_directory
import pandas as pd
import os

app = Flask(__name__)

# --- CONFIGURATION ---
LOG_FILE = "logs/visitor_summary.csv"

@app.route('/')
def dashboard():
    """Reads the log file and renders the dashboard HTML template."""
    if os.path.exists(LOG_FILE):
        # Read the CSV log file
        df = pd.read_csv(LOG_FILE)
        
        # Sort by timestamp (most recent first) and convert to dictionary format for HTML
        # The 'Image_Path' column needs correction to be relative to the web app's static folder
        
        # Create a new column for web path (e.g., 'logs/20251122_010101.jpg' -> 'static/20251122_010101.jpg')
        df['Image_WebPath'] = df['Image_Path'].apply(lambda x: os.path.join('static', os.path.basename(x)))

        # Convert to list of dictionaries for easier handling in Jinja2 template
        log_entries = df.sort_values(by='Timestamp', ascending=False).to_dict('records')
    else:
        log_entries = []

    return render_template('dashboard.html', entries=log_entries)

# Note: In a real deployment, you wouldn't serve files this way, 
# but for a simple project, this makes logs easily accessible.
# You must ensure your main script saves images to the 'static/' folder from now on.

if __name__ == '__main__':
    # Important: Run in debug mode for development ease
    app.run(debug=True, port=5000)