import math

import cirq

number = 1000
n = 10
iterations = math.floor(math.pi / (4 * math.asin(math.sqrt(1 / 2**n))))
qubits = cirq.LineQubit.range(n)

oracle = cirq.DiagonalGate([math.pi if i == number else 0 for i in range(2**n)]).on(*qubits)
diffuser = [cirq.H.on_each(qubits), cirq.DiagonalGate([math.pi] + [0] * (2**n - 1)).on(*qubits), cirq.H.on_each(qubits)]

circuit = cirq.Circuit(cirq.H.on_each(qubits), [oracle, diffuser] * iterations, cirq.measure(*qubits, key="result"))
result = cirq.Simulator().run(circuit, repetitions=100).histogram(key="result").most_common(1)[0][0]

print(f"Number: {number} Result: {result} Iterations: {iterations} Possibilities: {2**n}")
