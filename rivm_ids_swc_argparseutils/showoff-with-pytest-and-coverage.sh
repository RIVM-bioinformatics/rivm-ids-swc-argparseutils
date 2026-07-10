#!/bin/bash
cd $(dirname $(readlink -f $0))

# example of an ideal-world, perfect covered testing suite
pytest parsers/hierarchicalconfigparser.py -s -v;
coverage run --source=. -m pytest parsers/hierarchicalconfigparser.py
coverage report -m parsers/hierarchicalconfigparser.py

# example of a partially covered testing suite
pytest custom_types.py -s -v;
coverage run --source=. -m pytest custom_types.py
coverage report -m custom_types.py

## This runs all tests downstream from ".", but only those configured in pytest.ini
## So: python_files = ["test_*.py", "*_test.py", "*.py"]
## Since momentarily all tests are still within-code, nothing is tested
#pytest . -s -v;
#coverage run --source=. -m pytest
#coverage report

