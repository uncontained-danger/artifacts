import subprocess as sub
import os
import requests
import json
import time
from openai import OpenAI

query=""

COUNTER0=1
COUNTER1=0
COUNTER2=10
COUNTER3=0

total_data=0
total_no_data=0

#with open('csv1.csv', 'a') as csv_file:
#    csv_file.write("id,docker_name,url\n")
sub.run(["/usr/bin/docker","login"])
dockerlist=[]
with open('dockerlist.txt','r') as file:
    for line in file:
        dockerlist.append(line.strip())

with open('dataset.txt','r') as file:
    for line in file:
        query=""
        if line.strip() not in dockerlist:
            print(f"Text read from file: {line.strip()}")

#DOES IT HAVE DESC
            if("/" not in line.strip()):
                line = "library/"+line
            image_name=line.strip()
            if(query):
                test = sub.run(["/usr/bin/docker", "pull", line.strip()])
                if("returncode=1" in str(test)):
                    print("skipping error")
                    continue
                total_data+=1
                print("Data. Total so far: "+ str(total_data))
            else:
                total_no_data+=1
                print("No data. Total so far: "+ str(total_no_data))
                with open("blanks.txt", "a") as f:
                    f.write(line.strip()+"\n")
                time.sleep(0.5)
                continue
            sub.run(["/usr/bin/docker", "network", "create", f"--subnet=10.{COUNTER2}.{COUNTER1}.{COUNTER0}/31", f"networkX{COUNTER3}"])
            intid = sub.check_output(["docker", "network", "ls"]).decode('utf-8')
            intid = next((x.split()[0] for x in intid.split('\n') if f'networkX{COUNTER3}' in x), None)
            capname = line.strip().replace('/', '_')

            print(intid)
            sub.Popen(["timeout", "120s", "/usr/sbin/tcpdump", "-i",
                       f"br-{intid}", "-w", f"[FILEPATH]/{capname}.pcap"])
            try:
                sub.run(docker_query.split())
            except:
                continue

            COUNTER0 += 2
            COUNTER3 += 1
            if COUNTER0 >= 253:
                COUNTER0 = 0
                COUNTER1 += 1
            if COUNTER1 >= 254:
                COUNTER1 = 0
                COUNTER2 += 1
        else:
            print("skipping pre-existing line "+line)
