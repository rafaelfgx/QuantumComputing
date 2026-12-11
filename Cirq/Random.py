import cirq

maximum = 10
qubits = cirq.LineQubit.range((maximum - 1).bit_length())
circuit = cirq.Circuit(cirq.H.on_each(*qubits), cirq.measure(*qubits, key="result"))
simulator = cirq.Simulator()

while (number := cirq.big_endian_bits_to_int(simulator.run(circuit).measurements["result"][0])) >= maximum:
    pass

print(number)
