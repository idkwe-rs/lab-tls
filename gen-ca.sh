#!/bin/sh

if [ "$1" == "" ]; then
    echo "missing filename name"
else
    openssl req -x509 -newkey rsa:4096 -days 3650 -nodes \
        -keyout "$1-ca.key" -out "$1-ca.crt" \
        -subj "/C=US/ST=State/L=City/O=Organization/OU=OrgUnit/CN=$1"
fi
