// FindScalars.java - print every instruction whose scalar operand lies in [lo,hi], with the
// containing function.  Headless Ghidra helper for "who touches this offset/value" questions
// when the decompiler folds the access away.
//
// Usage (raw firmware; CAs = file offset + 0x40000):
//   ghidra-headless /tmp/ghfw proj -import <FIRMWARE.bin> \
//     -processor ARM:LE:32:v7 -loader BinaryLoader -loader-baseAddr 0x40000 \
//     -scriptPath tools/ghidra -postScript FindScalars.java 0x1500 0x1560 -deleteProject
//   grep 'FindScalars.java>' <log>        # the hits are INFO-prefixed in the headless log
//
// KNOWN LIMITATION (learned on the luofu Wi-Fi firmware 2026-12-01): an access compiled as
// `movw rB,#0x14d0; adds rP,rObj,rB; str rV,[rP,#0x74]` (obj+0x1544) is NOT found by a search
// for 0x1544 - search the BASE offset (0x14d0) and the small displacement (0x74) instead, or use
// the decompiler dump (DumpFuncs.java) which shows the folded C access.
import ghidra.app.script.GhidraScript;
import ghidra.program.model.listing.*;
import ghidra.program.model.scalar.Scalar;

public class FindScalars extends GhidraScript {
    public void run() throws Exception {
        String[] a = getScriptArgs();
        if (a.length < 2) {
            println("usage: FindScalars.java <lo> <hi>   (hex or dec, e.g. 0x1500 0x1560)");
            return;
        }
        long lo = Long.decode(a[0]);
        long hi = Long.decode(a[1]);
        FunctionManager fm = currentProgram.getFunctionManager();
        int n = 0;
        for (Instruction ins : currentProgram.getListing().getInstructions(true)) {
            for (int i = 0; i < ins.getNumOperands(); i++) {
                for (Object o : ins.getOpObjects(i)) {
                    if (o instanceof Scalar) {
                        long v = ((Scalar) o).getUnsignedValue();
                        if (v >= lo && v <= hi) {
                            Function f = fm.getFunctionContaining(ins.getAddress());
                            println(ins.getAddress() + "  " + ins.toString()
                                + "  | " + (f != null ? f.getName() + " @ " + f.getEntryPoint() : "?"));
                            n++;
                        }
                    }
                }
            }
        }
        println("FindScalars: " + n + " hit(s) in [" + Long.toHexString(lo) + ","
                + Long.toHexString(hi) + "]");
    }
}
