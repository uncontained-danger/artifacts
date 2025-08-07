import nvdlib
import pymongo

def mongodb_connect():
    try:
        client = pymongo.MongoClient("mongodb://localhost:27017/")
        return client

    except pymongo.errors.ConfigurationError:
        print("An Invalid URI host error was received. Is your Atlas host name correct in your connection string?")
        sys.exit(1)

def mongodb_prepare(client,UAquery1,UAquery2):
    db = client.DockerData
    query ={ "$or": [{"HTTP_Req.UA":{"$regex":".*"+UAquery1+".*"}},{"HTTP_Req.UA": { "$regex": ".*"+UAquery2+".*"}}]}
    collection = db["Vanilla"]
    documents = collection.find(query)
    return collection, documents, query

if __name__ == '__main__':
    filename = 'ua_base.txt'
    UAfile = open(filename, 'r')
    UAlist = UAfile.readlines()
    client_main = mongodb_connect()
    for item in UAlist:
        print(item)
        UAquery = item.strip()
        UAquery_mongo = UAquery.replace(" ","/")
        output = nvdlib.searchCVE(keywordSearch=UAquery, key='[KEYVALUE]', delay=6)
        if(output):
            collection,documents,query = mongodb_prepare(client_main,UAquery_mongo,UAquery)
            update = {"$set": {"hasCVE":1}}
            collection.update_many(query,update)
