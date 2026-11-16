# QEMU performance notes

The successful first BIOS boot was tested in **QEMU software emulation** (`-accel tcg`) inside Debian WSL2, with two emulated CPUs and 1536 MB of guest RAM. The development host exposed ~3.7 GiB RAM and used swap while QEMU and Firefox were open.

This does **not** establish how quickly the image runs on a physical computer or with virtualization acceleration.

## Quick actions
- Close Firefox when not needed inside the VM.
- **Shut down or close QEMU before building a new ISO** so it doesn't compete for RAM.
- The test helper defaults to 1536 MB guest RAM; do not increase it on a 3.7-GiB WSL2 memory allocation unless the host allocation is increased.
- If hardware acceleration is available and authorized, it will greatly help future testing; do not assume KVM works simply because `/dev/kvm` exists.
- Never disable Windows security features or change virtualization settings without reviewing the risks.

## Developer commands

```bash
cd ~/my-os
bash scripts/test-qemu.sh
```

The VM has a live ISO attached read-only, **no guest hard drive**, and no access to Windows disk partitions. For a manual override of RAM allocation:

```bash
TITANOS_VM_RAM_MB=1536 bash scripts/test-qemu.sh
```

This test still needs full application/network and UEFI verification.
