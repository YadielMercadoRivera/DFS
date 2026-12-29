# Distributed File System (DFS)

A small distributed file system written in Python. Files are split into blocks, stored across several data nodes, and put back together when downloaded. A metadata server keeps track of where every block is.

**Author:** Yadiel Mercado Rivera\
**Course:** CCOM4017: Operating Systems

## Files

| File | Description |
| --- | --- |
| `meta-data.py` | Metadata server |
| `data-node.py` | Data node server |
| `ls.py` | List client |
| `copy.py` | Copy client (upload and download) |
| `Packet.py` | Serialization/deserialization library |
| `mds_db.py` | Database interface library |
| `createdb.py` | Database initialization script |

The servers and clients all use the `Packet` helper class to create, encode, and decode network messages. The metadata server also relies on `mds_db.py` to store its data in an SQLite database.

## Quick start

The project only needs Python 3. Run each server in its own terminal, from the project folder.

1. Create the database. This is only needed once.

   ```
   python createdb.py
   ```

2. Start the metadata server.

   ```
   python meta-data.py 8000
   ```

3. Create a folder for each data node, then start the nodes.

   ```
   mkdir node1
   python data-node.py 127.0.0.1 8001 node1 8000
   ```

   ```
   mkdir node2
   python data-node.py 127.0.0.1 8002 node2 8000
   ```

4. Upload a file, list the stored files, and download it again.

   ```
   python copy.py photo.jpg 127.0.0.1:8000:photo.jpg
   python ls.py 127.0.0.1:8000
   python copy.py 127.0.0.1:8000:photo.jpg photo-copy.jpg
   ```

## Components

### Metadata server (`meta-data.py`)

```
python meta-data.py <port>
```

The metadata server acts as the central brain of the DFS. It listens on a socket for five commands:

| Command | Purpose |
| --- | --- |
| `reg` | Register a data node |
| `list` | Return the available files |
| `put` | Allocate space for a new file |
| `get` | Retrieve the block locations of a file |
| `dblks` | Confirm block storage |

On startup, it marks all data nodes in the database as inactive to prevent "Ghost Node" connection errors, so only nodes registered since then are used for new files. A node becomes active again when it registers, so its stored files are kept.

> **Note:** If the metadata server is restarted, the data nodes must be restarted too.

### Data node (`data-node.py`)

```
python data-node.py <server address> <port> <data path> <metadata port>
```

The data node is the main storage of the project. It first registers its IP and port with the metadata server, then listens for two commands:

- **`put`**: accepts a raw stream of bytes, writes it to a file inside its data directory, and returns a unique UUID (the block ID) to the client.
- **`get`**: finds the file with the requested block ID and streams its bytes back to the client.

### List client (`ls.py`)

```
python ls.py <server>:<port>
```

The list client asks the metadata server for a directory listing and prints each file in the format `Filename Size bytes`.

### Copy client (`copy.py`)

The copy client transfers files to and from the DFS.

**Upload** (`copyToDFS`)

```
python copy.py <source file> <server>:<port>:<dfs file path>
```

1. Checks that the source file exists.
2. Asks the metadata server for the list of active nodes.
3. Calculates a split size and sends one chunk of the file to each node. The last node also receives any leftover bytes.
4. Collects the block IDs returned by the nodes and registers them with the metadata server.

**Download** (`copyFromDFS`)

```
python copy.py <server>:<port>:<dfs file path> <destination file>
```

1. Asks the metadata server for the file's block list.
2. Connects to the data node holding each block.
3. Writes the blocks to the destination file in order, reassembling the original.

## References and acknowledgments

- [Get file size in bytes, KB, MB, and GB using Python](https://www.geeksforgeeks.org/python/get-file-size-in-bytes-kb-mb-and-gb-using-python/) (GeeksforGeeks)
- [Check if a file exists in Python](https://www.geeksforgeeks.org/python/check-if-a-file-exists-in-python/) (GeeksforGeeks)
- [`os.path` documentation](https://docs.python.org/3/library/os.path.html) (Python)
- The `FreshStart()` function was created after a conversation about the "Ghost Node" error with a few classmates. One of them later pointed out that the project was meant to be restarted for each test, by clearing the database and creating it again.
- Special thanks to the professor for the amazing skeleton, which gave me everything I needed to make the DFS functional. The original skeleton was written by Jose R. Ortiz.
