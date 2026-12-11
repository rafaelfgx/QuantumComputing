import math
import random
from fractions import Fraction

from qiskit import QuantumCircuit, transpile
from qiskit.circuit.library import QFTGate
from qiskit_aer import AerSimulator


def phi_add(a, size):
    circuit = QuantumCircuit(size)

    for i in range(size):
        circuit.p(2 * math.pi * a * 2**i / 2**size, i)

    return circuit.to_gate(label=f"phi_add({a})")


def phi_add_mod(a, modulus):
    n = modulus.bit_length()
    controls, b, ancilla = [0, 1], list(range(2, n + 3)), n + 3
    circuit = QuantumCircuit(n + 4)
    circuit.append(phi_add(a, n + 1).control(2), [*controls, *b])
    circuit.append(phi_add(modulus, n + 1).inverse(), b)
    circuit.append(QFTGate(n + 1).inverse(), b)
    circuit.cx(b[-1], ancilla)
    circuit.append(QFTGate(n + 1), b)
    circuit.append(phi_add(modulus, n + 1).control(1), [ancilla, *b])
    circuit.append(phi_add(a, n + 1).control(2).inverse(), [*controls, *b])
    circuit.append(QFTGate(n + 1).inverse(), b)
    circuit.x(b[-1])
    circuit.cx(b[-1], ancilla)
    circuit.x(b[-1])
    circuit.append(QFTGate(n + 1), b)
    circuit.append(phi_add(a, n + 1).control(2), [*controls, *b])
    return circuit.to_gate(label=f"phi_add_mod({a})")


def multiply_add_mod(a, modulus):
    n = modulus.bit_length()
    control, x, b, ancilla = 0, list(range(1, n + 1)), list(range(n + 1, 2 * n + 2)), 2 * n + 2
    circuit = QuantumCircuit(2 * n + 3)
    circuit.append(QFTGate(n + 1), b)

    for i, qubit in enumerate(x):
        circuit.append(phi_add_mod(a * 2**i % modulus, modulus), [control, qubit, *b, ancilla])

    circuit.append(QFTGate(n + 1).inverse(), b)
    return circuit.to_gate(label=f"multiply_add_mod({a})")


def controlled_multiply_mod(a, modulus):
    n = modulus.bit_length()
    control, x, b = 0, list(range(1, n + 1)), list(range(n + 1, 2 * n + 2))
    circuit = QuantumCircuit(2 * n + 3)
    circuit.append(multiply_add_mod(a, modulus), circuit.qubits)

    for p, q in zip(x, b):
        circuit.cswap(control, p, q)

    circuit.append(multiply_add_mod(pow(a, -1, modulus), modulus).inverse(), circuit.qubits)
    return circuit.to_gate(label=f"controlled_multiply_mod({a})")


def order_finding(base, number):
    n = number.bit_length()
    t = (number**2).bit_length()
    exponent = list(range(t))
    x = list(range(t, t + n))
    b = list(range(t + n, t + 2 * n + 1))
    ancilla = t + 2 * n + 1

    circuit = QuantumCircuit(t + 2 * n + 2, t)
    circuit.h(exponent)
    circuit.x(x[0])

    for i, control in enumerate(exponent):
        circuit.append(controlled_multiply_mod(pow(base, 2**i, number), number), [control, *x, *b, ancilla])

    circuit.append(QFTGate(t).inverse(), exponent)
    circuit.measure(exponent, range(t))

    simulator = AerSimulator()
    counts = simulator.run(transpile(circuit, simulator), shots=1).result().get_counts()
    measured = int(next(iter(counts)), 2)
    return Fraction(measured, 2**t).limit_denominator(number).denominator


def shor(number):
    if not any(number % divisor == 0 for divisor in range(2, math.isqrt(number) + 1)):
        raise ValueError(f"{number} is not composite")

    if number % 2 == 0:
        return 2, number // 2

    for k in range(2, number.bit_length()):
        root = round(number ** (1 / k))
        if root**k == number:
            return root, number // root

    while True:
        base = random.randint(2, number - 1)
        factor = math.gcd(base, number)

        if factor > 1:
            return factor, number // factor

        order = order_finding(base, number)

        if order % 2 == 0 and pow(base, order, number) == 1:
            power = pow(base, order // 2, number)

            if power != number - 1:
                factor = math.gcd(power - 1, number)
                return factor, number // factor


number = 15
factors = shor(number)
print(f"Number: {number} | Factors: {factors[0]} and {factors[1]}")
