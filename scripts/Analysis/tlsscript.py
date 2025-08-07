import subprocess
import pymongo
import json
with open('d2_list.txt') as f:
    for line in f:
        client = pymongo.MongoClient("mongodb://localhost:27017/")
        db = client.DockerData
        index = line.find('_')
        imagename = line[:index]+'/'+line[index+1:]
        query ={"image":imagename[:-6]}
        collection = db["Vanilla"]
        document = collection.find_one(query)
        pcap_file = line.strip()
        filter_expression = 'tls.handshake.version'
        command = ["tshark", "-r", pcap_file, "-Y", filter_expression]
        process = subprocess.Popen(command, stdout=subprocess.PIPE,stderr=subprocess.PIPE)
        output, error = process.communicate()
        if error:
            print("Error:", error.decode())
        elif(output.decode()):
            for line in output.decode().splitlines():
                splitline = line.split()
                insert_dict = {"IP_src":splitline[2],"IP_dst":splitline[4],"TLS_version":splitline[5],"Type":splitline[7]}
                print("Will insert {} to TLS_data".format(insert_dict))
                update = {"$push": {"TLS_data_Re":insert_dict}}
                collection.update_one(query,update)
