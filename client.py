import socketio
import time

# Create a Socket.IO client
sio = socketio.Client()

# Define the server URL
SERVER_URL = 'http://192.168.1.16:5000'  # Change if your server is on a different host or port

# Wait for the connection to be established
@sio.event
def connect():
    print("Connected to server")
    # Send joint positions right after connecting
    # joint_positions = {
    #     "head": {"x": 250, "y": 90},  # Move head slightly up
    #     "left_shoulder": {"x": 220, "y": 150},  # Move left shoulder
    #     "right_shoulder": {"x": 280, "y": 150},  # Move right shoulder
    #     "left_elbow": {"x": 200, "y": 200},  # Move left elbow
    #     "right_elbow": {"x": 300, "y": 200},  # Move right elbow
    #     "left_hand": {"x": 175, "y": 250},  # Move left hand
    #     "right_hand": {"x": 325, "y": 250},  # Move right hand
    #     "left_hip": {"x": 220, "y": 250},  # Move left hip
    #     "right_hip": {"x": 280, "y": 250},  # Move right hip
    #     "left_knee": {"x": 220, "y": 350},  # Move left knee
    #     "right_knee": {"x": 280, "y": 350},  # Move right knee
    #     "left_foot": {"x": 220, "y": 450},  # Move left foot
    #     "right_foot": {"x": 280, "y": 450}   # Move right foot
    # }

    joint_positions = {
    "head": {"x": 250, "y": 90},  # Move head slightly up
    "left_shoulder": {"x": 220, "y": 150},  # Move left shoulder
    "right_shoulder": {"x": 280, "y": 150},  # Move right shoulder
    "left_elbow": {"x": 200, "y": 150},  # Move left elbow to the same y level
    "right_elbow": {"x": 300, "y": 150},  # Move right elbow to the same y level
    "left_hand": {"x": 175, "y": 150},  # Move left hand to the same y level
    "right_hand": {"x": 325, "y": 150},  # Move right hand to the same y level
    "left_hip": {"x": 220, "y": 250},  # Move left hip
    "right_hip": {"x": 280, "y": 250},  # Move right hip
    "left_knee": {"x": 220, "y": 350},  # Move left knee
    "right_knee": {"x": 280, "y": 350},  # Move right knee
    "left_foot": {"x": 220, "y": 450},  # Move left foot
    "right_foot": {"x": 280, "y": 450}   # Move right foot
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
sio.connect(SERVER_URL)

# Keep the script running to maintain connection
try:
    while True:
        time.sleep(1)
except KeyboardInterrupt:
    sio.disconnect()
