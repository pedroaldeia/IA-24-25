#!/bin/bash

INPUT_DIR="sample-nuruominoboards"
OUTPUT_DIR="output"

mkdir -p "$OUTPUT_DIR"

# ANSI color codes for output
RED='\033[0;31m'
GREEN='\033[0;32m'
NC='\033[0m' # No Color

for input_file in "$INPUT_DIR"/*.txt; do
    filename=$(basename -- "$input_file")
    filename_no_ext="${filename%.txt}"
    output_file="$OUTPUT_DIR/$filename_no_ext.out"
    reference_output="$INPUT_DIR/$filename_no_ext.out"

    echo "Running nuruomino.py with input: $input_file"
    echo "Output will be saved to: $output_file"

    python3 nuruomino.py < "$input_file" > "$output_file"

    # Check if reference output file exists
    if [[ ! -f "$reference_output" ]]; then
        echo -e "${RED}Reference output file missing: $reference_output${NC}"
        echo "Skipping comparison for $filename"
        echo "-------------------------------------"
        continue
    fi

    # Compare generated output with reference output
    if diff -q "$reference_output" "$output_file" > /dev/null; then
        echo -e "${GREEN}✅ Test PASSED for $filename${NC}"
    else
        echo -e "${RED}❌ Test FAILED for $filename${NC}"
    fi
    echo "-------------------------------------"
done

echo "All Nuruomino boards processed."
