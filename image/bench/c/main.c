// stb_image (public domain, no SIMD) on the workloads of ../README.md. `fetch.sh` gets the headers.
#define STB_IMAGE_IMPLEMENTATION
#define STB_IMAGE_WRITE_IMPLEMENTATION
#define STB_IMAGE_RESIZE_IMPLEMENTATION
#include "stb_image.h"
#include "stb_image_write.h"
#include "stb_image_resize.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

static const char *dir;
static const char *only;
static double now(void) { struct timespec t; clock_gettime(CLOCK_MONOTONIC, &t); return t.tv_sec * 1000.0 + t.tv_nsec / 1e6; }
static int want(const char *n) { return !only || !*only || strcmp(only, n) == 0; }
static unsigned char *rd(const char *name, int *len) {
    char p[1024]; snprintf(p, sizeof p, "%s/%s", dir, name);
    FILE *f = fopen(p, "rb"); if (!f) { fprintf(stderr, "cannot read %s\n", p); exit(1); }
    fseek(f, 0, SEEK_END); *len = ftell(f); fseek(f, 0, SEEK_SET);
    unsigned char *b = malloc(*len); fread(b, 1, *len, f); fclose(f); return b;
}
#define BENCH(NAME, N, ...) do { double best = 1e18; long out = 0; for (int i_ = 0; i_ < (N); i_++) { double t_ = now(); __VA_ARGS__; double d_ = now() - t_; if (d_ < best) best = d_; } printf("%s %.2f %ld\n", NAME, best, out); fflush(stdout); } while (0)

struct sink { size_t n; };
static void count(void *ctx, void *data, int size) { ((struct sink *)ctx)->n += size; }

int main(int argc, char **argv) {
    dir = getenv("IMG_DATA") ? getenv("IMG_DATA") : "data";
    only = argc > 1 ? argv[1] : getenv("ONLY");
    struct { const char *name, *file; int n; } d[] = {
        {"png_decode_photo1080", "photo1080.png", 7}, {"png_decode_photo4k", "photo4k.png", 5},
        {"png_decode_screen1080", "screen1080.png", 7}, {"png_decode_screen4k", "screen4k.png", 5},
        {"jpeg_decode_photo1080", "photo1080.jpg", 7}, {"jpeg_decode_photo4k", "photo4k.jpg", 5},
        {"jpeg_decode_photo1080_444", "photo1080_q75_444.jpg", 7}, {"jpeg_decode_screen1080", "screen1080.jpg", 7}};
    for (int k = 0; k < 8; k++) if (want(d[k].name)) {
        int len; unsigned char *b = rd(d[k].file, &len);
        BENCH(d[k].name, d[k].n, { int w, h, c; unsigned char *p = stbi_load_from_memory(b, len, &w, &h, &c, 3); out = w; free(p); });
    }
    const char *pe[][2] = {{"png_encode_photo1080", "photo1080.png"}, {"png_encode_photo4k", "photo4k.png"}, {"png_encode_screen1080", "screen1080.png"}};
    for (int k = 0; k < 3; k++) if (want(pe[k][0])) {
        int len, w, h, c; unsigned char *b = rd(pe[k][1], &len); unsigned char *img = stbi_load_from_memory(b, len, &w, &h, &c, 3);
        stbi_write_png_compression_level = 6;
        BENCH(pe[k][0], 3, { struct sink s = {0}; stbi_write_png_to_func(count, &s, w, h, 3, img, w * 3); out = s.n; });
    }
    const char *je[][2] = {{"jpeg_encode_photo1080", "photo1080.png"}, {"jpeg_encode_photo4k", "photo4k.png"}};
    for (int k = 0; k < 2; k++) if (want(je[k][0])) {
        int len, w, h, c; unsigned char *b = rd(je[k][1], &len); unsigned char *img = stbi_load_from_memory(b, len, &w, &h, &c, 3);
        BENCH(je[k][0], 5, { struct sink s = {0}; stbi_write_jpg_to_func(count, &s, w, h, 3, img, 90); out = s.n; });
    }
    if (want("resize_4k_thumb")) {
        int len, w, h, c; unsigned char *b = rd("photo4k.png", &len); unsigned char *img = stbi_load_from_memory(b, len, &w, &h, &c, 3);
        unsigned char *o = malloc(256 * 144 * 3);
        BENCH("resize_4k_thumb", 5, { stbir_resize_uint8_generic(img, w, h, 0, o, 256, 144, 0, 3, -1, 0, STBIR_EDGE_CLAMP, STBIR_FILTER_CATMULLROM, STBIR_COLORSPACE_LINEAR, NULL); out = 256; });
    }
    if (want("totensor_224")) {
        int len, w, h, c; unsigned char *b = rd("thumb224.png", &len); unsigned char *img = stbi_load_from_memory(b, len, &w, &h, &c, 3);
        float mean[3] = {0.485f, 0.456f, 0.406f}, std[3] = {0.229f, 0.224f, 0.225f};
        float *o = malloc(sizeof(float) * 3 * w * h);
        BENCH("totensor_224", 9, { for (int y = 0; y < h; y++) for (int x = 0; x < w; x++) for (int ch = 0; ch < 3; ch++) o[ch * w * h + y * w + x] = (img[(y * w + x) * 3 + ch] / 255.0f - mean[ch]) / std[ch]; __asm__ volatile("" : : "r"(o) : "memory"); out = h; });
    }
    if (want("startup")) {
        double t = now(); int len, w, h, c; unsigned char *b = rd("kodim23.png", &len); unsigned char *img = stbi_load_from_memory(b, len, &w, &h, &c, 3);
        printf("startup %.2f %d\n", now() - t, w % 2); (void)img;
    }
    return 0;
}
