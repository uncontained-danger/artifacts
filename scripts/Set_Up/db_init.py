import pymongo
import csv
import sys

def init_pcap_docs(filename):
    with open(filename, 'r') as file:
        for line in file:
            image = line.strip()
            document = {"image": image}
            collection.insert_one(document)
            print(f"Inserted image: {image}")
try:
    client = pymongo.MongoClient("mongodb://localhost:27017/")
except pymongo.errors.ConfigurationError:
  print("An Invalid URI host error was received. Is your Atlas host name correct in your connection string?")
  sys.exit(1)

db = client.DockerData

collection = db["Vanilla"]

init_pcap_docs("dataset.txt")


client.close()
