#!/usr/bin/env bash
set -euo pipefail

g++ -std=c++11 -O2 tests.cpp -o tests
./tests | tee test_results.txt

g++ -std=c++11 -O2 experiment.cpp -o experiment
./experiment | tee experiment_output.txt

g++ -std=c++11 -O2 trace_experiment.cpp -o trace_experiment
./trace_experiment | tee trace_output.txt

g++ -std=c++11 -O2 scale_experiment.cpp -o scale_experiment
./scale_experiment 20000 | tee scale_output.txt
