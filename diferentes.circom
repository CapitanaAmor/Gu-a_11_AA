pragma circom 2.1.6;

template Diferentes() {
    // 1) Declaraciones de señales (siempre primero)
    signal input a;          // privada
    signal input b;          // privada
    signal output resultado; // pública (salida de main)
    signal delta;            // intermedia (privada)

    // 2) Cada entrada debe ser un bit
    a * (a - 1) === 0;
    b * (b - 1) === 0;

    // 3) Diferencia y su cuadrado
    delta <== a - b;
    resultado <== delta * delta;

    // 4) Los bits deben ser distintos
    resultado === 1;
}

component main = Diferentes();
