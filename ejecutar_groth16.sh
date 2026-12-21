#!/usr/bin/env bash
# Flujo reproducible de la Guía 11 (necesita circom 2, snarkjs, node y un pot.ptau de potencia >= 8)
set -e
mkdir -p build
circom diferentes.circom --r1cs --wasm --sym -o build
snarkjs r1cs info build/diferentes.r1cs
echo '{"a":"1","b":"0"}' > input.json
node build/diferentes_js/generate_witness.js build/diferentes_js/diferentes.wasm input.json build/witness.wtns
snarkjs groth16 setup build/diferentes.r1cs pot.ptau build/diferentes_0000.zkey
snarkjs zkey contribute build/diferentes_0000.zkey build/diferentes_final.zkey --name="Laboratorio 11" -e="texto aleatorio"
snarkjs zkey export verificationkey build/diferentes_final.zkey build/verification_key.json
snarkjs groth16 prove build/diferentes_final.zkey build/witness.wtns build/proof.json build/public.json
snarkjs groth16 verify build/verification_key.json build/public.json build/proof.json
