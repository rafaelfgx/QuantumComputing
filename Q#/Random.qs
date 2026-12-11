import Std.Convert.ResultArrayAsInt;
import Std.Math.BitSizeI;
import Std.Measurement.MResetEachZ;

operation Main() : Int {
    let maximum = 10;
    mutable number = maximum;

    repeat {
        number = RandomBits(BitSizeI(maximum - 1));
    } until number < maximum;

    return number;
}

operation RandomBits(nBits : Int) : Int {
    use qubits = Qubit[nBits];
    ApplyToEach(H, qubits);
    return ResultArrayAsInt(MResetEachZ(qubits));
}
