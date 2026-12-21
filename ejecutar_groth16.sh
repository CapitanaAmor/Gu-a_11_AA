#!/usr/bin/env bash
# Flujo Groth16 de la Guía 11 (necesita circom 2, snarkjs, node y un pot.ptau de potencia >= 8 en esta carpeta).
set -e
mkdir -p build

echo "== 1. Compilar =="
circom diferentes.circom --r1cs --wasm --sym -o build
snarkjs r1cs info build/diferentes.r1cs

echo "== 2. Generar witness (a=1, b=0) =="
node build/diferentes_js/generate_witness.js build/diferentes_js/diferentes.wasm input.json build/witness.wtns

echo "== 3. Preparar claves =="
snarkjs groth16 setup build/diferentes.r1cs pot.ptau build/diferentes_0000.zkey
snarkjs zkey contribute build/diferentes_0000.zkey build/diferentes_final.zkey --name="Laboratorio 11" -e="texto aleatorio de laboratorio"
snarkjs zkey export verificationkey build/diferentes_final.zkey build/verification_key.json

echo "== 4. Probar y verificar =="
snarkjs groth16 prove build/diferentes_final.zkey build/witness.wtns build/proof.json build/public.json
snarkjs groth16 verify build/verification_key.json build/public.json build/proof.json

echo "== Pruebas negativas (deben ser rechazadas) =="
echo '["2"]' > build/public_modificado.json
snarkjs groth16 verify build/verification_key.json build/public_modificado.json build/proof.json || echo "-> public.json alterado: rechazada (correcto)"
node -e "const fs=require('fs');const p=JSON.parse(fs.readFileSync('build/proof.json'));const x=p.pi_a[0];p.pi_a[0]=x.slice(0,-1)+((+x.slice(-1)+1)%10);fs.writeFileSync('build/proof_modificado.json',JSON.stringify(p));"
snarkjs groth16 verify build/verification_key.json build/public.json build/proof_modificado.json || echo "-> proof.json alterado: rechazada (correcto)"

echo "== Entrada inválida (a=2, b=0): no debe generar witness =="
echo '{"a":"2","b":"0"}' > build/input_invalida.json
node build/diferentes_js/generate_witness.js build/diferentes_js/diferentes.wasm build/input_invalida.json build/witness_invalido.wtns || echo "-> error al generar witness (correcto)"
