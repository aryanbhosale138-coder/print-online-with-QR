from flask import Flask, request
from flask_cors import CORS
import os
import time
import uuid
import threading

app = Flask(__name__)
# CORS मुळे इंटरनेटवरची वेबसाईट तुझ्या लॅपटॉपला फोटो पाठवू शकेल
CORS(app) 

UPLOAD_FOLDER = 'uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# प्रिंटिंगचे काम बॅकग्राउंडमध्ये करण्यासाठी फंक्शन
def print_file_task(filepath, copies):
    try:
        for i in range(copies):
            os.startfile(os.path.abspath(filepath), "print")
            time.sleep(2) 
    except Exception as e:
        print(f"प्रिंट करताना एरर: {e}")

@app.route('/upload', methods=['GET','POST'])
def upload_file():
    if 'file' not in request.files:
        return 'फाईल मिळाली नाही!', 400
        
    file = request.files['file']
    copies = int(request.form.get('copies', 1))

    if file.filename != '':
        unique_filename = f"print_{uuid.uuid4().hex}.png"
        filepath = os.path.join(UPLOAD_FOLDER, unique_filename)
        file.save(filepath) 
        
        # बॅकग्राउंड थ्रेड सुरू करा
        thread = threading.Thread(target=print_file_task, args=(filepath, copies))
        thread.start()
        
        return '✅ यशस्वी! प्रिंटची कमांड बॅकग्राउंडमध्ये गेली आहे.'
            
    return 'काहीतरी चूक झाली.', 400

if __name__ == '__main__':
    from waitress import serve
    print("🚀 प्रिंट सर्व्हर चालू झाला आहे! इंटरनेटवरून कमांडची वाट पाहत आहे...")
    serve(app, host='0.0.0.0', port=5000)