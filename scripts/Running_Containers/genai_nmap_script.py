import subprocess as sub
import os
import requests
import json
import time
import threading
from openai import OpenAI

client = OpenAI(api_key="[REDACTED]")

query=""

COUNTER0=2
COUNTER1=0
COUNTER2=10
COUNTER3=0

total_data=0
total_no_data=0

def nmap_scan(counter0, counter1, counter2,xml_filename):
    command = f"nmap 10.{counter2}.{counter1}.{counter0} -sT -A -p- -oX [REDACTED]/{xml_filename}"
    try:
        sub.run(command.split(), check=True)
    except sub.CalledProcessError as e:
        print(f"nmap scan failed with error: {e}")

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

            if("/" not in line.strip()):
                line = "library/"+line
            try:
                resp = requests.get("https://hub.docker.com/v2/repositories/"+line.strip())
            except:
                time.sleep(10)
                continue
            data = resp.json()
            query = data.get("full_description")
            image_name=line.strip()
            init_msg = f"I will give you information about a docker image. I
            need you to return to me a command that will run that docker image
            which will look as follows: /usr/bin/docker run --sysctl
            net.ipv6.conf.all.disable_ipv6=1 --dns-search=local
            --dns=172.64.36.1 --network=networkX{COUNTER3} [NECESSARY OPTIONS]
            -dit {image_name}. You are to fill out [NECESSARY OPTIONS] *ONLY IF
            NEEDED* and {image_name}. If a database or other such service is
            required, the env variable would look like -e
            [DB_ENV_NAME]=maria_DB. The IP address of those remote databases is
            '[REDACTED]'. The username/password for all these databases and
            services are: username:REDACTED, pass:REDACTED Similarly, you are to add to the command any other necessary options like ports, username/passwords, volumes to be mounted (you are free to attempt to use /tmp/dockertest on the host machine) etc. MOST IMPORTANTLY, I need you to just respond with 1 line, which will be the command, in plaintext, with no comments and no explanation after that. IF there is no way for you to respond with a one-line docker command, respond with '0'. What follows is the information on that image:"
            if(query):
                full_query = init_msg + query
                completion = client.chat.completions.create(model="gpt-4o-mini", messages=[\
                {"role": "user", "content": full_query }])
                test = sub.run(["/usr/bin/docker", "pull", line.strip()])
                if("returncode=1" in str(test)):
                    print("skipping error")
                    continue
                docker_query = completion.choices[0].message.content
                with open("queries.txt", "a") as fg:
                    fg.write(docker_query+"\n")
                total_data+=1
            else:
                total_no_data+=1
                with open("blanks.txt", "a") as f:
                    f.write(line.strip()+"\n")
                time.sleep(0.5)
                continue
            sub.run(["/usr/bin/docker", "network", "create", f"--subnet=10.{COUNTER2}.{COUNTER1}.{COUNTER0}/31", f"networkX{COUNTER3}"])
            intid = sub.check_output(["docker", "network", "ls"]).decode('utf-8')
            intid = next((x.split()[0] for x in intid.split('\n') if f'networkX{COUNTER3}' in x), None)
            capname = line.strip().replace('/', '_')

            print(intid)
            xml_filename = capname+".xml"
            sub.Popen(["timeout", "120s", "/usr/sbin/tcpdump", "-i",
                       f"br-{intid}", "-w", f"FILEPATH/{capname}.pcap"])
            try:
                sub.run(docker_query.split())
                nmap_thread = threading.Timer(30, nmap_scan, args=(COUNTER0,COUNTER1,COUNTER2,xml_filename))
                nmap_thread.start()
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
