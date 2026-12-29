# README.txt - CCOM4017: Operating Systems
# Student Name - Yadiel Mercado Rivera

-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-= FILE HIERARCHY =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-  

├── meta-data.py   # Metadata Server implementation
├── data-node.py   # Data Node Server implementation
├── ls.py          # List Client implementation
├── copy.py        # Copy Client (Upload/Download) implementation
├── Packet.py      # Serialization/Deserialization library
├── mds_db.py      # Database interface library
└── createdb.py    # Database initialization script



 =-> All implementations make use of a helper class Packet that 
 facilitates the creation, encoding to bytes, and decoding of network 
 messages between the servers and clients. The Metadata server also relies on 
 mds_db.py to interact with the SQLite database for persistent storage.

-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-= meta-data.py =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=- 
=-> USAGE: #python meta-data.py <port>

	- The Metadata Server acts as the central brain of the DFS. It employs a 
	socket to listen for incoming requests on five specific commands:
	"reg" (register a data node), "list" (return available files), "put"
	(allocate space for a new file), "get" (retrieve block locations for a file),
	and "dblks" (confirm block storage). On startup, it automatically marks
	all data nodes in the database as inactive to prevent "Ghost Node" connection
	errors, ensuring that only nodes registered since then are used for new files. A
	node becomes active again when it registers, so its stored files are kept. If the
	Metadata Server is restarted, the data nodes must be restarted too, though
  this was done purely for testing purposes and doesn't affect the project's evaluation.

-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-= data-node.py =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-
=-> USAGE: #python data-node.py <server address> <port> <data path> <metadata port>

	- The Data Node is the main storage of the project. It first performs a
	handshake with the Metadata Server to register its IP and Port and then
	listens for two main commands: "put" and "get". When receiving a "put"
	request, it accepts a raw stream of data bytes, writes it to a specific path
  inside its designated data directory, and returns a unique UUID (Block ID) to the client. 
  When receiving a "get" request, it locates the file by that Block ID and streams the bytes 
  back to the client.

-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-= ls.py =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=- 
=-> USAGE: #python ls.py <server>:<port>

	- The List Client connects to the Metadata Server and requests a directory
	listing. It decodes the response containing file attributes and prints
	them in the format "Filename Size bytes", as specified in project instructions.

-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-= copy.py =-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=- 
=-> USAGE (Upload):   #python copy.py <source file> <server>:<port>:<dfs file path>
=-> USAGE (Download): #python copy.py <server>:<port>:<dfs file path> <destination file>

	- The Copy Client handles the logic for transferring files to and from the
	DFS.
	
	  a) copyToDFS (Upload): Checks if the source file exists, then asks the
	  Metadata Server for a list of active nodes. Then, it calculates a split size
	  and iterates through the nodes, sending a chunk of the file to each. It also handles
    the leftover bytes case to ensure the last node receives any leftover data. Finally, 
    it collects the Block IDs returned by the nodes and registers the file in the 
    Metadata Server.

	  b) copyFromDFS (Download): Asks the Metadata Server for the block list
	  of a target file. It iterates through the list, connects to the specific 
    Data Node holding each chunk, and sends the binary data directly into the 
    local destination file, thus reassembling the distributed file again for the client.



REFERENCES:

1. https://www.geeksforgeeks.org/python/get-file-size-in-bytes-kb-mb-and-gb-using-python/
2. https://www.geeksforgeeks.org/python/check-if-a-file-exists-in-python/
3. https://docs.python.org/3/library/os.path.html
4. FreshStart() Function was created after a conversation about the error with a few
classmates, though after the fact, one of them let me know that the project was made to
be restarted whenever you want to run tests, meaning you clear the database and create it again, thus 
making it useless in actual practice.
5. Special thanks to the professor for the amazing skeleton which gave me everything I needed in order
to make the DFS functional.