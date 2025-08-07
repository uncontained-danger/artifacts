from scapy.all import *
from scapy.layers.http import *
from scapy.layers.inet import *
import sys
sys.path.append('../')
import ipaddress
import argparse
import pymongo
from tld import TLD
from cryptography import x509
from cryptography.hazmat.backends import default_backend
from datetime import datetime

def element_in_str(string,elements):
    return any(element in string for element in elements)

def is_internal(ip):
    try:
        ip_obj = ipaddress.ip_address(ip)
        return ip_obj.is_private
    except ValueError:
        return False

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

def process_pcap_udp(filename,imagename,packets):
    print("Opening {}... for UDP analysis".format(filename))
    udp_conns = []
    for packet in packets:
        if packet.haslayer(UDP):
            try:
                udp_layer = packet[UDP]
                src_ip = packet[IP].src
                dst_ip = packet[IP].dst
                src_port = udp_layer.sport
                dst_port = udp_layer.dport
                if([src_ip,dst_ip,src_port,dst_port] not in udp_conns):
                    udp_conns.append([src_ip,dst_ip,src_port,dst_port])
            except IndexError:
                pass
    if udp_conns:
        client = mongodb_connect()
        collection, document , query= mongodb_prepare(client, imagename)
        if document:
            for conn in udp_conns:
                insert_dict = {"IP_src":conn[0],"IP_dst":conn[1],"Port_src":conn[2],"Port_dst":conn[3]}
                print("Will insert {} to UDP_conns".format(insert_dict))
                update = {"$push": {"UDP_conns":insert_dict}}
                collection.update_one(query,update)
        client.close()


def process_pcap_dns(filename,imagename,packets):
    print("Opening {} for DNS...".format(filename))
    dns_list_internal = []
    dns_list_external = []
    dns_failed_res = []
    for packet in packets:
        if packet.haslayer(DNS) and packet.haslayer(IP) and packet.getlayer(DNS).qr == 0:
            dns_qd = packet.getlayer(DNS).qd
            dns_query = dns_qd.qname.decode('utf-8')
            if("stonybrook.edu" in dns_query):
                new_query = dns_query.replace("stonybrook.edu","local")
            else:
                new_query = dns_query
            dns_server_ip = packet.getlayer(IP).dst
            if element_in_str(new_query,TLD) and "ip6" not in new_query and ".local." not in new_query:
                if(new_query not in dns_list_external):
                    dns_list_external.append(new_query)
            else:
                if(new_query not in dns_list_internal and  "ip6" not in new_query):
                    dns_list_internal.append(new_query)
    if dns_list_internal:
        client = mongodb_connect()
        collection, document , query= mongodb_prepare(client, imagename)
        if document:
            for dns_query in dns_list_internal:
                print("Will insert {} to DNS_private".format(dns_query))
                update = {"$push": {"DNS_private":dns_query}}
                collection.update_one(query,update)
        client.close()
    if dns_list_external:
        client = mongodb_connect()
        collection, document , query= mongodb_prepare(client, imagename)
        if document:
            for dns_query in dns_list_external:
                print("Will insert {} to DNS_public".format(dns_query))
                update = {"$push": {"DNS_public":dns_query}}
                collection.update_one(query,update)
        client.close()

def process_pcap_tls(filename,imagename,packets):
    print('Opening {} for TLS...'.format(filename))
    expired_certs = []
    for packet in packets:
        if packet.haslayer('TLS'):
            print("Found TLS")
            if packet['TLS'].haslayer('X509Cert'):
                cert_data = packet['TLS']['X509Cert'].der
                try:
                    cert = x509.Certificate(cert_data,default_backend())
                    print(cert)
                    if cert.not_valid_after < datetime.utcnow():
                        expired_certs.append(cert)
                except Exception as e:
                    print(f"Error processing cert: {e}")
    print(expired_certs)

def process_pcap_tcp(filename,imagename,packets):
    print('Opening {} for TCP...'.format(filename))
    tcp_conns = []
    for packet in packets:
        if packet.haslayer(TCP) and packet.haslayer(IP):
            ip_pkt = packet[IP]
            tcp_pkt = packet[TCP]
            if([ip_pkt.src,ip_pkt.dst,str(tcp_pkt.flags)] not in tcp_conns):
                tcp_conns.append([ip_pkt.src, ip_pkt.dst, str(tcp_pkt.flags)])
    if tcp_conns:
        client = mongodb_connect()
        collection, document , query= mongodb_prepare(client, imagename)
        if document:
            for conn in tcp_conns:
                insert_dict = {"IP_src":conn[0],"IP_dst":conn[1],"Flags":conn[2]}
                print("Will insert {} to TCP_conns".format(insert_dict))
                update = {"$push": {"TCP_conns":insert_dict}}
                collection.update_one(query,update)
        client.close()

def process_pcap_icmp(filename,imagename,packets):
    print("Opening {} for ICMP...".format(filename))
    list_of_flags = []
    for packet in packets:
        if ICMP in packet:
            IP_pkt = packet[IP]
            icmp_pkt = packet[ICMP]
            list_of_flags.append([IP_pkt.src, IP_pkt.dst, icmp_pkt.type, icmp_pkt.code])
    if list_of_flags:
        client = mongodb_connect()
        collection, document , query= mongodb_prepare(client, imagename)
        if document:
            for flags in list_of_flags:
                insert_dict = {"IP_src":flags[0],"IP_dst":flags[1],"ICMP_type":int(flags[2]),"ICMP_code":int(flags[3])}
                print("Will insert {} to ICMP_conns".format(insert_dict))
                update = {"$push": {"ICMP_conns":insert_dict}}
                collection.update_one(query,update)
        client.close()

def process_pcap_http(filename,imagename,packets):
    print('Opening {} for HTTP analysis'.format(filename))
    responses = []
    for packet in packets:
        if packet.haslayer(HTTPRequest):
            serv = packet[IP].dst
            uri = packet[HTTPRequest].Host.decode('utf-8')+packet[HTTPRequest].Path.decode('utf-8')
            method = packet[HTTPRequest].Method.decode('utf-8')
            referer = packet[HTTPRequest].Referer
            UA = packet[HTTPRequest].User_Agent
            if(UA):
                UA = UA.decode('utf-8')
            if(packet[HTTPRequest].Referer):
                referer = referer.decode('utf-8')
            responses.append([1,serv,uri,method,referer,UA])
        if packet.haslayer(HTTPResponse):
            serv = packet[IP].src
            status_code = packet[HTTPResponse].Status_Code.decode('utf-8')
            location = packet[HTTPResponse].Location
            if(location):
                location = location.decode('utf-8')
            responses.append([2,serv,status_code,location])
    if responses:
        client = mongodb_connect()
        collection, document , query= mongodb_prepare(client, imagename)
        if document:
            for resp in responses:
                if(resp[0]==1):
                    insert_dict = {"IP_addr":resp[1],"URI":resp[2],"Method":resp[3],"Referer":resp[4],"UA":resp[5]}
                    print("Will insert {} to HTTP_Req".format(insert_dict))
                    update = {"$push": {"HTTP_Req":insert_dict}}
                    collection.update_one(query,update)
                if(resp[0]==2):
                    insert_dict = {"IP_addr":resp[1],"Status_code":int(resp[2]),"Location":resp[3]}
                    print("Will insert {} to HTTP_Resp".format(insert_dict))
                    update = {"$push": {"HTTP_Resp": insert_dict}}
                    collection.update_one(query,update)
        client.close()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='PCAP reader')
    parser.add_argument('--pcap', metavar='<pcap file name>',
                        help='pcap file to parse', required=True)
    args = parser.parse_args()

    filename = args.pcap
    index = filename.find('_')
    imagename = filename[:index]+'/'+filename[index+1:]
    if not os.path.isfile(filename):
        print('"{}" does not exist'.format(filename), file=sys.stderr)
        sys.exit()
    packets = PcapReader(filename)
    TLSpackets = PcapReader(filename)
    UDPpackets = PcapReader(filename)
    ICMPpackets = PcapReader(filename)
    TCPpackets = PcapReader(filename)
    HTTPpackets = PcapReader(filename)
    process_pcap_dns(filename,imagename, packets)
    process_pcap_tcp(filename,imagename, TCPpackets)
    process_pcap_tls(filename,imagename, TLSpackets)
    process_pcap_http(filename,imagename, HTTPpackets)
    process_pcap_udp(filename,imagename, UDPpackets)
    process_pcap_icmp(filename,imagename, ICMPpackets)
    sys.exit(0)

