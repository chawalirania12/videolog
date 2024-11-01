import socketio
import time

# Create a Socket.IO client
sio = socketio.Client()

# Define the server URL
# SERVER_URL = 'http://192.168.1.16:5555'
SERVER_URL = 'http://app.taskflow.cloud:5555'

# Wait for the connection to be established
@sio.event
def connect():
    print("Connected to server")
    # Example joint positions to send
    joint_positions = {
        "head": {"x": 250, "y": 90},
        "left_shoulder": {"x": 220, "y": 150},
        "right_shoulder": {"x": 280, "y": 150},
        "left_elbow": {"x": 200, "y": 150},
        "right_elbow": {"x": 300, "y": 150},
        "left_hand": {"x": 175, "y": 150},
        "right_hand": {"x": 325, "y": 150},
        "left_hip": {"x": 220, "y": 250},
        "right_hip": {"x": 280, "y": 250},
        "left_knee": {"x": 220, "y": 350},
        "right_knee": {"x": 280, "y": 350},
        "left_foot": {"x": 220, "y": 450},
        "right_foot": {"x": 280, "y": 450}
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
