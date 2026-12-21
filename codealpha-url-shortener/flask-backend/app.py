import string
import random
from urllib.parse import urlparse
from flask import (
    Flask,
    request,
    jsonify,
    redirect,
    render_template
)
from database import engine, URL
from sqlalchemy.orm import Session
from sqlalchemy import select

app = Flask(__name__)

def generate_short_code(db, length=6):
    chars = string.ascii_letters + string.digits
    while True:
        code = ''.join(random.choices(chars, k=length))
        existing = db.scalar(select(URL).where(URL.short_code == code))
        if existing is None:
            return code
        
def is_valid_url(url):
    parsed = urlparse(url)
    return all([parsed.scheme in ('http', 'https'), parsed.netloc])

@app.route('/')
def home():
    return render_template('index.html')

#Post endpoint
@app.route('/api/shorten', methods=['POST'])
def shorten_url():
    data = request.get_json()
    
    if not data or 'url' not in data:
        return jsonify({"error" : "Missing 'url' in request body"}), 400
    
    long_url = data['url'].strip()
    
    if not is_valid_url(long_url):
        return jsonify({"error" : "Invalid URL. Include http:// or https://"}), 400
    
    with Session(engine) as db:
        short_code = generate_short_code(db)

    new_url = URL(
        short_code=short_code,
        original_url=long_url
    )

    db.add(new_url)
    db.commit()
    
    short_url = f"{request.host_url}{short_code}"
    return jsonify({
        "short code": short_code,
        "short_url": short_url,
        "original_url": long_url
    }), 201
    
@app.route('/<short_code>', methods=['GET'])
def redirect_to_url(short_code):
    with Session(engine) as db:
        url_entry = db.scalar(select(URL).where(URL.short_code == short_code))
        if url_entry is None:
            return jsonify({"error": "Short URL not found"}), 404
        long_url = url_entry.original_url
    return redirect(long_url, code=302)

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)