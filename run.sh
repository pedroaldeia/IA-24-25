#!/bin/bash

INPUT_DIR="sample-nuruominoboards"
OUTPUT_DIR="output"
TIME_LIMIT=2  # seconds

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

    # Run with timeout
    # For GNU timeout (Linux):
    if gtimeout $TIME_LIMIT python3 nuruomino.py < "$input_file" > "$output_file"; then
        # Finished within time limit
        if [[ ! -f "$reference_output" ]]; then
            echo -e "${RED}Reference output missing: $reference_output${NC}"
            echo "Skipping comparison for $filename"
            echo "-------------------------------------"
            continue
        fi

        if diff -q "$reference_output" "$output_file" > /dev/null; then
            echo -e "${GREEN}✅ Test PASSED for $filename${NC}"
        else
            echo -e "${RED}❌ Test FAILED for $filename${NC}"
        fi
    else
        # timeout exited with non-zero = time limit exceeded or error
        echo -e "${RED}⏰ Time limit exceeded for $filename${NC}"
        # Optional: remove partial output file if you want
        # rm -f "$output_file"
    fi

    echo "-------------------------------------"
done

echo "All Nuruomino boards processed."
