import socketio
import time

# Create a Socket.IO client
sio = socketio.Client()

# Define the server URL
# SERVER_URL = 'http://192.168.3.96:5555'
SERVER_URL = 'http://app.taskflow.cloud:5555'
# SERVER_URL = 'https://c977-197-3-251-29.ngrok-free.app'

# Wait for the connection to be established
@sio.event
def connect():
    print("Connected to server")
    # Example joint positions to send, now with z-coordinates
    joint_positions = {
        "head": {"x": 250, "y": 90, "z": 100},
        "left_shoulder": {"x": 220, "y": 150, "z": 0},
        "right_shoulder": {"x": 280, "y": 150, "z": 0},
        "left_elbow": {"x": 200, "y": 150, "z": 0},
        "right_elbow": {"x": 300, "y": 150, "z": 0},
        "left_hand": {"x": 175, "y": 150, "z": 0},
        "right_hand": {"x": 325, "y": 150, "z": 0},
        "left_hip": {"x": 220, "y": 250, "z": 0},
        "right_hip": {"x": 280, "y": 250, "z": 0},
        "left_knee": {"x": 220, "y": 350, "z": 0},
        "right_knee": {"x": 280, "y": 350, "z": 0},
        "left_foot": {"x": 220, "y": 450, "z": 0},
        "right_foot": {"x": 280, "y": 450, "z": 0}
    }

    # Send the joint positions
    send_joint_positions(joint_positions)

# Function to send joint positions
def send_joint_positions(joint_positions):
    # Emit the 'update_joints' event with the joint positions data
    sio.emit('update_joints', joint_positions)
    print("Joint positions sent:", joint_positions)

# Event for disconnection
@sio.event
def disconnect():
    print("Disconnected from server")

# Connect to the server
try:
    sio.connect(SERVER_URL)
    print("Attempting to connect to the server...")
except socketio.exceptions.ConnectionError as e:
    print("Connection error: {}".format(e))

# Keep the script running to maintain connection
try:
    while True:
        time.sleep(1)
except KeyboardInterrupt:
    sio.disconnect()
