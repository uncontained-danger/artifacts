#!/bin/bash
filename="$1"
tshark -r $1 -n -T fields -e tls.handshake.certificate | sort -u | sed '/^$/d' | tr ',' '\n' > certs.hex #theoretically makes more sense to do sort -u last, but if it works...

hexfile="certs.hex"

while IFS= read -r line; do
	temp_line="$line"
	xxd -r -p <<< "$temp_line" >  cert.der
	openssl x509 -in cert.der -out cert.pem -inform DER -outform PEM #this is probably also redundant, but...
	notafter=$(openssl x509 -enddate -noout -in cert.pem)
	notafter_date=${notafter#*=}
	epoch_time_after=$(date -d "$notafter_date" +%s)
	#if [ $epoch_time_after -lt 1710984991 ]; then ##THIS IS FOR THE BASE RUN
	#if [ $epoch_time_after -lt 1717184136 ]; then ##THIS IS FOR THE BASE+NMAP RUN
	#if [ $epoch_time_after -lt 1723730418 ]; then ##THIS IS FOR THE GENAI RUN
	if [ $epoch_time_after -lt 1723680000 ]; then ##THIS IS FOR THE GENAI+NMAP/SEL RUN
		echo 1 #expired
		exit
	fi
	notbefore=$(openssl x509 -startdate -noout -in cert.pem)
	notbefore_date=${notbefore#*=}
	epoch_time_before=$(date -d "$notbefore_date" +%s)
	#if [ $epoch_time_before -gt 1710984991 ]; then ##THIS IS FOR THE BASE RUN
	#if [ $epoch_time_before -gt 1717184136 ]; then ##THIS IS FOR THE BASE+NMAP RUN
	#if [ $epoch_time_before -gt 1721743218 ]; then ##THIS IS FOR THE GENAI RUN
	if [ $epoch_time_before -gt 1725321599 ]; then ##THIS IS FOR THE GENAI+NMAP/SEL RUN
		echo 1 #expired
		exit
	fi
done < "$hexfile"

echo 0 #all good
