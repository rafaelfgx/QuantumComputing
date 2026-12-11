import cirq

control, target = cirq.LineQubit.range(2)
circuit = cirq.Circuit(cirq.H(control), cirq.CNOT(control, target))

simulator = cirq.Simulator()
print(simulator.simulate(circuit).final_state_vector)

circuit.append(cirq.measure(control, target, key="result"))
print(simulator.run(circuit, repetitions=1000).histogram(key="result"))
