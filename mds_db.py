###############################################################################
#
# Filename: mds_db.py
# Author: Jose R. Ortiz
#
# Student Prokect Author: Yadiel Mercado Rivera
# Description:
#   MySQL support library for the DFS project. Database info for the 
#       metadata server.
#

import sqlite3

class mds_db:

    def __init__(self, db_name):
        self.c = None
        self.db_name = db_name
        self.conn = None
    
    def Connect(self):
        """Connect to the database file"""
        try:
            self.conn = sqlite3.connect(self.db_name)
            self.c = self.conn.cursor()
            self.conn.isolation_level = None
            return 1
        except:
            return 0

    def Close(self):
        """Close cursor to the database"""
        try:
            #self.conn.commit()
            self.c.close()     
            return 1
        except:
            return 0
    
    def AddDataNode(self, address, port):
        """Adds new data node to the metadata server
           Receives IP address and port 
           I.E. the information to connect to the data node.
           A known node that was marked inactive by FreshStart() is made active
           again, keeping its id so its stored blocks can still be found.
           Returns 0 if the node is already active.
        """
        query = """insert into dnode (address, port, active) values ("%s", %s, 1)""" % (address, port)
        try:
            self.c.execute(query)
            return self.c.lastrowid 
        except sqlite3.IntegrityError as e: 
            if "unique" in str(e).lower():
                query = """update dnode set active=1 where address="%s" and port=%s and active=0""" % (address, port)
                self.c.execute(query)
                return self.c.rowcount
            else:
                raise
            
    def CheckNode(self, address, port):
        """Check if node is in database and returns name, address, port
           for connection.
        """
        query = """select nid from dnode where address="%s" and port=%s""" % (address, port)
        try:
            self.c.execute(query)
        except:
            return None
        result = self.c.fetchone()
        if result:
            return result[0]
        return None

    def GetDataNodes(self):
        """Returns a list of active data node tuples (address, port).  Usefull to know to which 
           datanodes chunks can be send.
        """
        query = """select address, port from dnode where active=1"""
        self.c.execute(query)
        return self.c.fetchall()

    def FreshStart(self):
        """Marks all data nodes as inactive. This is my solution for a particular
        problem with lingering datanodes still being registered after closing all nodes and
        re-running the tests again at another day or time. The nodes aren't deleted because
        the blocks of stored files still refer to them."""

        try:
            self.c.execute("""update dnode set active=0""")
        except sqlite3.OperationalError as e:
            if "no such column" not in str(e).lower():
                raise
            # Database made before the active column existed. New columns start at 0 (inactive).
            self.c.execute("""alter table dnode add column active INTEGER NOT NULL DEFAULT 0""")

    def InsertFile(self, fname, fsize):
        """Create the inode attributes.  For this project the name of the
           file and its size.
        """
        query = """insert into inode (fname, fsize) values ("%s", %s)""" % (fname, fsize)
        try:
            self.c.execute(query)
            return 1
        except:
            return 0
    
    def GetFileInfo(self, fname):
        """Given a filename, if the file is stored in DFS
           return its filename id and fsize.  Internal use only.
           Does not have to be accessed from the metadata server.
        """
        query = """select fid, fsize from inode where fname="%s" """ % fname
        try:
            self.c.execute(query)
            result = self.c.fetchone()
            return result[0], result[1]
        except:
            return None, None

    def GetFiles(self):
        """Returns the attributes of the files stored in the DFS"""
        """File Name and Size"""
        query = """select fname, fsize from inode where 1""" 
        self.c.execute(query)    
        return self.c.fetchall()

    def AddBlockToInode(self, fname, blocks):
        """Once the Inode was created with the file's attribute
           and the data copied to the data nodes.  The inode is 
           updated to point to the data blocks. So this function receives
           the filename and a list of tuples with (node id, chunk id)
        """
        fid, dummy1 = self.GetFileInfo(fname) 
        if not fid:
            return None
        for address, port, chunkid in blocks:
            nid = self.CheckNode(address, port)
            if nid:
                query = """insert into block (nid, fid, cid) values (%s, %s, "%s")""" % (nid, fid, chunkid)
                self.c.execute(query)
            else:
                return 0 
        return 1

    def GetFileInode(self, fname):
        """Knowing the file name this function return the whole Inode information
           I.E. Attributes and the list of data blocks with all the information to access 
           the blocks (node name, address, port, and the chunk of the file).
        """
        fid, fsize = self.GetFileInfo(fname)
        if not fid:
            return None, None
        query = """select address, port, cid from dnode, block where dnode.nid = block.nid and block.fid=%s order by block.bid""" % fid
        self.c.execute(query)
        return fsize, self.c.fetchall()
