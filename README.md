# Laboratorio 11 – ZKP, R1CS, QAP, Groth16 y Circom
Algoritmos Avanzados · UNSAAC · 2026-II. Material educativo: **no usar en sistemas reales**.

## Contenido
| Archivo | Qué es |
|---|---|
| `guia11_python.py` | Código Python de los ejercicios resueltos 1 y 2 (R1CS y polinomio objetivo) |
| `Guia_11_ZKP_Circom.ipynb` | Cuaderno de Colab con todo el laboratorio |
| `cuadrado.circom`, `diferentes.circom` | Circuitos |
| `inputs/` | Entradas válidas e inválidas |
| `probar_entradas.sh` | Compila y prueba las entradas (solo circom y node) |
| `ejecutar_groth16.sh` | Flujo completo Groth16 y pruebas negativas |
| `resultados/` | Salidas guardadas de Python y de Circom |
| `informe/` | Informe en LaTeX y PDF |

## Cómo reproducir
1. Python: `python3 guia11_python.py`
2. Circom: `bash probar_entradas.sh` (necesita circom 2.1.x y node)
3. Groth16: copiar el `pot.ptau` de la práctica en esta carpeta y ejecutar `bash ejecutar_groth16.sh`
   (necesita circom, snarkjs y node; el `pot.ptau` debe ser de potencia 8 o más).

No se suben claves `.zkey` ni `.ptau` (ver `.gitignore`). El informe lee `tablas_medidas.tex`, que genera el cuaderno de Colab.
