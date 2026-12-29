###############################################################################
#
# Filename: meta-data.py
# Original Skeleton Author: Jose R. Ortiz
# Student Project Author: Yadiel Mercado Rivera
#
# Description:
#   MySQL support library for the DFS project. Database info for the 
#       metadata server.
#
# Updated to Python3 and code succesfully filled to make this a working DFS.

from mds_db import *
from Packet import *
import sys
import socketserver

def usage():
    print("""Usage: python %s <port, default=8000>""" % sys.argv[0]) 
    sys.exit(0)


class MetadataTCPHandler(socketserver.BaseRequestHandler):

    def handle_reg(self, db, p):
        """Register a new client to the DFS  ACK if successfully REGISTERED
            NAK if problem, DUP if the IP and port already registered
        """

        # First I followed the original try/except concept on all code.
        # We use the Packet class's getAddr() and getPort() to get the address and port of a new client on the database.
        try:
            if db.AddDataNode(p.getAddr(), p.getPort()):
                self.request.sendall(b"ACK") 
            else:
                self.request.sendall(b"DUP")
        except:
            self.request.sendall(b"NAK") # For errors

    def handle_list(self, db):
        """Get the file list from the database and send list to client"""
        try:
            # Simple list handler that creates a Packet object and a file_list built from the
            # information found on the database. Then we use the BuildListResponse() member function
            # to prepare to pass on the list as an encoded packet on to the client.
            pkt = Packet()
            file_list = db.GetFiles()
            pkt.BuildListResponse(file_list)
            self.request.sendall(pkt.getEncodedPacket())

        except:
            self.request.sendall(b"NAK") # For errors   

    def handle_put(self, db, p):
        """Insert new file into the database and send data nodes to save
           the file.
        """
           
        # The put handler which takes charge of when the copy client wishes to upload
        # a new file into the database. First it retrieves the name and size of the file 
        # via the Packet p using member function getFileInfo(). Then it checks if it can 
        # InsertFile(), to which if it succeeds, it does so then prepares a packet with 
        # BuildPutResponse(), which sends the data nodes of this file back to the client.
        # The if statement fails when the file already exists in the database.
        info = p.getFileInfo()
    
        if db.InsertFile(info[0], info[1]): 
            # Fill code
            pkt = Packet()
            nodes = db.GetDataNodes()
            pkt.BuildPutResponse(nodes)
            self.request.sendall(pkt.getEncodedPacket())
            
        else:
            self.request.sendall(b"DUP")
    
    def handle_get(self, db, p):
        """Check if file is in database and return list of
            server nodes that contain the file.
        """

        # Fill code to get the file name from packet and then 
        # get the fsize and array of metadata server

        # As the original comments state, first we get the file name from the packet
        # and then we get the list of nodes of the file using GetFileInode(fname).
        fname = p.getFileName()
        
        fsize, db_list = db.GetFileInode(fname) # Gets list of nodes holding this file's data

            # Since GetFileInode() returns none if it didn't find the file, then this block ONLY
            # runs when a file exists. Which means we can BuildGetResponse() with the INode list
            # and the file size and send this list to the client that asked for it.
        if fsize:
            # Fill code
            p.BuildGetResponse(db_list, fsize)
            self.request.sendall(p.getEncodedPacket())

        else:
            self.request.sendall(b"NFOUND")

    def handle_blocks(self, db, p):
        """Add the data blocks to the file inode"""

        # Fill code to get file name and blocks from
        # packet

        # Again, we get the fname and file blocks by using Packet member functions getFileName and 
        # getDataBlocks() (Not to be confused with getDataNodes() which returns SERVERS not BLOCKS)
        fname = p.getFileName()
        fblocks = p.getDataBlocks()
    
        # Fill code to add blocks to file inode
        # The function from the mds_db.py AddBlockToInode() takes care of this for us, if it fails,
        # it means the file doesn't exist OR the supposed DataNode that holds it doesn't.
        # In the ideal case where the file does exist and so does the node, then it adds the blocks 
        # to the file's Inode, where it'll send an ACK byte to the client.
        if db.AddBlockToInode(fname, fblocks):
            self.request.sendall(b"ACK")
        else:
            self.request.sendall(b"NAK")
        pass

        
    def handle(self):

        # Establish a connection with the local database
        db = mds_db("dfs.db")
        db.Connect()

        # Define a packet object to decode packet messages
        p = Packet()

        # Receive a msg from the list, data-node, or copy clients
        msg = self.request.recv(1024)
        print("Received:", msg, type(msg))
        
        # Decode the packet received
        p.DecodePacket(msg)
    

        # Extract the command part of the received packet
        cmd = p.getCommand()

        # Invoke the proper action 
        if   cmd == "reg":
            # Registration client
            self.handle_reg(db, p)

        elif cmd == "list":
            # Client asking for a list of files
            self.handle_list(db)
        
        elif cmd == "put":
            # Client asking for servers to put data
            self.handle_put(db, p)
        
        elif cmd == "get":
            # Client asking for servers to get data
            self.handle_get(db, p)

        elif cmd == "dblks":
            # Client sending data blocks for file
            self.handle_blocks(db, p)


        db.Close()

if __name__ == "__main__":
    HOST, PORT = "", 8000

    if len(sys.argv) > 1:
        try:
            PORT = int(sys.argv[1])
        except:
            usage()

    # Added this to circumvent the problem I had when running tests in different times,
    # When I close datanodes and come back to redo more tests and open another data node,
    # the old data nodes from the previous test would still appear registered on the server
    # even though they weren't and this lead to an error when copy attempted to copy to and from 
    # the DFS. This opens the database and marks the old nodes as inactive to avoid the error.
    # They become active again when they register, so files stored on them are not lost.
    # Though terrible in-practice, it functions perfectly for the project's purposes.
    print("Starting up the Metadata server...clearing up old nodes from last run\n")
    db = mds_db("dfs.db")
    db.Connect()
    db.FreshStart()
    db.Close()

    server = socketserver.TCPServer((HOST, PORT), MetadataTCPHandler)
    print("Metadata Server running on port %s..." % PORT)
    server.serve_forever()
