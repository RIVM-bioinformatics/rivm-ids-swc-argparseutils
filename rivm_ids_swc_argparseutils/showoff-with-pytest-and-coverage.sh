#!/bin/bash
cd "$(dirname "$(readlink -f "$0")")/.."

# example of an ideal-world, perfect covered testing suite
pytest tests/unit/parsers/test_hierarchicalconfigparser.py -s -v
coverage run --source=rivm_ids_swc_argparseutils -m pytest tests/unit/parsers/test_hierarchicalconfigparser.py
coverage report -m rivm_ids_swc_argparseutils/parsers/hierarchicalconfigparser.py

# example of a partially covered testing suite
pytest tests/unit/test_custom_types.py -s -v
coverage run --source=rivm_ids_swc_argparseutils -m pytest tests/unit/test_custom_types.py
coverage report -m rivm_ids_swc_argparseutils/custom_types.py

## This runs all tests from the repository root; pytest.ini sets python_files = *.py
#pytest . -s -v
#coverage run --source=rivm_ids_swc_argparseutils -m pytest
#coverage report

