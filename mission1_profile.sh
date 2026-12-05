#!/bin/zsh
# Mission 1: Non-sensitive system profile collection on macOS
# Avoids serial numbers, UUIDs, MAC addresses, and private IP addresses.

set -u

echo "=== OS & Kernel ==="
uname -m -r -s -v
sw_vers

echo ""
echo "=== CPU & Cache (sysctl) ==="
sysctl machdep.cpu.brand_string hw.physicalcpu hw.logicalcpu \
  hw.perflevel0.name hw.perflevel0.physicalcpu hw.perflevel0.logicalcpu \
  hw.perflevel0.l1icachesize hw.perflevel0.l1dcachesize hw.perflevel0.l2cachesize \
  hw.perflevel1.name hw.perflevel1.physicalcpu hw.perflevel1.logicalcpu \
  hw.perflevel1.l1icachesize hw.perflevel1.l1dcachesize hw.perflevel1.l2cachesize \
  hw.l3cachesize 2>&1

echo ""
echo "=== Memory ==="
sysctl hw.memsize vm.swapusage
system_profiler SPHardwareDataType SPMemoryDataType 2>/dev/null | grep -Ev 'Serial|UUID|Provisioning'

echo ""
echo "=== Storage ==="
df -h / /System/Volumes/Data

echo ""
echo "=== Network Interfaces (names only) ==="
ifconfig -l

echo ""
echo "=== Developer Tools ==="
python3 --version
git --version
