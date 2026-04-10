# 🔔 AI Doorbell with Visitor Summary

An intelligent doorbell system that uses **Artificial Intelligence and Computer Vision** to detect visitors, capture their images, and send real-time notifications with a summarized log.

---

## 📌 Overview

The **AI Doorbell with Visitor Summary** is a smart security solution designed to automate visitor monitoring. It uses a camera to detect motion and human presence, captures images, and notifies the user with relevant details.

This project demonstrates the practical use of **AI in real-world surveillance systems**.

---

## 🚀 Key Features

- 🎥 Real-time visitor detection using webcam
- 🧠 AI-based human detection (Computer Vision)
- 📸 Automatic image capture
- 📝 Visitor activity summary generation
- 📩 SMS alerts using Twilio API
- 🕒 Timestamp-based logging system
- 🔒 Enhances home/office security

---

## 🛠️ Tech Stack

### 👨‍💻 Programming Language
- Python

### 📚 Libraries & Frameworks
- OpenCV (for image processing)
- NumPy (for numerical operations)
- TensorFlow / Keras *(if used for model)*
- Flask / FastAPI *(optional for deployment)*

### 🔌 Tools & APIs
- Twilio API (for SMS notifications)
- Git & GitHub
- VS Code

---

## 📂 Project Structure
AI-Doorbell-With-Visitor-Summary/
│
├── models/ # Trained ML models
├── images/ # Captured visitor images
├── logs/ # Visitor logs and summaries
├── app.py # Main application file
├── detect.py # Detection logic
├── notify.py # Notification (Twilio)
├── requirements.txt # Project dependencies
└── README.md # Documentation


---

## ⚙️ Installation & Setup

### 1. Clone the Repository
```bash
git clone https://github.com/your-username/AI-Doorbell-With-Visitor-Summary.git
cd AI-Doorbell-With-Visitor-Summary
2. Install Dependencies
pip install -r requirements.txt

3. Configure Twilio (Optional)
Create an account on Twilio
Get your Account SID and Auth Token
Add them in notify.py

▶️ How to Run
python main_doorbell.py

After running:

Webcam will start
Visitors will be detected automatically
Images will be saved
Notifications will be sent (if configured)

🧠 Working Principle
The system continuously captures video through a camera
Each frame is processed using OpenCV
AI model detects human presence
On detection:
Image is captured
Time is recorded
Summary is generated
Notification is sent to the user

📊 Applications
🏠 Smart Home Security System
🏢 Office Entry Monitoring
🔐 Restricted Area Surveillance
📹 Automated Visitor Logging

🔮 Future Enhancements
Face Recognition (Identify known/unknown persons)
Cloud Storage Integration
Mobile Application Support
Live Video Streaming Dashboard
Voice Assistant Integration
🤝 Contributing

Contributions are welcome!

Steps:

Fork the repository
Create a new branch (feature-name)
Commit your changes
Push to your branch
Create a Pull Request

📜 License

This project is licensed under the MIT License.

👨‍💻 Author

Aakash Singh
B.Tech Student | AI/ML Enthusiast

⭐ Support

If you found this project useful, please give it a ⭐ on GitHub!
