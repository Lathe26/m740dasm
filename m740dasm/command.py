'''
Usage: m740dasm [-m MCUtype] [-l] [other options] <filename.bin>

m740dasm is a disassembler for Mitsubishi 740 binaries that generates output
compatible with the as740 assembler.  It can be used to disassemble firmware
for many 8-bit Mitsubishi microcontrollers.  The 16- and 32-bit Mitsubishi
microcontrollers use different instruction sets and are not supported.

Options:
 -m, mcutype=MCUTYPE
    Disassemble uses MCUTYPE information from devices.py.  Default is M3886.

 -l, --list
    List the supported MCUTYPE values.

--add-entry-point=HEX_ADDRESS
    Some code can contain computed jumps, which m740dasm can't resolve on its
    own.  Use this option to add an address known to contain executable code.
    This option may be specified multiple times to specify multiple addresses.

--disable-vector=HEX_ADDRESS
    In some applications, one or more of the MCU's vectors may be unused.
    Example: the NMI pin is tied high so the vector will never activate.
    Thus, the memory for that vector may be repurposed for data or
    instructions.  Use this option to disable a particular vector.  This
    option may be specified multiple times to specify multiple vectors.
'''

import sys, getopt

from m740dasm.disasm import disassemble
from m740dasm.trace import Tracer
from m740dasm.memory import Memory
from m740dasm.listing import Printer
from m740dasm.symbols import SymbolTable
from m740dasm.devices import Devices

def main():

    try:
        opts, args = getopt.getopt(sys.argv[1:],"hm:l",["help","mcutype=","list","add-entry-point=","disable-vector="])
    except getopt.GetoptError:
        sys.stderr.write(__doc__)
        sys.exit(1)

    default_device  = "M3886"
    selected_device = default_device

    # Addresses known to contain code
    entry_points = [ ]

    # Vectors to be disabled (via the command-line)
    disabled_vectors = [ ]

    for opt, val in opts:
        if opt in ("-h", "--help"):
            print(__doc__)
            sys.exit(0)
        elif opt in ("-l", "--list"):
            print("Supported devices:")
            for device in Devices.keys():
                print("   " + device)
            sys.exit(0)
        elif opt in ("-m", "--mcutype"):
            if val not in Devices.keys():
                sys.stderr.write("Unsupported MCU type requested (%s)! Currently supported: %s\n"%(val, ', '.join(Devices.keys())))
                sys.exit(2)
            else:
                selected_device = val
        elif opt in ("--add-entry-point"):
            try:
                entry_point = int(val, 16)
                entry_points.append(entry_point)
            except ValueError:
                sys.stderr.write(f"Invalid hexadecimal number specified for --add_entry_point: {val}\n")
                sys.exit(2)
        elif opt in ("--disable-vector"):
            try:
                disabled_vector = int(val, 16)
                disabled_vectors.append(disabled_vector)
            except ValueError:
                sys.stderr.write(f"Invalid hexadecimal number specified for --disable_vector: {val}\n")
                sys.exit(2)
        else:
            sys.stderr.write(__doc__)
            sys.exit(1)

    if len(args) == 0:
        sys.stderr.write(__doc__)
        sys.exit(1)

    # Address of hardware vectors or other locations that contain a 2-byte address of code.
    # Remove any disabled ones from the vectors list.
    vectors = Devices[selected_device]["vector_table"]
    disabled_vectors = list(set(disabled_vectors))  # De-dupe the list.
    for disabled_vector in disabled_vectors:
        if disabled_vector not in vectors:
            sys.stderr.write(f"Attempt to disable vector 0x{disabled_vector:04x} failed.\n"
                              "Value should be one of the following vectors:\n")
            for vector in vectors:
                sys.stderr.write(f"   0x{vector:04x}\n")
            sys.exit(2)
        vectors.remove(disabled_vector)

    # Last address is highest vector table address, rounded up to the end of the 256-byte page.
    # Typically, this value is 0xFFFF, but there are some exceptions such as the 6500/1.
    # From this, the start_address is calculated.
    end_address = max(vectors) | 0xFF
    with open(args[0], 'rb') as f:
        rom = bytearray(f.read())
    start_address = end_address + 1 - len(rom)
    traceable_range = range(start_address, end_address + 1)

    memory = Memory(rom, traceable_range)

    tracer = Tracer(memory, entry_points, vectors, traceable_range)
    tracer.trace(disassemble)

    # Get symbol table.  Remove any disabled_vectors from it.
    symbol_table = SymbolTable(Devices[selected_device]["symbol_table"])
    symbol_table.analyze_symbols(memory)
    for disabled_vector in disabled_vectors:
        if disabled_vector in symbol_table:
            del symbol_table[disabled_vector]

    printer = Printer(memory,
                      traceable_range,
                      symbol_table,
                      )
    printer.print_listing()


if __name__ == '__main__':
    main()
