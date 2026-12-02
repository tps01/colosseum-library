"""Verify DE10-Lite SDRAM during Quartus evaluation (Equipment 0.26+, Nios II EDS, Pexpect)."""

import subprocess
from functools import partial
from pathlib import Path

import colosseum as col

JTAG_ID = FILL_IN_HERE
SOF = Path(FILL_IN_HERE)  # Time-limited Nios II FPGA image
SDRAM_ELF = Path(FILL_IN_HERE)  # Matching Nios II SDRAM diagnostic
TRANSCRIPT = Path("sdram-console.log")

DE10_LITE_IDCODE = "031050DD"
SDRAM_PASS = r"(?m)^SDRAM PASS 64 MiB\r*\n"
SDRAM_FAIL = r"(?m)^SDRAM FAIL\r*\n"


def check_sdram(target):
    import pexpect

    selectors = [f"--cable={target}", "--device=1", "--instance=0"]
    with TRANSCRIPT.open("w", encoding="utf-8") as log:
        with pexpect.spawn(
            "nios2-terminal", selectors, encoding="utf-8", codec_errors="replace",
            timeout=65, logfile=log,
        ) as console:
            # Connect before starting the ELF so the UART captures its first output.
            console.expect_exact("connected to hardware target")
            subprocess.run(
                ["nios2-download", *selectors, "-g", str(SDRAM_ELF.resolve())],
                check=True, timeout=35,
            )
            if console.expect([SDRAM_PASS, SDRAM_FAIL]) == 1:
                raise RuntimeError(f"DE10-Lite SDRAM test failed. See {TRANSCRIPT}")


def main():
    inventory = col.equipment.jtag.list_devices(jtag_id=JTAG_ID, key="de10_lite_chain")
    target = None
    if inventory is not None:  # Colosseum skips inventory during dry runs.
        target = inventory["target"]
        devices = inventory["devices"]
        if (
            inventory["driver"] != "quartus"
            or not target.startswith("USB-Blaster [")
            or len(devices) != 1
            or not devices[0]["usable"]
            or not devices[0]["part"].upper().startswith("10M50DA")
            or devices[0]["idcode"] != DE10_LITE_IDCODE
        ):
            raise RuntimeError(f"Expected one usable DE10-Lite MAX 10 on a USB-Blaster, got {inventory}")
        if not SDRAM_ELF.is_file():
            raise FileNotFoundError(SDRAM_ELF)

    col.equipment.jtag.program_device(
        jtag_id=JTAG_ID, target=target, device="@1", image=SOF, key="de10_lite_sdram",
        while_tethered=partial(check_sdram, target), timeout_s=420,
    )


if __name__ == "__main__":
    main()
    col.endex()
