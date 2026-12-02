# JTAG

Requires Equipment 0.22 for Vivado or 0.23 for Quartus, an installed
vendor toolchain, and supported programming hardware. The verification examples also use Shared. Use the port
labels on the board to identify TCK, TMS, TDI, TDO, reference voltage and ground.

```mermaid
flowchart LR
    PC["Test PC: Colosseum + Vivado"] -->|"TCP"| Server["Vivado hw_server"]
    Server -->|"USB"| Cable["JTAG cable"]
    Server -->|"TCP: XVC"| Bridge["External XVC-to-JTAG bridge"]
    Cable -->|"JTAG"| DUT["FPGA under test"]
    Bridge -->|"JTAG"| DUT
    IntelPC["Test PC: Colosseum + Quartus"] -->|"Native JTAG server protocol"| IntelServer["Quartus JTAG server"]
    IntelServer -->|"USB"| IntelCable["USB-Blaster cable"]
    IntelCable -->|"JTAG"| IntelDUT["Intel FPGA under test"]
```

Choose the path for your toolchain and cable. The hardware server can run on
the test PC or on a separate host. Programming and scan examples share the
chosen connection.

| Reference | What it does |
| --- | --- |
| [test_idcode.py](test_idcode.py) | Compare IDCODEs in backend discovery order |
| [test_ir_dr_shift.py](test_ir_dr_shift.py) | Compare captured TDO to board-specific expectations |
| [test_de10_lite_sdram.py](test_de10_lite_sdram.py) | Verify SDRAM during a tethered Quartus evaluation |
| [programming.py](programming.py) | Select direct programming, flash program, verify, boot or custom Tcl |

Copy the topic, fill the settings and config, then run
`colosseum run test_idcode.py --config config.toml`.
Use list_targets and list_devices to obtain exact selectors for your board.
For raw scans supply the complete chain IR/DR widths, order and vectors.
Use instructions that are documented and appropriate for your fixture.

For programming, match the image and flash part to the device and use the
appropriate boot straps. Flash images are prebuilt. Set SETTINGS to the keyword
arguments for the selected operation, such as image and flash_part for flash.
For Zynq or Versal boot, supply reset and check_boot Python functions in SETTINGS.
The custom Tcl example sources the adjacent inspect_target.tcl file.

## Quartus references

Copy the [Quartus bench configuration](config.quartus.toml.example), then set
the tool path and any selectors needed to identify the cable and device. Omit
the remote server fields when using a local cable. For a remote cable, set the password
environment variable and call `col.equipment.jtag.register_server(jtag_id=1,
key="register")` once before discovering and selecting the target.

Reuse [test_idcode.py](test_idcode.py) for chain inventory. Use
[quartus_device_scan.py](quartus_device_scan.py) to check device-scoped IR/DR
captures. The [programming example](programming.py) accepts SOF files for
direct configuration, JIC files for flash, and board callbacks for boot.
For Quartus custom Tcl, set SETTINGS to a script keyword argument pointing
to your local Quartus Tcl file.

### DE10-Lite tethered SDRAM check

Use Equipment 0.26 or later, Linux (Ubuntu WSL works), Pexpect 4.9,
and a Quartus install with MAX 10 support and matching Nios II EDS tools.
The workshop reference used Quartus Lite 16.1 B196. Put `nios2-terminal` and
`nios2-download` on `PATH` and run them through the same Quartus JTAG service.
Both tools take the same cable, device, and instance selectors.
[Nios II Software Developer Handbook](https://cdrdv2-public.intel.com/705147/n2sw_nii5v2gen2-20-4-683525-705147.pdf)

For USB/IP, start the local Quartus JTAG service before attaching the cable.
Confirm `jtagconfig --enum` sees IDCODE `031050DD` on the USB-Blaster.

Copy `config.quartus.toml.example` to `config.toml` and fill `quartus_path`.
Leave `target` unset if only one cable is visible, or use the exact name from
`list_targets`. Fill the script's `JTAG_ID`, `SOF`, and `SDRAM_ELF` with the
bench ID and matching build outputs. The workshop NIOS_II build produces
`de10_lite.sof` and `sdram_test.elf`. The check uses device 1 and instance 0.

```sh
colosseum run test_de10_lite_sdram.py --config config.toml
```

The script confirms the expected chain, configures the SOF, opens the JTAG UART,
and starts the diagnostic ELF. It requires `SDRAM PASS 64 MiB` and writes
`sdram-console.log` in the working directory. Quartus closes the evaluation
when the check finishes, which stops the time-limited design. Reserve the
board for the run since programming replaces the running FPGA image.

For another time-limited Quartus design, use `OPERATION = "device"` in
`programming.py` and provide `image`, `while_tethered`, and `timeout_s` in
`SETTINGS`. The callback takes no arguments, runs after configuration, and
should raise an error if the expected evidence is missing. Give each tool
inside the callback its own timeout. Use the workshop NIOS_II `boot.py` for
the full Linux boot and interactive console workflow.
