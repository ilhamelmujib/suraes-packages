/* The few C library functions SQLite calls that the suraes runtime for wasm32-wasi does not provide
   (malloc, free, realloc, memcpy, memmove, memset, memcmp and strlen it does). */
#include <stddef.h>

void *memchr(const void *s, int c, size_t n) {
  const unsigned char *p = s;
  while (n--) { if (*p == (unsigned char)c) return (void *)p; p++; }
  return 0;
}
int strcmp(const char *a, const char *b) {
  while (*a && *a == *b) { a++; b++; }
  return (unsigned char)*a - (unsigned char)*b;
}
int strncmp(const char *a, const char *b, size_t n) {
  while (n && *a && *a == *b) { a++; b++; n--; }
  return n ? (unsigned char)*a - (unsigned char)*b : 0;
}
char *strchr(const char *s, int c) {
  for (;; s++) { if (*s == (char)c) return (char *)s; if (!*s) return 0; }
}
char *strrchr(const char *s, int c) {
  const char *r = 0;
  for (;; s++) { if (*s == (char)c) r = s; if (!*s) return (char *)r; }
}
size_t strspn(const char *s, const char *accept) {
  size_t n = 0;
  for (; s[n]; n++) { const char *a = accept; while (*a && *a != s[n]) a++; if (!*a) break; }
  return n;
}
size_t strcspn(const char *s, const char *reject) {
  size_t n = 0;
  for (; s[n]; n++) { const char *r = reject; while (*r && *r != s[n]) r++; if (*r) break; }
  return n;
}
double fabs(double x) { return __builtin_fabs(x); }
