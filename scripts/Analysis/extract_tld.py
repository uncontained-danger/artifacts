import pymongo
import tldextract

if __name__ == '__main__':
    filename = 'TLD.txt'

    domain_list = []
    dnsfile = open(filename, 'r')
    dnslist = dnsfile.readlines()

    outfile = open('tld_v2.txt', 'a')

    for item in dnslist:
        dnsquery = item.strip()
        ext = tldextract.extract(dnsquery)
        if ext.domain not in domain_list:
            comb = ext.domain +"."+ext.suffix
            domain_list.append(ext.domain)
            outfile.write(comb+'\n')
