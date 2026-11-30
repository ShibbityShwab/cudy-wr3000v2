// FindRefs.java - list the memory references to an address (the xrefs), with the containing
// function of each.  usage (postScript): FindRefs.java <out-path> <hex-address>
import ghidra.app.script.GhidraScript;
import ghidra.program.model.address.Address;
import ghidra.program.model.listing.Function;
import ghidra.program.model.symbol.Reference;
import ghidra.program.model.symbol.ReferenceIterator;
import java.io.FileWriter;

public class FindRefs extends GhidraScript {
    public void run() throws Exception {
        String[] args = getScriptArgs();
        if (args.length < 2) { println("usage: <out> <hex-addr>"); return; }
        Address addr = toAddr(args[1]);
        StringBuilder sb = new StringBuilder();
        sb.append("references to " + addr + ":\n");
        ReferenceIterator it = currentProgram.getReferenceManager().getReferencesTo(addr);
        while (it.hasNext()) {
            Reference r = it.next();
            Address from = r.getFromAddress();
            Function f = getFunctionContaining(from);
            sb.append("  " + from + " type=" + r.getReferenceType()
                      + " fn=" + (f != null ? f.getName() + "@" + f.getEntryPoint() : "<none>") + "\n");
        }
        FileWriter w = new FileWriter(args[0]);
        w.write(sb.toString());
        w.close();
        println("FindRefs: wrote " + args[0]);
    }
}
