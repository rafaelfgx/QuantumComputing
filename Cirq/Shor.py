import math
import random
from fractions import Fraction

import cirq


def phi_add(a, b, controls=()):
    return cirq.PhaseGradientGate(num_qubits=len(b), exponent=a).on(*b[::-1]).controlled_by(*controls)


def phi_add_mod(a, modulus, controls, b, ancilla):
    return [
        phi_add(a, b, controls),
        cirq.inverse(phi_add(modulus, b)),
        cirq.qft(*b[::-1], inverse=True),
        cirq.CNOT(b[-1], ancilla),
        cirq.qft(*b[::-1]),
        phi_add(modulus, b, [ancilla]),
        cirq.inverse(phi_add(a, b, controls)),
        cirq.qft(*b[::-1], inverse=True),
        cirq.X(b[-1]),
        cirq.CNOT(b[-1], ancilla),
        cirq.X(b[-1]),
        cirq.qft(*b[::-1]),
        phi_add(a, b, controls),
    ]


def multiply_add_mod(a, modulus, control, x, b, ancilla):
    return [
        cirq.qft(*b[::-1]),
        [phi_add_mod(a * 2**i % modulus, modulus, [control, qubit], b, ancilla) for i, qubit in enumerate(x)],
        cirq.qft(*b[::-1], inverse=True),
    ]


def controlled_multiply_mod(a, modulus, control, x, b, ancilla):
    return [
        multiply_add_mod(a, modulus, control, x, b, ancilla),
        [cirq.CSWAP(control, p, q) for p, q in zip(x, b)],
        cirq.inverse(multiply_add_mod(pow(a, -1, modulus), modulus, control, x, b, ancilla)),
    ]


def order_finding(base, number):
    n = number.bit_length()
    t = (number**2).bit_length()
    exponent = cirq.LineQubit.range(t)
    x = cirq.LineQubit.range(t, t + n)
    b = cirq.LineQubit.range(t + n, t + 2 * n + 1)
    ancilla = cirq.LineQubit(t + 2 * n + 1)

    circuit = cirq.Circuit(
        cirq.H.on_each(exponent),
        cirq.X(x[0]),
        [controlled_multiply_mod(pow(base, 2**i, number), number, control, x, b, ancilla) for i, control in enumerate(exponent)],
        cirq.qft(*exponent[::-1], inverse=True),
        cirq.measure(*exponent[::-1], key="measured"),
    )

    measured = int(cirq.Simulator().run(circuit).data.at[0, "measured"])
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
