from pymongo import MongoClient
import pymongo.errors
from bson.objectid import ObjectId
import bson
import pickle
import numpy as np
import socket

import utilities as utils


# Connexion to the DB
# Vérification si "mongodb" est un host connu
try:
    socket.gethostbyname("mongodb")  # Résolution DNS
    # print("TEST1")
    host = "mongodb"
except socket.gaierror:  # Si l'hôte est inconnu
    # print("TEST2")
    host = "127.0.0.1"

# Connexion à MongoDB en locale
username, password, dbname = 'user0', 'pwd0', 'prsa_db'
client = MongoClient('mongodb://%s:%s@%s/%s' % (username, password, host, dbname))

def save_input(runID, json, hash, v):
    """
    @brief Saves the given input values in the collection 'runID' of the DB.
    @param runID is the name of the collection
    @param json is the content of a JSON file as a dictionnary
    @param hash is the hash of the JSON file as a dictionnary
    @param v is a numpy matrix with the values of the potential
    @return nothing
    @warning If the collection is not empty, this function will not work. This should be the function that creates the collection.
    """
    try:
        db = client.prsa_db
        # Creation of the Collection named according to runID
        collection = db[str(runID)]
        # Tests if collection runID exists
        if exist(runID):
            utils.logger.error("Collection %s already exists, please try again with another runID" % str(runID))
            return
        binv = bson.binary.Binary(pickle.dumps(v, protocol = 2)) # Convert numpy array with pickle
        # Add the document to the DB
        document = {"json" : json, "hash" : hash, "V" : binv}
        collection.insert_one(document)
    except pymongo.errors.OperationFailure as e:
        utils.logger.error("ERROR: %s" % (e))
    return

def save_psi(runID, t, rPart, iPart):
    """
    @brief Saves the given values about psi in the collection 'runID' of the DB.
    @param runID is the name of the collection
    @param t, the time 
    @param rPart, the reel part of psi at time t
    @param iPart, the imaginary part of psi at time t
    @return nothing
    """
    try:
        db = client.prsa_db
        # Creation of the Collection named according to runID
        collection = db[str(runID)]
        abs_psi = np.sqrt(rPart**2 + iPart**2) # Calculate the absolute value of psi
        binAbs = bson.binary.Binary(pickle.dumps(abs_psi, protocol = 2)) # Convert numpy array with pickle
        binRPart = bson.binary.Binary(pickle.dumps(rPart, protocol = 2)) # Convert numpy array with pickle
        binIPart = bson.binary.Binary(pickle.dumps(iPart, protocol = 2)) # Convert numpy array with pickle
        # Add the document to the DB
        document = {"t" : t, "rPart" : binRPart, "iPart" : binIPart, "abs" : binAbs}
        collection.insert_one(document)
    except pymongo.errors.OperationFailure as e:
        utils.logger.error("ERROR: %s" % (e))
    return

def read_last_psi(runID):
    """
    @brief Reads the last registered value of psi (the one with the maximum value of t)
    @param runID, the name of the collection
    @return t, rPart, iPart where t is the time, rPart is the reel part of psi at time t and iPart is the imaginary part of psi at time t. rPart and iPart are numpy matrixes.
    @warning If the collection runID is empty, the return values are -1
    """
    t = -1
    rPart = -1
    iPart = -1
    abs_psi = -1
    try:
        db = client.prsa_db
        # Reading the Collection named according to runID
        collection = db[str(runID)]
        # Verify if collection runID exists
        if not exist(runID):
            utils.logger.error("Empty collection")
            return -1, -1, -1, -1
        # Find the values of t, rPart, iPart with the greatest value of t
        for res in collection.find(limit=1).sort('t', pymongo.DESCENDING):
            t = res["t"]
            rPart = pickle.loads(res["rPart"])
            iPart = pickle.loads(res["iPart"])
            abs_psi = pickle.loads(res["abs"])
    except pymongo.errors.OperationFailure as e:
        utils.logger.error("ERROR: %s" % (e))
    return t, rPart, iPart, abs_psi

def read_input(runID):
    """
    @brief Reads the input values
    @param runID, the name of the collection
    @return json, hash, v where json is a dictionnary with the content of the original JSON file, hash is the hash of json and v is a numpy matrix with the values of the potential
    @warning If the collection runID is empty, the return values are -1
    """
    json = -1
    hash = -1
    v = -1
    try:
        db = client.prsa_db
        # Reading the Collection named according to runID
        collection = db[str(runID)]
        # Verify if collection runID exists
        if not exist(runID):
            utils.logger.error("Empty collection")
            return -1, -1, -1
        # Find the document that contains the .json, the hash and the potential and return them
        for res in collection.find({'hash': {"$gt": ""}}, limit=1):
            json = res["json"]
            hash = res["hash"]
            v = pickle.loads(res["V"])
    except pymongo.errors.OperationFailure as e:
        utils.logger.error("ERROR: %s" % (e))
    return json, hash, v

def read_psi(runID, t):
    """
    @brief Reads the registered value of psi at time t
    @param runID, the name of the collection
    @return rPart, iPart where rPart is the reel part of psi at time t and iPart is the imaginary part of psi at time t. rPart and iPart are numpy matrixes.
    @warning If the collection runID is empty or if there is no value of psi saved at time t, the return values are -1
    """
    rPart = -1
    iPart = -1
    abs_psi = -1
    try:
        db = client.prsa_db
        # Reading the Collection named according to runID
        collection = db[str(runID)]
        # Verify if collection runID exists
        if not exist(runID):
            utils.logger.error("Empty collection")
            return -1, -1, -1
        # Find the values of rPart, iPart at time t
        for res in collection.find({'t' : t}):
            rPart = pickle.loads(res["rPart"])
            iPart = pickle.loads(res["iPart"])
            abs_psi = pickle.loads(res["abs"])
    except pymongo.errors.OperationFailure as e:
        utils.logger.error("ERROR: %s" % (e))
    return rPart, iPart, abs_psi

def read_all_psi(runID):
    """
    @brief Reads all registered value of psi
    @param runID, the name of the collection
    @return a list of dictionnaries {t, rPart, iPart} where t is the time, rPart is the reel part of psi at time t and iPart is the imaginary part of psi at time t. rPart and iPart are numpy matrixes.
    @warning If the collection runID is empty, returns -1
    """
    l = []
    try:
        db = client.prsa_db
        # Reading the Collection named according to runID
        collection = db[str(runID)]
        # Verify if collection runID exists
        if not exist(runID):
            utils.logger.error("Empty collection")
            return -1
        # Find all the values of t, rPart, iPart
        for res in collection.find({'t':{"$gt": 0.}}).sort('t', pymongo.ASCENDING):
            t = res["t"]
            rPart = pickle.loads(res["rPart"])
            iPart = pickle.loads(res["iPart"])
            abs_psi = pickle.loads(res["abs"])
            l.append({"t": t, "rPart": rPart, "iPart": iPart, "abs": abs_psi})
    except pymongo.errors.OperationFailure as e:
        utils.logger.error("ERROR: %s" % (e))
    return l

def exist(runID):
    res = False
    try:
        db = client.prsa_db
        # Reading the Collection named according to runID
        collection = db[str(runID)]
        # Verify if collection runID exists
        if (collection.count_documents({}) > 0):
            res = True
    except pymongo.errors.OperationFailure as e:
        utils.logger.error("ERROR: %s" % (e))
    return res

def find_parameters(hash_of_parameters):
    """
    @brief Finds if the hash is present in a collection of the database
    @param hash_of_parameters, the hash of the parameters
    @return The RunID associated if the hash has been found, -1 if not found
    """
    RunID=-1

    try:
        db = client.prsa_db
        # we need the list of all the collections
        collections = db.list_collection_names()
        # for each collection, we check if the hash parameters match with the hash of the document
        for collection_i in collections:
            collection = db[collection_i]
            result = collection.find_one({"hash": hash_of_parameters})
        # if there is a match, we exit the look to return res
            if result != None:
                RunID = result["json"]["run"]["RunID"]
                break

    except pymongo.errors.OperationFailure as e:
        utils.logger.error("ERROR: %s" % (e))

    return RunID

def list_RunIDs():
    """
    @brief List the RunID already used
    @param None
    @return The list of the RunID in the DB.
    """
    try:
        db = client.prsa_db
        # we need the list of all the collections
        collections = db.list_collection_names()
    except pymongo.errors.OperationFailure as e:
        utils.logger.error("ERROR: %s" % (e))

    return collections