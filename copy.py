###############################################################################
#
# Filename: copy.py
# Author: Jose R. Ortiz
#
# Student Project Author: Yadiel Mercado Rivera
# Description:
# 	Copy client for the DFS
#
#

import socket
import sys
import os.path
from Packet import *

def usage():
    print("""Usage:\n\tFrom DFS: python %s <server>:<port>:<dfs file path> <destination file>\n\tTo   DFS: python %s <source file> <server>:<port>:<dfs file path>""" % (sys.argv[0], sys.argv[0]))
    sys.exit(0)

def copyToDFS(address, fname, path):
    """ Contact the metadata server to ask to copu file fname,
        get a list of data nodes. Open the file in path to read,
        divide in blocks and send to the data nodes. 
    """

    # Step 1: First check if the file exists before establishing any connections.

    # Fill code
    if not os.path.exists(path):
        print("File not found")
        return

    # Step 2: Now that the file does exist, we get to establish connection with the metadata server.

    fsize = os.path.getsize(path)
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.connect(address)

    # Step 3: Create a Put packet with the fname and the length of the data,
    # and sends it to the metadata server and we await the response of a list of data-nodes.

    # Fill code
    node_list = []
    try:
        response = "NAK"
        pkt = Packet()
        while response == "NAK":
            pkt.BuildPutPacket(fname, fsize)
            sock.sendall(pkt.getEncodedPacket())
            response = sock.recv(1024).decode('utf-8')

            if response == "DUP":
                print("Duplicate file")
                return
            
            if response != "NAK":
                pkt.DecodePacket(response)
                node_list = pkt.getDataNodes()

    finally:
        sock.close()

    # Step 3.5: Sanity checks if there are data-nodes available, to avoid division by 0 
    if not node_list:
        return

    # Step 4: We calculate how the file will be divided between each data node and create a list that will
    #           Hold the unique ID and each individual data node IP and Port where that can be found.
    block_size = fsize // len(node_list)
    block_ids = []

    with open(path, "rb") as f:
        for i, (nIP, nP) in enumerate(node_list):
            # EDGE CASE: If we always only read block_size, we could sometimes have missing bytes. So to 
            # circumvent this, if we're sending this to the last data node, just send whatever is left.
            if i == len(node_list) - 1: 
                data = f.read()
            else:
                data = f.read(block_size) # Read only the limit we calculated to send it equitatively.
            
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.connect((nIP, nP))
            try:
                pkt.BuildPutPacket(fname, len(data))
                sock.sendall(pkt.getEncodedPacket())
                response = sock.recv(1024).decode('utf-8')

                if response == "OK":
                    sock.sendall(data)
                    block_id = sock.recv(1024).decode('utf-8')
                    block_ids.append((nIP, nP, block_id)) # Append this instance's UUID and node IP and port.
            finally:
                sock.close()

    # Step 5: Notify the metadata server where the blocks are saved for registration.

    # Fill code
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.connect(address)
    try:
        response = "NAK"
        pkt = Packet()
        while response == "NAK":
            pkt.BuildDataBlockPacket(fname, block_ids)
            sock.sendall(pkt.getEncodedPacket())
            response = sock.recv(1024).decode('utf-8')
            
            if response == "ACK":
                print("Success")
    finally:
        sock.close()
    
def copyFromDFS(address, fname, path):
    """ Contact the metadata server to ask for the file blocks of
        the file fname.  Get the data blocks from the data nodes.
        Saves the data in path.
    """

    # Step 1: Contact the metadata server to ask for information of fname.
    #         We send a Get packet and await the response containing the list of blocks.
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.connect(address)
    try:
        response = "NAK"
        pkt = Packet()
        while response == "NAK":
            pkt.BuildGetPacket(fname)
            sock.sendall(pkt.getEncodedPacket())
            response = sock.recv(1024).decode('utf-8')
            if response == "NFOUND":
                print("File not found in database.\n")
                return
            elif response != "NAK":
                pkt.DecodePacket(response)
                break
    finally:
        sock.close()

    # Step 2: Retrieve the list of data nodes and block IDs from the packet.
    dblocks = pkt.getDataNodes()
    print(f"Downloading {fname} from our Metadata Server...\n")

    # Step 3: Iterate through the list of blocks. Connect to each data node individually,
    #         request the specific block via its ID, and write the received bytes directly to the file.
    with open(path, "wb") as file:
        for i, (nIP, nP, bID) in enumerate(dblocks):
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.connect((nIP, nP))
            print(f"Downloading part {i+1} from {nIP}:{nP}\n")
            try:
                pkt.BuildGetDataBlockPacket(bID)
                sock.sendall(pkt.getEncodedPacket())
                
                # Step 4: Receive the raw data stream in chunks and write to disk until connection closes.
                while True:
                    response = sock.recv(1024) # Since we need RAW data, we can't decode it here.
                    if not response: break
                    file.write(response) # 
                print("File downloaded and written succesfully, on to the next.\n")
            finally:
                sock.close()
    print(f"Done, file has been copied to {path}\n")

if __name__ == "__main__":
#	client("localhost", 8000)
    if len(sys.argv) < 3:
        usage()

    file_from = sys.argv[1].split(":")
    file_to = sys.argv[2].split(":")

    if len(file_from) > 1:
        ip = file_from[0]
        port = int(file_from[1])
        from_path = file_from[2]
        to_path = sys.argv[2]

        if os.path.isdir(to_path):
            print("Error: path %s is a directory.  Please name the file." % to_path)
            usage()

        copyFromDFS((ip, port), from_path, to_path)

    elif len(file_to) > 2:
        ip = file_to[0]
        port = int(file_to[1])
        to_path = file_to[2]
        from_path = sys.argv[1]

        if os.path.isdir(from_path):
            print("Error: path %s is a directory.  Please name the file." % from_path)
            usage()

        copyToDFS((ip, port), to_path, from_path)


