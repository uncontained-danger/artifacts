import subprocess as sub
import os

COUNTER0=1
COUNTER1=0
COUNTER2=10
COUNTER3=0

dockerlist=[]
with open('dockerlist.txt','r') as file:
    for line in file:
        dockerlist.append(line.strip())

with open('dataset.txt','r') as file:
    for line in file:
        print(line.strip())
        if line.strip() not in dockerlist:
            print(f"Text read from file: {line.strip()}")

            test = sub.run(["/usr/bin/docker", "pull", line.strip()])
            if("returncode=1" in str(test)):
                print("skipping error")
                continue

            sub.run(["/usr/bin/docker", "network", "create", f"--subnet=10.{COUNTER2}.{COUNTER1}.{COUNTER0}/31", f"networkX{COUNTER3}"])
            intid = sub.check_output(["docker", "network", "ls"]).decode('utf-8')
            intid = next((x.split()[0] for x in intid.split('\n') if f'networkX{COUNTER3}' in x), None)
            capname = line.strip().replace('/', '_')

            print(intid)
            sub.Popen(["timeout", "120s", "/usr/sbin/tcpdump", "-i",
                       f"br-{intid}", "-w", f"[FILEPATH]/{capname}.pcap"])
            sub.run(["/usr/bin/docker", "run", "--sysctl", "net.ipv6.conf.all.disable_ipv6=1", "--dns-search=local", "--dns=172.64.36.1", "--network=networkX"+str(COUNTER3), "-dit", line.strip()])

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
