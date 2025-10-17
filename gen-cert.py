#!/usr/bin/env python3
import subprocess
import argparse
import sys
import os


def generate_certificate(ca_certificate, ca_certificate_key, domains, ips, name):
    cert_out = "certs/" + name + ".crt"
    key_out = "certs/" + name + ".key"

    # Generate CSR with SANs
    san_dns = ",".join([f"DNS:{d}" for d in domains])
    san_ips = ",".join([f"IP:{ip}" for ip in ips])
    san_all = f"{san_dns},{san_ips}" if san_ips else san_dns

    print(f"Generating certificate with SANs: {san_all}")

    # Generate private key and CSR
    csr_cmd = [
        "openssl",
        "req",
        "-newkey",
        "rsa:2048",
        "-nodes",
        "-keyout",
        key_out,
        "-out",
        "tls-dev.csr",
        "-subj",
        "/C=US/ST=State/L=City/O=Org/OU=IT/CN=" + domains[0],
        "-addext",
        f"subjectAltName={san_dns}",  # Only DNS for CSR
    ]

    # Sign the CSR with CA
    sign_cmd = [
        "openssl",
        "x509",
        "-req",
        "-in",
        "tls-dev.csr",
        "-CA",
        ca_certificate,
        "-CAkey",
        ca_certificate_key,
        "-CAcreateserial",
        "-out",
        cert_out,
        "-days",
        "36159",
        "-sha256",
        "-extfile",
        f"<(printf 'subjectAltName={san_all}')",
    ]

    try:
        # Run CSR generation
        subprocess.run(csr_cmd, check=True)

        # Run signing (using shell=True for process substitution)
        subprocess.run(
            " ".join(sign_cmd), shell=True, check=True, executable="/bin/bash"
        )

        print(
            f"\nSuccess! Certificate generated:\n- Key: {key_out}\n- Cert: {cert_out}"
        )
    except subprocess.CalledProcessError as e:
        print(f"Error generating certificate: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Generate TLS certificates with SANs")
    parser.add_argument(
        "--ca",
        required=True,
        help="File created by gen-ca.sh without the suffix ca and file extension",
    )
    parser.add_argument(
        "--domains", nargs="+", required=True, help="Domain names for the certificate"
    )
    parser.add_argument(
        "--ips", nargs="*", default=[], help="IP addresses for the certificate"
    )
    parser.add_argument("--name", default="self-signed", help="Output filename")

    args = parser.parse_args()

    ca_certificate = f"{args.ca}-ca.crt"
    ca_certificate_key = f"{args.ca}-ca.key"

    if not os.path.exists(ca_certificate) or not os.path.exists(ca_certificate_key):
        print(
            f"Error: CA files ({ca_certificate} and {ca_certificate_key}-ca.key) must exist in current directory",
            file=sys.stderr,
        )
        sys.exit(1)

    generate_certificate(
        ca_certificate,
        ca_certificate_key,
        args.domains,
        args.ips,
        args.name,
    )
