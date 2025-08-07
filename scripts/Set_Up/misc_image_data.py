import requests
import datetime
import json
import time
import pymongo

f = open('dataset.txt', 'r')
lines = f.readlines()
f.close()
split='/'
for line in lines:
    try:
        library = line.partition(split)[0]
        image = line.partition(split)[2]
        url = 'https://hub.docker.com/v2/repositories/'+library.strip()+'/'+image.strip()+'/'
        r = requests.get(url)
        data = r.json()
        user = data['user']
        name = data['name']
        imagename = user+'/'+name
        pull_count = data['pull_count']
        last_updated = data['last_updated']
        index = last_updated.find('T')
        date = last_updated[:index]
        try:
            client = pymongo.MongoClient("mongodb://localhost:27017/")
        except pymongo.errors.ConfigurationError:
            print("An Invalid URI host error was received. Is your Atlas host name correct in your connection string?")
        db = client.DockerData
        collection = db["Vanilla"]
        query = {"image": imagename}
        update = {'$set': {'pull_count': int(pull_count), 'last_updated': date}}
        res = collection.update_one(query,update)
        print("update completed for "+imagename)
        time.sleep(0.3)
    except Exception as e:
        print(e)
        continue
