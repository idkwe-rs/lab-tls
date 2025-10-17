This is my certificate creator for home lab use. It can create a CA certificate and signs certificates with it.

To use it, firstly, run `gen-ca.sh [name of the CA]` like `gen-ca.sh idk`, and it will create two files: idk-ca.crt and idk-ca.key. Next, to create a certificate with this authority, you run `python gen-cert.py --ca idk --domain [FQDN] --name [filename]` and the certificates will be created in the cert/ folder.

In a nutshell, just run `python gen-cert.py --help` to list all the available commands.
