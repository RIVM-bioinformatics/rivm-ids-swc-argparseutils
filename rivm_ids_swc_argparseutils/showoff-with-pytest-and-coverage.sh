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

# example of dynamic help action tests
pytest tests/unit/test_actions.py -s -v
coverage run --source=rivm_ids_swc_argparseutils -m pytest tests/unit/test_actions.py
coverage report -m rivm_ids_swc_argparseutils/actions.py

# example of argparse argument label tests
pytest tests/unit/test_argumentlabels.py -s -v
coverage run --source=rivm_ids_swc_argparseutils -m pytest tests/unit/test_argumentlabels.py
coverage report -m rivm_ids_swc_argparseutils/argumentlabels.py

# example of FASTA validation tests
pytest tests/unit/formats/test_fasta.py -s -v
coverage run --source=rivm_ids_swc_argparseutils -m pytest tests/unit/formats/test_fasta.py
coverage report -m rivm_ids_swc_argparseutils/formats/fasta.py

# example of numeric range validation tests
pytest tests/unit/test_numeric.py -s -v
coverage run --source=rivm_ids_swc_argparseutils -m pytest tests/unit/test_numeric.py
coverage report -m rivm_ids_swc_argparseutils/numeric.py

# example of argparse shortcut tests
pytest tests/unit/test_shortcuts.py -s -v
coverage run --source=rivm_ids_swc_argparseutils -m pytest tests/unit/test_shortcuts.py
coverage report -m rivm_ids_swc_argparseutils/shortcuts.py

## This runs all tests from the repository root; pytest.ini sets python_files = *.py
#pytest . -s -v
#coverage run --source=rivm_ids_swc_argparseutils -m pytest
#coverage report

