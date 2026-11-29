airdecap-ng -e OfficeWiFi -p 'C0ffee-Br34k-99' capture.pcapng -o x
tshark -r x -Y 'dns.flags.response==0 && dns.qry.name contains "exfil"' -T fields -e dns.qry.name | sort -n | sed 's/\.exfil.*//' | cut -d. -f2 | tr -d '\n' | xxd -r -p > keylog.txt
tshark -r x -o tls.keylog_file:keylog.txt -Y http -T fields -e urlencoded-form.value