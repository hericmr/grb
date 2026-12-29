#!/bin/sh
# Uso: ./medir.sh [medir|teste]. Mede ou confere só a física dos veículos.
cd "$(dirname "$0")"; J=deps/JoltPhysics; make .build/native/libJolt.a || exit 1
g++ -std=gnu++17 -O2 -DNDEBUG -fno-rtti -msse2 -mfpmath=sse -I$J -c mecanica/carro.cpp -o .build/native/carro.o || exit 1
g++ -std=gnu++17 -O1 mecanica/${1:-medir}.cpp .build/native/carro.o .build/native/libJolt.a -lpthread -o .build/native/${1:-medir} && nice .build/native/${1:-medir}
