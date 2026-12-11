import Std.Arithmetic.ReflectAboutInteger;
import Std.Convert.IntAsDouble;
import Std.Math.*;
import Std.Measurement.MeasureInteger;

operation Main() : Int {
    let number = 1000;
    let n = 10;
    let iterations = Floor(PI() / (4.0 * ArcSin(Sqrt(1.0 / IntAsDouble(2^n)))));
    use qubits = Qubit[n];

    ApplyToEach(H, qubits);

    for _ in 1..iterations {
        ReflectAboutInteger(number, qubits);

        within {
            ApplyToEachA(H, qubits);
        } apply {
            ReflectAboutInteger(0, qubits);
        }
    }

    let result = MeasureInteger(qubits);
    Message($"Number: {number} Result: {result} Iterations: {iterations} Possibilities: {2^n}");
    return result;
}
