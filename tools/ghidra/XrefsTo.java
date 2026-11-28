// XrefsTo.java - print the references to the given chip addresses.
// Usage: -postScript XrefsTo.java 0x974c0 0x52fb4 ...
// Room-safe read-only: no program modification.
import ghidra.app.script.GhidraScript;
import ghidra.program.model.address.Address;
import ghidra.program.model.symbol.Reference;

public class XrefsTo extends GhidraScript {
    @Override
    public void run() throws Exception {
        for (String a : getScriptArgs()) {
            Address addr = toAddr(Long.parseLong(a.replace("0x", ""), 16));
            println("== references to " + addr + " ==");
            int n = 0;
            for (Reference r : getReferencesTo(addr)) {
                println("   from " + r.getFromAddress() + " type " + r.getReferenceType());
                n++;
            }
            println("   total " + n);
        }
    }
}
