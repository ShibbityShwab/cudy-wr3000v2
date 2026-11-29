// ForceFunc.java - create a function at a given address and decompile it.
// usage (postScript): ForceFunc.java <out-path> <hex-address>
import ghidra.app.script.GhidraScript;
import ghidra.app.decompiler.DecompInterface;
import ghidra.app.decompiler.DecompileResults;
import ghidra.program.model.address.Address;
import ghidra.program.model.listing.Function;
import java.io.FileWriter;

public class ForceFunc extends GhidraScript {
    public void run() throws Exception {
        String[] args = getScriptArgs();
        if (args.length < 2) { println("usage: <out> <hex-addr>"); return; }
        Address addr = toAddr(args[1]);
        disassemble(addr);
        Function f = getFunctionAt(addr);
        if (f == null)
            f = createFunction(addr, null);
        if (f == null) { println("ForceFunc: could not create a function at " + addr); return; }
        DecompInterface di = new DecompInterface();
        di.openProgram(currentProgram);
        DecompileResults dr = di.decompileFunction(f, 120, monitor);
        String c = dr.getDecompiledFunction() != null ? dr.getDecompiledFunction().getC() : "// decompile failed";
        FileWriter w = new FileWriter(args[0]);
        w.write("/* FORCED FUNCTION @ " + addr + " */\n" + c + "\n");
        w.close();
        println("ForceFunc: wrote " + args[0] + " (" + c.length() + " chars)");
    }
}
