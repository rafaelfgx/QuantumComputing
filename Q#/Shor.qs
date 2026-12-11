import Std.Arrays.*;
import Std.Convert.IntAsDouble;
import Std.Math.*;
import Std.Measurement.MeasureInteger;
import Std.Random.DrawRandomInt;

operation Main() : (Int, Int) {
    let number = 15;
    let factors = Shor(number);
    Message($"Number: {number} | Factors: {Fst(factors)} and {Snd(factors)}");
    return factors;
}

operation Shor(number : Int) : (Int, Int) {
    if not Any(divisible -> divisible, MappedOverRange(divisor -> number % divisor == 0, 2..Floor(Sqrt(IntAsDouble(number))))) {
        fail $"{number} is not composite";
    }

    if number % 2 == 0 {
        return (2, number / 2);
    }

    for k in 2..BitSizeI(number) - 1 {
        let root = Round(IntAsDouble(number)^(1.0 / IntAsDouble(k)));
        if root^k == number {
            return (root, number / root);
        }
    }

    mutable factor = 1;

    repeat {
        let base = DrawRandomInt(2, number - 1);
        factor = GreatestCommonDivisorI(base, number);

        if factor == 1 {
            let order = OrderFinding(base, number);

            if order > 0 and order % 2 == 0 and ExpModI(base, order, number) == 1 {
                let power = ExpModI(base, order / 2, number);

                if power != number - 1 {
                    factor = GreatestCommonDivisorI(power - 1, number);
                }
            }
        }
    } until factor > 1;

    return (factor, number / factor);
}

operation OrderFinding(base : Int, number : Int) : Int {
    let n = BitSizeI(number);
    let t = BitSizeI(number * number);
    use exponent = Qubit[t];
    use x = Qubit[n];
    use b = Qubit[n + 1];
    use ancilla = Qubit();

    ApplyToEach(H, exponent);
    X(x[0]);

    for (i, control) in Enumerated(exponent) {
        ControlledMultiplyMod(ExpModI(base, 2^i, number), number, control, x, b, ancilla);
    }

    Adjoint ApplyQFT(Reversed(exponent));
    let measured = MeasureInteger(Reversed(exponent));
    ResetAll(x);

    let (_, order) = ContinuedFractionConvergentI((measured, 2^t), number);
    return AbsI(order);
}

operation ControlledMultiplyMod(a : Int, modulus : Int, control : Qubit, x : Qubit[], b : Qubit[], ancilla : Qubit) : Unit {
    MultiplyAddMod(a, modulus, control, x, b, ancilla);

    for (p, q) in Zipped(x, b) {
        Controlled SWAP([control], (p, q));
    }

    Adjoint MultiplyAddMod(InverseModI(a, modulus), modulus, control, x, b, ancilla);
}

operation MultiplyAddMod(a : Int, modulus : Int, control : Qubit, x : Qubit[], b : Qubit[], ancilla : Qubit) : Unit is Adj {
    within {
        ApplyQFT(b);
    } apply {
        for (i, qubit) in Enumerated(x) {
            PhiAddMod(a * 2^i % modulus, modulus, [control, qubit], b, ancilla);
        }
    }
}

operation PhiAddMod(a : Int, modulus : Int, controls : Qubit[], b : Qubit[], ancilla : Qubit) : Unit is Adj {
    Controlled PhiAdd(controls, (a, b));
    Adjoint PhiAdd(modulus, b);
    Adjoint ApplyQFT(b);
    CNOT(Tail(b), ancilla);
    ApplyQFT(b);
    Controlled PhiAdd([ancilla], (modulus, b));
    Controlled Adjoint PhiAdd(controls, (a, b));
    Adjoint ApplyQFT(b);
    X(Tail(b));
    CNOT(Tail(b), ancilla);
    X(Tail(b));
    ApplyQFT(b);
    Controlled PhiAdd(controls, (a, b));
}

operation PhiAdd(a : Int, b : Qubit[]) : Unit is Adj + Ctl {
    for (i, qubit) in Enumerated(b) {
        R1(2.0 * PI() * IntAsDouble(a) / IntAsDouble(2^(i + 1)), qubit);
    }
}
