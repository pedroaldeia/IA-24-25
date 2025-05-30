#!/bin/bash

INPUT_DIR="sample-nuruominoboards"
OUTPUT_DIR="output"
TIME_LIMIT=2  # seconds

mkdir -p "$OUTPUT_DIR"

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[0;33m' # Added for warning messages
NC='\033[0m'

for input_file in "$INPUT_DIR"/*.txt; do
    filename=$(basename -- "$input_file")
    filename_no_ext="${filename%.txt}"
    output_file="$OUTPUT_DIR/$filename_no_ext.out"
    reference_output="$INPUT_DIR/$filename_no_ext.out"

    echo "Running nuruomino.py with input: $input_file"
    echo "Output will be saved to: $output_file"

    # Use 'timeout' for Linux/macOS or 'gtimeout' for macOS (if installed via Homebrew)
    # Check for gtimeout first, then fallback to timeout
    if command -v gtimeout &> /dev/null; then
        TIMEOUT_CMD="gtimeout $TIME_LIMIT"
    elif command -v timeout &> /dev/null; then
        TIMEOUT_CMD="timeout $TIME_LIMIT"
    else
        echo -e "${RED}Error: 'timeout' or 'gtimeout' command not found. Please install one.${NC}"
        exit 1
    fi

    if $TIMEOUT_CMD python3 nuruomino.py < "$input_file" > "$output_file"; then
        # Finished within time limit
        if [[ ! -f "$reference_output" ]]; then
            echo -e "${YELLOW}⚠️ Reference output missing: $reference_output${NC}"
            echo "Skipping comparison for $filename"
            echo "-------------------------------------"
            continue
        fi

        # Use diff with options for broader compatibility:
        # -u: Produce a unified diff (shows context)
        # -w: Ignore all whitespace (including leading/trailing and differences within lines)
        # --strip-trailing-cr: Ignore carriage return differences at end of line (for Windows/Unix line endings)
        # Note: -b (ignore amount of whitespace) is implicitly covered by -w (ignore all whitespace).
        # We can't use -Z (ignore trailing whitespace) as it's not supported by your diff.
        # However, -w usually handles most common trailing whitespace issues in practice.
        if diff -u -w --strip-trailing-cr "$reference_output" "$output_file" > /dev/null; then
            echo -e "${GREEN}✅ Test PASSED for $filename${NC}"
        else
            echo -e "${RED}❌ Test FAILED for $filename${NC}"
            echo -e "${RED}Differences for $filename:${NC}"
            # Rerun diff without piping to null to show the actual differences
            diff -u -w --strip-trailing-cr "$reference_output" "$output_file"
        fi
    else
        # timeout exited with non-zero = time limit exceeded or error
        echo -e "${RED}⏰ Time limit exceeded or error for $filename${NC}"
        # Optional: remove partial output file if you want
        # rm -f "$output_file"
    fi

    echo "-------------------------------------"
done

echo "All Nuruomino boards processed."