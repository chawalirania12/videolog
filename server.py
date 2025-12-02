from flask import Flask, render_template
from flask_socketio import SocketIO, emit
# from flask_cors import CORS

app = Flask(__name__)
# CORS(app)
#socketio = SocketIO(app)
socketio = SocketIO(app, cors_allowed_origins="*")

@app.route('/')
def index():
    return render_template('babylon.html')
    # return render_template('st1.html')
    # return render_template('3d.html')

@socketio.on('update_joints')
def handle_joint_update(data):
    emit('joint_update', data, broadcast=True)

if __name__ == '__main__':
    socketio.run(app, host='0.0.0.0', port=5555, allow_unsafe_werkzeug=True)
