import json
import os
from flask import Flask, render_template, request, jsonify, send_from_directory
from datetime import datetime
from werkzeug.utils import secure_filename

app = Flask(__name__)

UPLOAD_FOLDER = 'uploads'
app.config['UPLOAD_FOLDER']=UPLOAD_FOLDER

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

def load():
    if not os.path.exists('chat.json'):
        return[]
    with open('chat.json', 'r') as f:
        return json.load(f)
    
def save(usr, txt):
    msg = load()
    new_msg = {
        "user": usr,
        "text": txt,
        "time": datetime.now().strftime("%H:%M")
    }

    msg.append(new_msg)
    with open('chat.json', 'w') as f:
        json.dump(msg, f, indent=4)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/uploads/<filename>')
def uploaded_file(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

@app.route('/get_msg', methods=['GET'])
def get_msg():
    return jsonify(load())

@app.route('/send', methods=['POST'])
def send():
    usr = request.form.get('user')
    txt = request.form.get('text')
    file = request.files.get('file_upload')
    
    file_url = None
    
    if file:
        ts = datetime.now().strftime("%Y%m%d%H%M%S_")
        filename = ts + secure_filename(file.filename)
        
        file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
        file_url = filename
    
    if usr and (txt or file_url):
        msg = load()
        new_mgs = {
            'user':usr,
            'text':txt,
            'time':datetime.now().strftime("%H:%M"),
            'file_url':file_url
        }
        msg.append(new_mgs)

        with open('chat.json', 'w') as f:
            json.dump(msg, f, indent=4)
        return jsonify({'status':'sent'})
    return jsonify({'status':'error'}), 400

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=6942)