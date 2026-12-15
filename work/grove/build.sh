set -e
clang++ -std=c++17 -fobjc-arc -O3 -framework Foundation -framework Metal renderer.mm -o render
