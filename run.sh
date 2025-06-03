#!/bin/bash

INPUT_DIR="sample-nuruominoboards"
OUTPUT_DIR="output"
TIME_LIMIT=10  # seconds

mkdir -p "$OUTPUT_DIR"

RED='\033[0;31m'
GREEN='\033[0;32m'
NC='\033[0m'

for input_file in "$INPUT_DIR"/*.txt; do
    filename=$(basename -- "$input_file")
    filename_no_ext="${filename%.txt}"
    output_file="$OUTPUT_DIR/$filename_no_ext.out"
    reference_output="$INPUT_DIR/$filename_no_ext.out"

    echo "Running nuruomino.py with input: $input_file"
    echo "Output will be saved to: $output_file"

    # Capture start time in nanoseconds
    start_time_ns=$(date +%s%N)

    # Run with timeout
    if gtimeout $TIME_LIMIT python3 nuruomino.py < "$input_file" > "$output_file"; then
        # Capture end time in nanoseconds and calculate duration
        end_time_ns=$(date +%s%N)
        duration_ns=$((end_time_ns - start_time_ns))
        duration_ms=$((duration_ns / 1000000)) # Convert nanoseconds to milliseconds
        duration_sec=$(echo "scale=3; $duration_ns / 1000000000" | bc) # Convert nanoseconds to seconds with 3 decimal places
        echo "⏱️ Time taken: ${duration_ms}ms (${duration_sec} seconds)"

        if [[ ! -f "$reference_output" ]]; then
            echo -e "${RED}Reference output missing: $reference_output${NC}"
            echo "Skipping comparison for $filename"
            echo "-------------------------------------"
            continue
        fi

        if diff --ignore-all-space -q "$reference_output" "$output_file" > /dev/null; then
            echo -e "${GREEN}✅ Test PASSED for $filename${NC}"
        else
            echo -e "${RED}❌ Test FAILED for $filename${NC}"
        fi
    else
        # Capture end time in nanoseconds even if timeout failed
        end_time_ns=$(date +%s%N)
        duration_ns=$((end_time_ns - start_time_ns))
        duration_ms=$((duration_ns / 1000000)) # Convert nanoseconds to milliseconds
        duration_sec=$(echo "scale=3; $duration_ns / 1000000000" | bc) # Convert nanoseconds to seconds with 3 decimal places
        echo -e "${RED}⏰ Time limit exceeded for $filename${NC}"
        echo "⏱️ Time taken before timeout: ${duration_ms}ms (${duration_sec} seconds)"
        # Optionally: rm -f "$output_file"
    fi

    echo "-------------------------------------"
done

echo "All Nuruomino boards processed."