import subprocess
import pymongo

def mongodb_connect():
    try:
        client = pymongo.MongoClient("mongodb://localhost:27017/")
        return client

    except pymongo.errors.ConfigurationError:
        print("An Invalid URI host error was received. Is your Atlas host name correct in your connection string?")
        sys.exit(1)

def mongodb_prepare(client,outquery):
    db = client.DockerData
    query ={"HTTP_Req":{ "$elemMatch": {"UA": { "$regex": ".*"+outquery+".*", "$options": "i"}}}}
    collection = db["Vanilla"]
    documents = collection.find(query)
    return collection, documents, query

if __name__ == '__main__':
    filename = 'outdated.txt'
    outfile = open(filename, 'r')
    outlist = outfile.readlines()
    client_main = mongodb_connect()
    for item in outlist:
        outquery = item.strip()
        collection,documents,query = mongodb_prepare(client_main,outquery)
        update = {"$push": {"OUTDATED":1}}
        collection.update_many(query,update)
