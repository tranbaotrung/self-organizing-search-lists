@echo off
setlocal

g++ -std=c++11 -O2 tests.cpp -o tests.exe
if errorlevel 1 exit /b 1
tests.exe > test_results.txt
if errorlevel 1 exit /b 1

g++ -std=c++11 -O2 experiment.cpp -o experiment.exe
if errorlevel 1 exit /b 1
experiment.exe > experiment_output.txt
if errorlevel 1 exit /b 1

g++ -std=c++11 -O2 trace_experiment.cpp -o trace_experiment.exe
if errorlevel 1 exit /b 1
trace_experiment.exe > trace_output.txt
if errorlevel 1 exit /b 1

g++ -std=c++11 -O2 scale_experiment.cpp -o scale_experiment.exe
if errorlevel 1 exit /b 1
scale_experiment.exe 20000 > scale_output.txt
if errorlevel 1 exit /b 1

echo All programs completed. See the output .txt files.
