import pymongo

def mongodb_connect():
    try:
        client = pymongo.MongoClient("mongodb://localhost:27017/")
        return client

    except pymongo.errors.ConfigurationError:
        print("An Invalid URI host error was received. Is your Atlas host name correct in your connection string?")
        sys.exit(1)

def mongodb_prepare(client,dnsquery):
    db = client.DockerData
    query ={"NS":{'$regex': ".*"+dnsquery}}
    collection = db["Vanilla"]
    documents = collection.find(query)
    return collection, documents, query

if __name__ == '__main__':
    filename = 'FILENAME'

    dnsfile = open(filename, 'r')
    dnslist = dnsfile.readlines()
    client_main = mongodb_connect()

    for item in dnslist:
        dnsquery = item.strip()
        collection, documents, query = mongodb_prepare(client_main,dnsquery)
        update = {"$push": {"Parking":dnsquery}}
        collection.update_many(query,update)
