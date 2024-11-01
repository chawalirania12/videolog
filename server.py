from flask import Flask, render_template
from flask_socketio import SocketIO, emit

app = Flask(__name__)
socketio = SocketIO(app)

# Route for serving the main HTML file
@app.route('/')
def index():
    return render_template('stickman.html')  # Update this with your actual HTML file

# Handle incoming joint position updates from Android
@socketio.on('update_joints')
def handle_joint_update(data):
    # Emit the received joint positions to all connected clients
    emit('joint_update', data, broadcast=True)

if __name__ == '__main__':
    socketio.run(app, host='0.0.0.0', port=5000)  # Change host and port as needed
