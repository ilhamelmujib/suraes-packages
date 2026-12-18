"""The benchmark program of huggingface_hub (same modes as the suraes one).

  main.py noop
  main.py file REPO FILE
  main.py snapshot REPO [PATTERN…]
  main.py warm REPO FILE N          (a HEAD to the Hub for each lookup)
  main.py offline REPO FILE N       (local only)
"""
import sys
import time


def main():
    a = sys.argv
    mode = a[1] if len(a) > 1 else "noop"
    if mode == "noop":
        import huggingface_hub  # noqa: F401  (what a program pays to have the library)
        return
    from huggingface_hub import hf_hub_download, snapshot_download

    if mode == "file":
        print(hf_hub_download(a[2], a[3]))
    elif mode == "snapshot":
        print(snapshot_download(a[2], allow_patterns=a[3:] or None))
    elif mode in ("warm", "offline"):
        n = int(a[4])
        t = time.time()
        for _ in range(n):
            last = hf_hub_download(a[2], a[3], local_files_only=(mode == "offline"))
        dt = time.time() - t
        print(last)
        print("lookup_ms", dt * 1000.0 / n)


main()
