import cv2
import face_recognition
import numpy as np
import os
import pandas as pd
from datetime import datetime
from deepface import DeepFace
from flask import Flask, Response, render_template, request, jsonify
from twilio.rest import Client
import time
import io

# --- CONFIGURATION ---
KNOWN_FACES_FOLDER = "known_faces"
LOG_FILE = "logs/visitor_summary.csv" 
TOLERANCE = 0.6  # Face recognition threshold (lower is stricter)
CAMERA_INDEX = 0 
IMAGE_LOG_PATH = "static" 

# --- TWILIO CONFIGURATION ---
# Credentials and Numbers are now fully integrated:
TWILIO_ACCOUNT_SID = 'ACfacf8bdc4518c7127afd34b50c52c7fd' 
TWILIO_AUTH_TOKEN = '71c5945be1c3a7d641a99f1c10fd2947' 
TWILIO_NUMBER = '+15675220943' 
TARGET_PHONE_NUMBER = '+916207688292'
client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)
# ---------------------

app = Flask(__name__)
camera_global = None # Global camera object

# ====================================================================
# PHASE 1: ENCODING SETUP & LOGGING
# ====================================================================

def get_known_face_encodings(folder_path):
    """Loads known images and generates their face encodings."""
    known_face_encodings = []
    known_face_names = []

    print("Loading known faces...")
    for filename in os.listdir(folder_path):
        if filename.lower().endswith(('.jpg', '.png', '.jpeg')):
            name = os.path.splitext(filename)[0].replace('_', ' ').title() 
            image_path = os.path.join(folder_path, filename)
            
            image = face_recognition.load_image_file(image_path)
            face_encodings = face_recognition.face_encodings(image)

            if len(face_encodings) > 0:
                known_face_encodings.append(face_encodings[0])
                known_face_names.append(name)
            else:
                print(f"Warning: No face found in {filename}")

    return known_face_encodings, known_face_names

def update_summary_log(timestamp, name, emotion, image_filename):
    """Saves the event details to a CSV log file."""
    log_image_path = os.path.join(IMAGE_LOG_PATH, image_filename)
    
    new_entry = pd.DataFrame([{
        'Timestamp': timestamp.strftime("%Y-%m-%d %H:%M:%S"),
        'Visitor': name,
        'Emotion': emotion,
        'Image_Path': log_image_path
    }])
    
    # Ensure logs folder exists
    if not os.path.exists(os.path.dirname(LOG_FILE)):
        os.makedirs(os.path.dirname(LOG_FILE))
        
    if not os.path.exists(LOG_FILE):
        new_entry.to_csv(LOG_FILE, index=False)
    else:
        new_entry.to_csv(LOG_FILE, mode='a', header=False, index=False)
    print(f"\n--- LOGGED: {name} ({emotion}) ---")
    print(f"File saved to: {log_image_path}")

# Load known faces once when the program starts
KNOWN_FACE_ENCODINGS, KNOWN_FACE_NAMES = get_known_face_encodings(KNOWN_FACES_FOLDER)
print(f"Loaded {len(KNOWN_FACE_NAMES)} known faces for recognition.")


# ====================================================================
# PHASE 2: ANALYSIS FUNCTIONS (Recognition, Emotion, SMS)
# ====================================================================

def recognize_visitor(face_encoding):
    """Compares an unknown encoding against known faces."""
    if not KNOWN_FACE_ENCODINGS:
        return "Unknown Visitor"
        
    matches = face_recognition.compare_faces(KNOWN_FACE_ENCODINGS, face_encoding, TOLERANCE)
    name = "Unknown Visitor"

    if True in matches:
        first_match_index = matches.index(True)
        name = KNOWN_FACE_NAMES[first_match_index]

    return name

def detect_emotion(face_image):
    """Analyzes a face image to determine the dominant emotion."""
    try:
        analysis = DeepFace.analyze(
            face_image, 
            actions=['emotion'], 
            enforce_detection=False, 
            detector_backend='opencv' 
        )
        
        if analysis and 'dominant_emotion' in analysis[0]:
             return analysis[0]['dominant_emotion'].title()
        
        return "N/A (No Face)"
        
    except Exception as e:
        # print(f"DeepFace analysis failed: {e}")
        return "N/A (Error)"

def send_sms_alert(visitor_name, emotion, timestamp):
    """Sends an SMS notification via Twilio."""
    try:
        body_message = (
            f"🚨 AI Doorbell Alert! 🚨\n"
            f"Visitor: {visitor_name}\n"
            f"Emotion: {emotion}\n"
            f"Time: {timestamp.strftime('%H:%M:%S')}"
        )
        
        message = client.messages.create(
            to=TARGET_PHONE_NUMBER,
            from_=TWILIO_NUMBER,
            body=body_message
        )
        print(f"SMS alert sent successfully (SID: {message.sid})")
    except Exception as e:
        print(f"SMS failed to send. Twilio Error: {e}")

# ====================================================================
# PHASE 3: FLASK STREAMING & WEB TRIGGERS
# ====================================================================

def get_camera():
    """Initializes and returns the global camera object."""
    global camera_global
    if camera_global is None:
        camera_global = cv2.VideoCapture(CAMERA_INDEX)
        if not camera_global.isOpened():
            raise IOError("Cannot open webcam")
    return camera_global

def generate_frames():
    """Reads camera, and yields JPEG frames for streaming (MJPEG)."""
    camera = get_camera()
    
    while True:
        success, frame = camera.read()
        if not success:
            break
        
        cv2.putText(frame, "STATUS: Live Feed", (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
        
        ret, buffer = cv2.imencode('.jpg', frame)
        frame_bytes = buffer.tobytes()

        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')
        
        time.sleep(0.03)

# --- FLASK ROUTES ---

@app.route('/')
def dashboard():
    """Serves the main HTML page containing the video stream and results area."""
    return render_template('live_dashboard.html')

@app.route('/video_feed')
def video_feed():
    """Streams the live video feed from the camera."""
    return Response(generate_frames(), 
                    mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route('/trigger_scan', methods=['POST'])
def trigger_scan():
    """Handles the 'Scan Visitor' button click, runs AI analysis, and logs."""
    
    camera = get_camera()
    success, frame = camera.read()
    
    if success:
        current_time = datetime.now()
        timestamp_str = current_time.strftime("%Y%m%d_%H%M%S")
        image_filename = f"{timestamp_str}.jpg"
        log_image_path = os.path.join(IMAGE_LOG_PATH, image_filename)
        
        face_locations = face_recognition.face_locations(frame)
        
        if face_locations:
            face_encoding = face_recognition.face_encodings(frame, face_locations)[0]
            name = recognize_visitor(face_encoding)
            emotion = detect_emotion(frame)
            
            cv2.imwrite(log_image_path, frame)
            update_summary_log(current_time, name, emotion, image_filename)
            send_sms_alert(name, emotion, current_time)

            return jsonify({'status': 'success', 
                            'visitor': name, 
                            'emotion': emotion, 
                            'timestamp': current_time.strftime("%H:%M:%S"),
                            'image_url': f"/{log_image_path}"})
        
        else:
            cv2.imwrite(log_image_path, frame)
            update_summary_log(current_time, "No Face Detected", "N/A", image_filename)
            send_sms_alert("No Face Detected", "N/A", current_time)
            return jsonify({'status': 'success', 
                            'visitor': 'No Face Detected', 
                            'emotion': 'N/A', 
                            'timestamp': current_time.strftime("%H:%M:%S"),
                            'image_url': f"/{log_image_path}"})

    return jsonify({'status': 'error', 'message': 'Camera failed to capture frame.'})


if __name__ == '__main__':
    # Ensure necessary folders exist
    if not os.path.exists('logs'): os.makedirs('logs')
    if not os.path.exists('static'): os.makedirs('static')
    
    print("Starting Flask Server...")
    app.run(host='0.0.0.0', debug=True, threaded=True, port=5000)