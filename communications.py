import json
import zmq

# Small Microservice Communication
# Statistics getting those values.
def communicationsOut(tableStored):

    # Holds the values being needed.
    sentOut = {
        "values": tableStored,
        "stats": ["mean", "median", "mode", "max", "min", "unique"]
    }

    # converts into json.
    # Then creates the connection.
    convertedJSON = json.dumps(sentOut)
    context = zmq.Context()
    socket = context.socket(zmq.REQ)
    socket.connect("tcp://localhost:5556")
    socket.send_string(convertedJSON)
    recJSON = socket.recv_string()
    convertedJSON = json.loads(recJSON)
    socket.close()
    context.term()
    return convertedJSON

# This does a microservice check if it is running so it doesn't freeze.
def checkMicroservice():
    try:
        checkOne = zmq.Context()
        checkTwo = checkOne.socket(zmq.REQ)
        checkTwo.setsockopt(zmq.RCVTIMEO, 200)
        checkTwo.connect("tcp://localhost:5556")

        testData = {
            "values": [1,2,3],
            "stats": ["mean"]
        }

        checkTwo.send_string(json.dumps(testData))
        reply = checkTwo.recv_string()

        checkTwo.close()
        checkOne.term()

        return True
    except zmq.Again:
        # Closes the connection if doesn't respond.
        checkTwo.close()
        checkOne.term()
        return False