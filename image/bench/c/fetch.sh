#!/bin/sh
# Gets the public-domain stb headers that main.c needs.
cd "$(dirname "$0")"
for f in stb_image.h stb_image_write.h; do
    [ -f $f ] || curl -sL -o $f https://raw.githubusercontent.com/nothings/stb/master/$f
done
[ -f stb_image_resize.h ] || curl -sL -o stb_image_resize.h https://raw.githubusercontent.com/nothings/stb/master/deprecated/stb_image_resize.h
