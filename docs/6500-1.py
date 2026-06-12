# Special Function Registers for 6500/1 Group
# Source: https://6502.org/documents/datasheets/mos/mos_6500-1_one-chip_microcomputer_oct_1986.pdf

sfrs = {
    0x0080: ('PORT_A',      'PORT A'),
    0x0081: ('PORT_B',      'PORT B'),
    0x0082: ('PORT_C',      'PORT C'),
    0x0083: ('PORT_D',      'PORT D'),
    0x0084: ('T_LATCH_U',   'Timer upper byte latch'),
    0x0085: ('T_LATCH_L',   'Timer lower byte latch'),
    0x0086: ('T_COUNT_U',   'Timer upper byte counter (read)'),
    0x0087: ('T_COUNT_L',   'Timer lower byte counter (read)'),
    0x0088: ('T_XFER',      'Timer upper latch write & transfer'),
    0x0089: ('CLR_PA0',     'Clear PA0 positive-edge-detected flag'),
    0x008A: ('CLR_PA1',     'Clear PA1 negative-edge-detected flag'),
    # SFRs 0x008b - 0x008e are unused
    0x008F: ('CONTROL',     'Control register'),
}

for address, (name, desc) in sfrs.items():
    print('%04x: %s: \t;%s' % (address, name, desc))
    # print('%04x: (\'%s\', \t\'%s\'),' % (address, name, desc))
