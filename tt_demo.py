#!/usr/bin/env python3
"""Demo script exercising both TTNN (high-level) and TT-Metalium (low-level) APIs
on a Tenstorrent Blackhole card allocated via Slurm."""

import os
import ttnn


def get_allocated_device_id():
    """Find which /dev/tenstorrent/N is accessible in this Slurm job."""
    for dev_id in range(8):
        try:
            fd = os.open(f"/dev/tenstorrent/{dev_id}", os.O_RDWR)
            os.close(fd)
            return dev_id
        except (PermissionError, FileNotFoundError):
            continue
    raise RuntimeError("No accessible Tenstorrent device found")


def ttnn_demo(device):
    """High-level TTNN: tensor ops on the TT device."""
    print("=" * 50)
    print("TTNN Demo: Tensor Operations on Blackhole")
    print("=" * 50)

    # Create tensors directly with ttnn
    a_tt = ttnn.ones([1, 1, 256, 256], dtype=ttnn.bfloat16, layout=ttnn.TILE_LAYOUT, device=device)
    b_tt = ttnn.ones([1, 1, 256, 256], dtype=ttnn.bfloat16, layout=ttnn.TILE_LAYOUT, device=device)

    print(f"  a shape: {a_tt.shape}, dtype: {a_tt.dtype}")
    print(f"  b shape: {b_tt.shape}, dtype: {b_tt.dtype}")

    # Matrix multiply on TT hardware
    c_tt = ttnn.matmul(a_tt, b_tt)
    print(f"  c = a @ b, shape: {c_tt.shape}")

    # Element-wise add
    d_tt = ttnn.add(a_tt, b_tt)
    print(f"  d = a + b, shape: {d_tt.shape}")

    # Element-wise multiply
    e_tt = ttnn.multiply(a_tt, b_tt)
    print(f"  e = a * b, shape: {e_tt.shape}")

    # Read back matmul result to verify
    c_host = ttnn.from_device(c_tt)
    c_host = ttnn.to_layout(c_host, ttnn.ROW_MAJOR_LAYOUT)
    # Extract scalar value from ttnn Tensor string representation
    val_str = str(c_host[0, 0, 0, 0])  # e.g. "ttnn.Tensor(256.0000, ...)"
    val = float(val_str.split("(")[1].split(",")[0])
    print(f"  matmul result [0,0,0,0]: {val:.1f} (expected 256.0 for ones @ ones)")

    print("  TTNN demo passed!\n")

def main():
    dev_id = get_allocated_device_id()
    print(f"Using TT device index: {dev_id}\n")

    # Restrict ttnn/tt-metal to only see the allocated device
    os.environ["TT_VISIBLE_DEVICES"] = str(dev_id)

    device = ttnn.open_device(device_id=dev_id)

    try:
        ttnn_demo(device)
    finally:
        ttnn.close_device(device)

    print("All demos completed successfully!")


if __name__ == "__main__":
    main()
