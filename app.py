from flask import Flask, render_template, request, redirect, url_for, flash
from scraper import run_scraper
from sheets_handler import GoogleSheetManager

app = Flask(__name__)
app.secret_key = "super_secret_key_change_this"

# === CONFIGURATION ===
CREDENTIALS_FILE = 'credentials.json'
SHEET_NAME = 'Maharashtra Tenders Data' 

# Your Google Sheet URL
SHEET_URL = "https://docs.google.com/spreadsheets/d/1wsa8iacdxx8PfacTNY8iYsTnYCSpuZqQx6P7WNdL5fk/edit?usp=sharing"
# =====================

@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        keyword = request.form.get('keyword')
        
        if not keyword:
            flash("Please enter a keyword.", "error")
            return redirect(url_for('index'))

        try:
            # Calls the function from scraper.py
            scraped_data = run_scraper(keyword)
        except Exception as e:
            flash(f"Scraper failed: {str(e)}", "error")
            return redirect(url_for('index'))

        if not scraped_data:
            flash("No data found for this keyword.", "warning")
            return redirect(url_for('index'))

        try:
            sheet_manager = GoogleSheetManager(CREDENTIALS_FILE, SHEET_NAME)
            sheet_manager.append_data(scraped_data)
            flash(f"Success! {len(scraped_data)} rows added to Google Sheet.", "success")
            
            return render_template('success.html', data=scraped_data, keyword=keyword, sheet_url=SHEET_URL)
            
        except Exception as e:
            flash(f"Google Sheet Error: {str(e)}", "error")
            return redirect(url_for('index'))

    return render_template('index.html', sheet_url=SHEET_URL)

if __name__ == '__main__':
    # !!! THIS IS THE FIX !!!
    # use_reloader=False stops the "Restarting with watchdog" crash
    app.run(debug=True, use_reloader=False)