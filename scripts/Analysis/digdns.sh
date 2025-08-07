#!/bin/bash

domain="$1"

#dig_output=$(dig @8.8.8.8 +short NS $domain)
dig_output=$(dig @8.8.8.8 $domain)

#NXD + SOA - FOR HIJACK GET TLD+1 LIST AND APPLY AGAIN (TLD+1 with SOA means it's free-to-get)
if [[ $dig_output =~ "NXDOMAIN" && $dig_output =~ "AUTHORITY SECTION" ]]; then
#NOERR + SOA
#if [[ $dig_output =~ "NOERROR" && $dig_output =~ "AUTHORITY SECTION" ]]; then
#SERVFAIL
#if [[ $dig_output =~ "SERVFAIL" ]]; then
    echo "$dig_output"
else 
    echo "0"
fi
