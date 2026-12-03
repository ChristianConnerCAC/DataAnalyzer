import zmq
import json

# Default
context = zmq.Context()
socket = context.socket(zmq.REQ)
socket.connect("tcp://localhost:5558")

def sendNote(mainProg, item, note):
    sendData = [mainProg, item, note]
    convertedJson = json.dumps(sendData)
    socket.send_string(convertedJson)
    reply = socket.recv_string()
    return json.loads(reply)

# This does a microservice check if it is running so it doesn't freeze.
def checkMicroservice():
    try:
        checkOne = zmq.Context()
        checkTwo = checkOne.socket(zmq.REQ)
        checkTwo.setsockopt(zmq.RCVTIMEO, 200)
        checkTwo.connect("tcp://localhost:5558")

        checkTwo.send_string(json.dumps(["data", "DataAnalyzer", ""]))
        reply = checkTwo.recv_string()

        checkTwo.close()
        checkOne.term()

        return True
    except zmq.Again:
        # Closes the connection if doesn't respond.
        checkTwo.close()
        checkOne.term()
        return False