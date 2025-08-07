import subprocess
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
    query ={"DNS_public":{"$regex": ".*"+dnsquery+".*"}}
    collection = db["Vanilla"]
    documents = collection.find(query)
    return collection, documents, query

def check_domain(domain):
    script_path = "./digdns.sh"
    command = [script_path, domain]
    process = subprocess.run(command, capture_output=True, check=True)
    output = process.stdout.decode().strip()
    return output

if __name__ == '__main__':
    filename = 'output.txt'
    dnsfile = open(filename, 'r')
    dnslist = dnsfile.readlines()
    client_main = mongodb_connect()
    for item in dnslist:
        dnsquery = item.strip()
        output = check_domain(dnsquery)
        if(output!="0" and "connection timed out" not in output):
            collection,documents,query = mongodb_prepare(client_main,dnsquery)
            #update = {"$push": {"SERVFAIL":dnsquery}}
            #update = {"$push": {"SOA_NXD":dnsquery}}
            #update = {"$push": {"SOA_NOERR":dnsquery}}
            update = {"$push": {"HIJACK":dnsquery}}
            collection.update_many(query,update)
