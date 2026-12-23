#!/bin/sh
# For the compiler of .ci/compiler.txt up to 122d10ac683e, which asks the C library for
# `_setjmp`: only msvcrt.dll has that name, the UCRT of this machine calls the same function
# `__intrinsic_setjmp`. This adds the name to the MinGW-w64 found through `gcc`. Later
# compilers do not need it: remove this file with the next change of .ci/compiler.txt.
set -eu
cc=${CC:-gcc}
ar=${AR:-ar}
dir=$(mktemp -d)
printf '.text\n.globl _setjmp\n_setjmp:\n    jmp *__imp___intrinsic_setjmp(%%rip)\n' > "$dir/suraes_setjmp.s"
(cd "$dir" && "$cc" -c suraes_setjmp.s -o suraes_setjmp.o)
"$ar" rs "$("$cc" -print-file-name=libmingwex.a)" "$dir/suraes_setjmp.o"
rm -r "$dir"
