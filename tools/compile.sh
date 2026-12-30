#!/bin/bash
set -eu
mkdir -p build
g++ -O3 -std=c++17 -march=native -ffast-math -fopenmp ${CPPFLAGS:-} tools/scene.cpp -l:libembree4.so.4 -o build/scene
