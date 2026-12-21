#!/usr/bin/env bash
# Compila y prueba los dos circuitos con entradas válidas e inválidas (solo necesita circom 2 y node).
set -u
mkdir -p build_cuadrado build
circom cuadrado.circom   --r1cs --wasm --sym -o build_cuadrado | grep -E "constraints|wires"
circom diferentes.circom --r1cs --wasm --sym -o build          | grep -E "constraints|wires"

echo; echo "== Cuadrado =="
for x in 3 4; do
  node build_cuadrado/cuadrado_js/generate_witness.js build_cuadrado/cuadrado_js/cuadrado.wasm \
       inputs/cuadrado_x$x.json build_cuadrado/w$x.wtns && echo "x=$x: witness generado (salida y = x*x)"
done

echo; echo "== Bits diferentes =="
for par in 1_0 0_1 1_1 0_0 2_0; do
  if node build/diferentes_js/generate_witness.js build/diferentes_js/diferentes.wasm \
       inputs/diferentes_$par.json build/w_$par.wtns >/dev/null 2>build/err_$par.txt; then
    echo "($par): PASA"
  else
    echo "($par): FALLA -> $(grep -m1 'Error in template' build/err_$par.txt)"
  fi
done
