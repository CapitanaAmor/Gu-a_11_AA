"""Guía 11 – Ejercicios resueltos 1 y 2 (R1CS y polinomio objetivo) y simulación del circuito de bits diferentes.
Uso: python3 guia11_python.py   (solo Python 3.11+, sin librerías externas)."""

import json, os, random, re, shutil, statistics, subprocess, platform, sys
from time import perf_counter_ns
from subprocess import run

P = 101  # campo pequeño, solo para aprender (NO es seguro)


def dot(row, w, p):
    """Producto punto de una fila con el witness, módulo p."""
    return sum(a * b for a, b in zip(row, w)) % p


def verify_r1cs(A, B, C, witness, modulus):
    """Devuelve una lista con True/False: una respuesta por cada fila."""
    assert len(A) == len(B) == len(C)
    assert all(len(row) == len(witness)
               for matrix in (A, B, C) for row in matrix)
    results = []
    for a, b, c in zip(A, B, C):
        lhs = dot(a, witness, modulus) * dot(b, witness, modulus)
        rhs = dot(c, witness, modulus)
        results.append(lhs % modulus == rhs)
    return results


def evaluate_witness(x, y=None, p=P):
    """Arma el witness [1, x, v1, y]. Si no se da y, se calcula x^2 + x + 5."""
    v1 = (x * x) % p
    if y is None:
        y = (v1 + x + 5) % p
    return [1, x % p, v1, y % p]


def build_r1cs_example():
    """Matrices A, B, C del ejemplo y = x^2 + x + 5. Orden: [1, x, v1, y]."""
    A = [[0, 1, 0, 0], [5, 1, 1, 0]]
    B = [[0, 1, 0, 0], [1, 0, 0, 0]]
    C = [[0, 0, 1, 0], [0, 0, 0, 1]]
    return A, B, C


A, B, C = build_r1cs_example()
print("Orden del witness: w = [1, x, v1, y]  (cada señal tiene posición fija)")
for nombre, M in (("A", A), ("B", B), ("C", C)):
    print(f"{nombre} =", M)

# Pruebas de la guía (si algo está mal, salta un AssertionError)
assert evaluate_witness(3, 17) == [1, 3, 9, 17]
assert verify_r1cs(A, B, C, [1, 3, 9, 17], P) == [True, True]
assert verify_r1cs(A, B, C, [1, 3, 8, 16], P)[0] is False
assert verify_r1cs(A, B, C, [1, 4, 16, 17], P) == [True, False]
print("\n✔ Las tres pruebas de la guía pasan.")



def detalle_r1cs(A, B, C, w, p=P):
    for i, (a, b, c) in enumerate(zip(A, B, C), start=1):
        izq_a, izq_b, der = dot(a, w, p), dot(b, w, p), dot(c, w, p)
        ok = (izq_a * izq_b) % p == der
        print(f"   fila {i}: ({izq_a}) × ({izq_b}) = {(izq_a*izq_b) % p}   vs   C·w = {der}   →  {'cumple' if ok else 'FALLA'}")


casos = [
    ("Witness válido      [1, 3, 9, 17]", [1, 3, 9, 17]),
    ("Inválido en fila 1  [1, 3, 8, 16]", [1, 3, 8, 16]),
    ("Inválido en fila 2  [1, 4, 16, 17]", [1, 4, 16, 17]),
]
for nombre, w in casos:
    print(nombre, "→", verify_r1cs(A, B, C, w, P))
    detalle_r1cs(A, B, C, w)



random.seed(11)
pasan_azar = 0
for _ in range(20000):
    w = [1, random.randrange(P), random.randrange(P), random.randrange(P)]
    x, v1, y = w[1:]
    pasa = all(verify_r1cs(A, B, C, w, P))
    assert pasa == ((v1 == (x * x) % P) and (y == (v1 + x + 5) % P))
    pasan_azar += pasa

corrompidos = 0
for x in range(P):
    bueno = evaluate_witness(x)
    assert all(verify_r1cs(A, B, C, bueno, P))              # el correcto siempre pasa
    for pos in (1, 2, 3):                                    # cambiamos x, v1 o y
        for nuevo in range(P):
            if nuevo == bueno[pos]:
                continue
            malo = bueno.copy(); malo[pos] = nuevo
            assert not all(verify_r1cs(A, B, C, malo, P))   # debe fallar al menos una fila
            corrompidos += 1

print(f"Witnesses al azar: pasaron {pasan_azar} de 20000 (solo {P} de {P**3:,} combinaciones son válidas).")
print(f"Witnesses correctos con un valor cambiado: {corrompidos:,} probados y los {corrompidos:,} fallaron.")
print("✔ Los 101 witnesses correctos (x = 0..100) pasan todas las filas.")



def poly_mul(a, b, p):
    out = [0] * (len(a) + len(b) - 1)
    for i, ai in enumerate(a):
        for j, bj in enumerate(b):
            out[i + j] = (out[i + j] + ai * bj) % p
    return out


def target_polynomial(roots, p):
    coeffs = [1]
    for root in roots:
        coeffs = poly_mul(coeffs, [-root % p, 1], p)
    return coeffs


def evaluate_polynomial(coefficients, t, p):
    result = 0
    for coefficient in reversed(coefficients):   # método de Horner
        result = (result * t + coefficient) % p
    return result


p = 101
Z = target_polynomial([1, 2], p)
assert Z == [2, 98, 1]          # 2 - 3t + t^2 (mod 101), pues -3 ≡ 98
assert evaluate_polynomial(Z, 1, p) == 0
assert evaluate_polynomial(Z, 2, p) == 0
assert evaluate_polynomial(Z, 3, p) == 2
print("Coeficientes de Z (de menor a mayor grado):", Z)
print("\n  t | Z(t) mod 101")
print(" ---+-------------")
for t in (1, 2, 3):
    print(f"  {t} | {evaluate_polynomial(Z, t, p)}")
print("\n✔ Z(1) = Z(2) = 0 y Z(3) = 2, como pide la guía.")



p = 101
F = target_polynomial([1, 2, 3], p)
H = [-3 % p, 1]                        # H(t) = t - 3
assert poly_mul(H, Z, p) == F          # F = H * Z
for t in range(p):
    assert evaluate_polynomial(F, t, p) == (evaluate_polynomial(H, t, p) * evaluate_polynomial(Z, t, p)) % p
print("✔ F(t) = H(t)·Z(t) se cumple para todos los t de 0 a 100.")

G = target_polynomial([1, 3], p)
print("G(1) =", evaluate_polynomial(G, 1, p), "| G(2) =", evaluate_polynomial(G, 2, p),
      "→ G(2) ≠ 0, así que G NO es múltiplo de Z.")
assert evaluate_polynomial(G, 2, p) != 0



PRIMO_BN128 = 21888242871839275222246405745257275088548364400416034343698204186575808495617  # campo que usa Circom/snarkjs


def simular_diferentes(a, b, p=PRIMO_BN128):
    """Replica en Python las restricciones del circuito. Devuelve (pasa, motivo)."""
    if (a * (a - 1)) % p != 0:
        return False, "a no es un bit  (línea 11: a*(a-1) === 0)"
    if (b * (b - 1)) % p != 0:
        return False, "b no es un bit  (línea 12: b*(b-1) === 0)"
    delta = (a - b) % p
    resultado = (delta * delta) % p
    if resultado != 1:
        return False, "a y b son iguales  (línea 19: resultado === 1)"
    return True, "bits distintos"

PRUEBAS = [(1, 0), (0, 1), (1, 1), (0, 0), (2, 0)]
for a, b in PRUEBAS:
    print((a, b), simular_diferentes(a, b))