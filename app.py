from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import os
import platform
import time
import uuid
import threading

app = Flask(__name__)
CORS(app)

UPLOAD_FOLDER = 'uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# आलेल्या प्रिंट जॉब्सची यादी ठेवण्यासाठी
print_queue = []

def print_file_task(filepath, copies):
    try:
        # जर कोड Windows लॅपटॉपवर चालू असेल तरच थेट प्रिंट कमांड जाईल
        if platform.system() == "Windows":
            for i in range(copies):
                os.startfile(os.path.abspath(filepath), "print")
                time.sleep(2)
        else:
            print(f"Linux/Render सर्व्हरवर फाईल सेव्ह झाली: {filepath} (प्रती: {copies})")
    except Exception as e:
        print(f"प्रिंट करताना एरर: {e}")

# Render सर्व्हर चालू आहे का हे तपासण्यासाठी मुख्य राऊट
@app.route('/', methods=['GET'])
def home():
    return jsonify({
        "status": "online",
        "message": "🚀 QR प्रिंट सर्व्हर चालू आहे!",
        "pending_jobs": len(print_queue)
    }), 200

@app.route('/upload', methods=['GET', 'POST'])
def upload_file():
    if request.method == 'GET':
        return '✅ अपलोड एंडपॉइंट चालू आहे. फाईल पाठवण्यासाठी POST वापरा.', 200

    if 'file' not in request.files:
        return jsonify({"error": "फाईल मिळाली नाही!"}), 400

    file = request.files['file']
    try:
        copies = int(request.form.get('copies', 1))
    except ValueError:
        copies = 1

    if file.filename != '':
        ext = os.path.splitext(file.filename)[1] or ".png"
        unique_filename = f"print_{uuid.uuid4().hex}{ext}"
        filepath = os.path.join(UPLOAD_FOLDER, unique_filename)
        file.save(filepath)

        job_info = {
            "id": uuid.uuid4().hex[:8],
            "filename": unique_filename,
            "copies": copies,
            "status": "queued"
        }
        print_queue.append(job_info)

        thread = threading.Thread(target=print_file_task, args=(filepath, copies))
        thread.start()

        return jsonify({
            "message": "✅ यशस्वी! तुमची फाईल प्रिंटसाठी पाठवली गेली आहे.",
            "job": job_info
        }), 200

    return jsonify({"error": "काहीतरी चूक झाली."}), 400

# पेंडिंग प्रिंट जॉब्स पाहण्यासाठी
@app.route('/jobs', methods=['GET'])
def get_jobs():
    return jsonify(print_queue), 200

if __name__ == '__main__':
    from waitress import serve
    # Render चा डायनॅमिक पोर्ट घेण्यासाठी
    port = int(os.environ.get("PORT", 5000))
    print(f"🚀 प्रिंट सर्व्हर पोर्ट {port} वर चालू झाला आहे...")
    serve(app, host='0.0.0.0', port=port)
