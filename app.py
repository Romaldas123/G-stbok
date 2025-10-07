import json
import os
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for

app = Flask(__name__)
JSON_FILE = 'guestbook.json'

def load_posts():
    if not os.path.exists(JSON_FILE) or os.path.getsize(JSON_FILE) == 0:
        return []
    try:
        with open(JSON_FILE, 'r', encoding='utf-8') as f:
            posts = json.load(f)
            posts.sort(key=lambda x: datetime.fromisoformat(x['time']), reverse=True)
            return posts
    except json.JSONDecodeError:
        return []

def save_post(new_post):
    posts = load_posts()
    posts.insert(0, new_post) 
    
    with open(JSON_FILE, 'w', encoding='utf-8') as f:
        json.dump(posts, f, ensure_ascii=False, indent=4)

@app.route('/', methods=['GET', 'POST'])
def guestbook():
    if request.method == 'POST':
        name = request.form.get('name', 'Anonym').strip()
        email = request.form.get('email', '').strip()
        
        # NYA FÄLT FÖR TELEFONNUMMER
        country_code = request.form.get('country_code', '').strip()
        phone_number = request.form.get('phone_number', '').strip()
        
        comment = request.form.get('comment', '').strip()

        # Validering: Endast siffror i telefonnummer (om det är ifyllt)
        if phone_number and not phone_number.isdigit():
            posts = load_posts()
            return render_template('index.html', posts=posts, datetime=datetime, error="Telefonnumret får endast innehålla siffror.")

        if not comment or len(comment) > 500:
            posts = load_posts()
            return render_template('index.html', posts=posts, datetime=datetime, error="Kommentarsfältet måste vara ifyllt och får inte överskrida 500 tecken.")

        new_post = {
            'name': name or 'Anonym',
            'email': email,
            'phone': f"{country_code} {phone_number}" if phone_number else '', 
            'comment': comment,
            'time': datetime.now().isoformat() 
        }
        save_post(new_post)
        return redirect(url_for('guestbook'))

    posts = load_posts()
    return render_template('index.html', posts=posts, datetime=datetime)

if __name__ == '__main__':
    if not os.path.exists(JSON_FILE):
        with open(JSON_FILE, 'w', encoding='utf-8') as f:
            f.write('[]')
            
    app.run(debug=True) 