import Std.Math.PI;
import Std.Measurement.MResetEachZ;

operation Main() : Result[] {
    use qubits = Qubit[10];

    // Pauli and Clifford Gates
    X(qubits[0]);
    Y(qubits[1]);
    Z(qubits[2]);
    H(qubits[3]);
    S(qubits[4]);
    T(qubits[5]);

    // Rotation Gates
    Rx(PI() / 2.0, qubits[6]);
    Ry(0.5, qubits[7]);
    Rz(PI(), qubits[8]);

    // Entangling Gates
    CNOT(qubits[0], qubits[1]);
    CY(qubits[1], qubits[2]);
    CZ(qubits[2], qubits[3]);
    SWAP(qubits[4], qubits[5]);

    return MResetEachZ(qubits);
}
