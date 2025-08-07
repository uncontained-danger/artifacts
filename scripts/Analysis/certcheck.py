import subprocess
import sys
import os
import pymongo

def mongodb_connect():
    try:
        client = pymongo.MongoClient("mongodb://localhost:27017/")
        return client

    except pymongo.errors.ConfigurationError:
        print("An Invalid URI host error was received. Is your Atlas host name correct in your connection string?")
        sys.exit(1)

def mongodb_prepare(client,imagename):
    db = client.DockerData
    query ={"image":imagename[:-5]}
    collection = db["Vanilla"]
    document = collection.find_one(query)
    return collection, document, query

bash_script = "./certcheck.sh"

filename = sys.argv[1]

process = subprocess.Popen([bash_script, filename], stdout=subprocess.PIPE,stderr=subprocess.PIPE)
output, error = process.communicate()

if error:
    print(f"Error running bash script: {error.decode()}")
    exit(1)

#filename = filename[12:]
print(filename)
index = filename.find('_')
imagename = filename[:index]+'/'+filename[index+1:]
exit_code = output.decode().strip()
if(int(exit_code)):
    client = mongodb_connect()
    collection, document , query= mongodb_prepare(client, imagename)
    if document:
        print("Will insert {} to cert_expired".format(exit_code))
        update = {"$set": {"cert_expired":int(exit_code)}}
        collection.update_one(query,update)
    else:
        print("No document")
