import math

import cirq

qubits = cirq.LineQubit.range(10)

circuit = cirq.Circuit(
    # Pauli and Clifford Gates
    cirq.X(qubits[0]),
    cirq.Y(qubits[1]),
    cirq.Z(qubits[2]),
    cirq.H(qubits[3]),
    cirq.S(qubits[4]),
    cirq.T(qubits[5]),
    
    # Rotation Gates
    cirq.rx(math.pi / 2)(qubits[6]),
    cirq.ry(0.5)(qubits[7]),
    cirq.rz(math.pi)(qubits[8]),
    
    # Entangling Gates
    cirq.CNOT(qubits[0], qubits[1]),
    cirq.Y(qubits[2]).controlled_by(qubits[1]),
    cirq.CZ(qubits[2], qubits[3]),
    cirq.SWAP(qubits[4], qubits[5]),
    cirq.measure(*qubits, key="result"),
)

print(cirq.Simulator().run(circuit))
