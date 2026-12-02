import zmq


# Default communication with a timeout so it doesn't freeze
# the main program.
# Every 1000 = 1 second
context = zmq.Context()
socket = context.socket(zmq.REQ)
socket.setsockopt(zmq.RCVTIMEO, 1000)
socket.connect("tcp://localhost:5558")

# We want to check if the microservice is running
# Sends the check to the microservice.
# Awaiting for a response called "ready""
# If not then error handles to keep from freezing.
def checkMicroservice():
    global socket
    
    try:
        socket.send_json({"service": "check"})

        response = socket.recv_json()

        if response["status"] == "ready":
            return True

        else:
            return False

    except zmq.error.ZMQError:
        socket.close()

        socket = context.socket(zmq.REQ)
        socket.setsockopt(zmq.RCVTIMEO, 1000)
        socket.connect("tcp://localhost:5558")

        return False

# Sends two data types to be compared
# Gets the reformatted table.
def reformatTables(tableData, rowCol, symbol):
    socket.send_json({
        "service": "reformat",
        "tableData": tableData,
        "rowCol": rowCol,
        "symbol": symbol
    })

    response = socket.recv_json()

    tableData = response["tableData"]

    return tableData
    