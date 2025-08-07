import subprocess as sub
import threading
import random
from selenium import webdriver
from selenium.webdriver.firefox.options import Options
import os
import requests
import json
import time
import re

query=""

COUNTER0=1
COUNTER1=0
COUNTER2=10
COUNTER3=0

total_data=0
total_no_data=0
options = Options()
options.add_argument("--headless")
options.add_argument("--no-sandbox")
driver = webdriver.Firefox(options=options)

sub.run(["/usr/bin/docker","login"])
dockerlist=[]

def ffdriver(rand_port):
    url = "http://localhost:"+str(rand_port)
    print(url)
    driver.get(url)
    print(driver.page_source.encode("utf-8"))
    driver.quit()

with open('dockerlist.txt','r') as file:
    for line in file:
        dockerlist.append(line.strip())

with open('dataset.txt','r') as file:
    for line in file:
        query=""
        pattern = r"([a-zA-Z0-9]+)/[^/]+$"
        match = re.search(pattern, line)
        if(match):
            print(match.group())
        else:
            continue
        image_name=match.group()
        if image_name.strip() not in dockerlist:
            print(f"Text read from file: {match.group()}")
            test = sub.run(["/usr/bin/docker", "pull", image_name.strip()])
            port_pattern= r"-p (\d+):(\d+)"
            rand_port = random.randint(10000,65535)
            mid_line = re.sub(port_pattern, lambda match: f"-p {rand_port}:{match.group(2)}", line)
            new_network = f"networkX{COUNTER3}"
            net_pattern = r"--network=network([A-Z])(\d+)"
            new_line = re.sub(net_pattern, f"--network={new_network}", mid_line)
            print(new_line)
            if("returncode=1" in str(test)):
                print("skipping error")
                continue
            sub.run(["/usr/bin/docker", "network", "create", f"--subnet=10.{COUNTER2}.{COUNTER1}.{COUNTER0}/31", f"networkX{COUNTER3}"])
            intid = sub.check_output(["docker", "network", "ls"]).decode('utf-8')
            intid = next((x.split()[0] for x in intid.split('\n') if f'networkX{COUNTER3}' in x), None)
            capname = image_name.strip().replace('/', '_')
            print(intid)
            sub.Popen(["timeout", "120s", "/usr/sbin/tcpdump", "-i",
                       f"br-{intid}", "-w", f"[FILEPATH]/{capname}.pcap"])
            try:
                sub.run(new_line.split())
                ffthread = threading.Timer(30, ffdriver, args=[rand_port])
                ffthread.start()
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
