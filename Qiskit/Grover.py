import math

from qiskit import QuantumCircuit, transpile
from qiskit.circuit.library import grover_operator
from qiskit.quantum_info import Statevector
from qiskit_aer import AerSimulator

number = 1000
n = 10
# Calculate the mathematically optimal number of iterations to maximize the probability of success
iterations = math.floor(math.pi / (4 * math.asin(math.sqrt(1 / 2**n))))

# Create the Oracle: a quantum gate that "marks" the solution by flipping its phase
oracle = Statevector.from_int(number, 2**n)

circuit = QuantumCircuit(n)
circuit.h(range(n))
circuit.compose(grover_operator(oracle).power(iterations), inplace=True)
# Add measurement gates to collapse the quantum state into classical bits (0s and 1s)
circuit.measure_all()

simulator = AerSimulator()
counts = simulator.run(transpile(circuit, simulator), shots=100).result().get_counts()
result = int(max(counts, key=counts.get), 2)

print(f"Number: {number} Result: {result} Iterations: {iterations} Possibilities: {2**n}")
