#!/bin/bash
# public key and signature sizes, in bytes, for four signature schemes
set -e
cd "$(mktemp -d)"
echo "release 1.4" > msg.txt
printf "%-20s %8s %10s\n" scheme public signature
for alg in RSA:3072 ED25519 ML-DSA-65 SLH-DSA-SHA2-128s; do
  name=${alg%%:*}
  if [ "$name" = RSA ]; then
    openssl genpkey -algorithm RSA -pkeyopt rsa_keygen_bits:3072 -out k.pem
  else
    openssl genpkey -algorithm "$name" -out k.pem
  fi
  pub=$(openssl pkey -in k.pem -pubout -outform DER | wc -c)
  openssl pkeyutl -sign -inkey k.pem -in msg.txt -out sig.bin -rawin
  printf "%-20s %8d %10d\n" "$alg" $pub $(wc -c < sig.bin)
done
