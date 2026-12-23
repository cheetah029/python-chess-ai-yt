#!/bin/bash
# Run r32's homestead removal right after r32+i6+slot3's invariance (coordinator), then the rest.
cd /Users/ag/Code/python-chess-ai-yt/.agents/sweep3c
until grep -q "done x22 r32+i6+slot3" .out/driver_status; do sleep 5; done
for p in $(pgrep -f driver_r32.sh); do kill $p; done
sleep 2
pkill -f "stage3.py r32+i6+slot3"
pkill -f "property_variant.py r32+i6+slot3"
echo "D driver stopped to run r32 homestead first $(date +%H:%M:%S)" >> .out/driver_status
echo "cg_r32_t0.95 homestead" | bash tools/sweep3c/stage3.sh
echo "D done s3 cg_r32_t0.95 homestead $(date +%H:%M:%S)" >> .out/driver_status
for g in nim corridor homestead; do echo "r32+i6+slot3 $g"; done | bash tools/sweep3c/stage3.sh
echo "D done s3 r32+i6+slot3 $(date +%H:%M:%S)" >> .out/driver_status
echo "D ALL_DONE $(date +%H:%M:%S)" >> .out/driver_status
bash tools/sweep3c/queue2.sh x6
