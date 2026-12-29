###############################################################################
#
# Filename: data-node.py
# Original Skeleton Author: Jose R. Ortiz
#
# Student Project Author: Yadiel Mercado Rivera
# Description:
#   Data node server for the DFS.
#

from Packet import *

import sys
import socket
import socketserver
import uuid
import os.path

def usage():
    print("""Usage: python %s <server> <port> <data path> <metadata port,default=8000>""" % sys.argv[0]) 
    sys.exit(0)


def register(meta_ip, meta_port, data_ip, data_port):
    """Creates a connection with the metadata server and
       register as data node
    """

    # Establish connection
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.connect((meta_ip, meta_port))
    
    # I maintain the try/finally interactions throughout all code.

    # First, we prepare a packet object and a loop to run to wait for the server response.
    # Then we attempt to register the data node in the metadata server for later access. 
    # Once we're done, we close the socket.
    try:
        response = "NAK"
        sp = Packet()
        while response == "NAK":
            sp.BuildRegPacket(data_ip, data_port)
            sock.sendall(sp.getEncodedPacket())
            response = sock.recv(1024).decode('utf-8')

            if response == "DUP":
                print("Duplicate Registration")

            if response == "NAK":
                print("Registration ERROR")

    finally:
        sock.close()
    

class DataNodeTCPHandler(socketserver.BaseRequestHandler):

    def handle_put(self, p):

        """Receives a block of data from a copy client, and 
           saves it with an unique ID.  The ID is sent back to the
           copy client.
        """

        # First, we get the file name and size using the recieved packet. 
        fname, fsize = p.getFileInfo()

        self.request.sendall(b"OK")

        # Generates an unique block id.
        # Open the file for the new data block.
        # Recieve the data block.
        
        # We initiate a data variable for usage later when we write the data into a file
        # and a byte counter to keep track of the total length of data thats being written in.
        data = None
        total_bytes = 0
        blockid = str(uuid.uuid1()) # We create the unique block's ID.
        fpath = os.path.join(DATA_PATH, blockid) # We get the path via the global variable in main.
        f = open(fpath, "wb")
        while total_bytes != fsize:
            data = self.request.recv(fsize)
            f.write(data)
            total_bytes += len(data)
        f.close()
        # Send the block id back
        self.request.sendall(blockid.encode('utf-8'))

    def handle_get(self, p):
        # Most of the original comments perfectly describe everything being done here,
        # as they were used to build the code to begin with.
        
        # Get the block id from the packet and the file path by joining it together with the ID.
        blockid = p.getBlockID()
        fpath = os.path.join(DATA_PATH, blockid) 

        # Read the file with the block id data
        f = open(fpath, "rb")

        # Send it back to the copy client.
        self.request.sendall(f.read())
        f.close()

    def handle(self):
        msg = self.request.recv(1024)
        print("Received:", msg)

        p = Packet()
        p.DecodePacket(msg)

        cmd = p.getCommand()
        if cmd == "put":
            self.handle_put(p)

        elif cmd == "get":
            self.handle_get(p)
        

if __name__ == "__main__":

    META_PORT = 8000
    if len(sys.argv) < 4:
        usage()

    try:
        HOST = sys.argv[1]
        PORT = int(sys.argv[2])
        DATA_PATH = sys.argv[3]

        if len(sys.argv) > 4:
            META_PORT = int(sys.argv[4])

        if not os.path.isdir(DATA_PATH):
            print("Error: Data path %s is not a directory." % DATA_PATH)
            usage()
    except:
        usage()


    register("localhost", META_PORT, HOST, PORT)
    server = socketserver.TCPServer((HOST, PORT), DataNodeTCPHandler)
    print("Data Node running on %s:%s..." % (HOST, PORT))
    server.serve_forever()
