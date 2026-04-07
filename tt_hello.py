#!/usr/bin/env python3
"""Simple test program that opens a Tenstorrent Blackhole device and reads telemetry."""

import os
import pyluwen


def get_allocated_device():
    """Return the device index accessible to this job."""
    for dev_id in sorted(pyluwen.pci_scan()):
        try:
            fd = os.open(f"/dev/tenstorrent/{dev_id}", os.O_RDWR)
            os.close(fd)
            return dev_id
        except PermissionError:
            continue
    raise RuntimeError("No accessible Tenstorrent device found")


def main():
    dev_id = get_allocated_device()
    print(f"Using TT device: {dev_id}")

    chip = pyluwen.PciChip(dev_id)
    print(f"Opened PciChip({dev_id}) successfully")

    telemetry = chip.get_telemetry()
    print(f"\n--- Telemetry ---")
    print(f"Board ID:    {telemetry.board_id}")
    print(f"Device ID:   {telemetry.device_id}")
    print(f"ARC FW:      {telemetry.arc0_fw_version}")
    print(f"ETH FW:      {telemetry.eth_fw_version}")
    print(f"Voltage:     {telemetry.vcore} mV")
    print(f"Power:       {telemetry.input_power} W")
    print(f"ASIC Temp:   {telemetry.asic_temperature} C")
    print(f"AI Clock:    {telemetry.aiclk} MHz")

    print(f"\nTenstorrent Blackhole device {dev_id} is working!")


if __name__ == "__main__":
    main()
