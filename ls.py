###############################################################################
#
# Filename: ls.py
# Author: Jose R. Ortiz
# Student Project Author: Yadiel Mercado Rivera
#
# Description:
# 	List client for the DFS
#



import socket
import sys

from Packet import *

def usage():
	print ("""Usage: python %s <server>:<port, default=8000>""" % sys.argv[0]) 
	sys.exit(0)

def client(ip, port):
    # Contacts the metadata server and ask for list of files.
    # I also maintain the try/finally dynamic throughout the whole code when it comes
    # down to socket connections.

    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.connect((ip, port))

    # We try the bread and butter connection loop used in the data-node.py source code.
    # This is the main component of the LS client, it handles the connection to the
    # socket and does the following:
    try:
        response = "NAK"
        pkt = Packet()
        while response == "NAK":
            pkt.BuildListPacket() # Prepares the packet object with a list packet.
            sock.sendall(pkt.getEncodedPacket()) # Sends the packet off to the md server
            response = sock.recv(1024).decode('utf-8') # Recieves the response (hopefully the list)
            if response != "NAK": # Checks if the response isn't NAK so it can verify its contents.
                pkt.DecodePacket(response) # We decode the response in order to be able to read it.
                file_list = pkt.getFileArray() # Extracts the list from the packet.
                if file_list:
                    for fname, fsize in file_list:
                        print(f"{fname} {fsize} bytes\n") # Finally, we print out the list, like 'ls' would.
            else:
                print("Either waiting for response or ERROR") # Error check.
    finally:
        sock.close() # Close socket connection 

if __name__ == "__main__":

	if len(sys.argv) < 2:
		usage()

	ip = None
	port = None 
	server = sys.argv[1].split(":")
	if len(server) == 1:
		ip = server[0]
		port = 8000
	elif len(server) == 2:
		ip = server[0]
		port = int(server[1])

	if not ip:
		usage()

	client(ip, port)
