#!/bin/bash
set -e

echo "Generating comparison report..."

python -c "
from src.benchmarking.reporter import generate_comparison_report
generate_comparison_report()
"

echo "Report generated in reports/"
