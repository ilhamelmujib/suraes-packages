
### startup
| client | wall | cpu | rss | n |
|---|---:|---:|---:|---:|
| suraes | 0.003 | 0.000 | 1.5 | 10 |
| suraes (no verify) | 0.003 | 0.000 | 1.5 | 10 |
| python | 0.016 | 0.010 | 15.4 | 10 |
| python (xet, high-perf) | 0.016 | 0.005 | 15.4 | 10 |
| python (no xet) | 0.016 | 0.010 | 15.4 | 10 |
| rust sync | 0.005 | 0.000 | 6.6 | 10 |
| rust tokio | 0.004 | 0.000 | 6.6 | 10 |

### offline
| client | wall | cpu | rss | lookup_ms | n |
|---|---:|---:|---:|---:|---:|
| suraes | 0.008 | 0.000 | 1.7 | 0.002 | 7 |
| suraes (no verify) | 0.008 | 0.000 | 1.7 | 0.002 | 7 |
| python | 0.199 | 0.180 | 45.6 | 0.040 | 7 |
| python (xet, high-perf) | 0.200 | 0.180 | 45.5 | 0.040 | 7 |
| python (no xet) | 0.200 | 0.180 | 45.6 | 0.040 | 7 |
| rust sync | 0.024 | 0.010 | 6.8 | 0.010 | 7 |
| rust tokio | 0.024 | 0.010 | 6.9 | 0.010 | 7 |

### warm
| client | wall | cpu | rss | lookup_ms | n |
|---|---:|---:|---:|---:|---:|
| suraes | 0.006 | 0.000 | 2.1 | 0.144 | 7 |
| suraes (no verify) | 0.006 | 0.000 | 2.2 | 0.132 | 7 |
| python | 0.129 | 0.110 | 48.0 | 0.522 | 7 |
| python (xet, high-perf) | 0.130 | 0.110 | 48.0 | 0.522 | 7 |
| python (no xet) | 0.130 | 0.110 | 47.9 | 0.510 | 7 |
| rust sync | 0.005 | 0.000 | 7.2 | 0.012 | 7 |
| rust tokio | 0.005 | 0.000 | 7.2 | 0.011 | 7 |

### lookup1
| client | wall | cpu | rss | lookup_ms | n |
|---|---:|---:|---:|---:|---:|
| suraes | 0.003 | 0.000 | 1.6 | 0.028 | 7 |
| suraes (no verify) | 0.003 | 0.000 | 1.6 | 0.027 | 7 |
| python | 0.119 | 0.100 | 45.6 | 0.122 | 7 |
| python (xet, high-perf) | 0.119 | 0.100 | 45.5 | 0.125 | 7 |
| python (no xet) | 0.119 | 0.100 | 45.5 | 0.124 | 7 |
| rust sync | 0.005 | 0.000 | 6.8 | 0.037 | 7 |
| rust tokio | 0.004 | 0.000 | 6.8 | 0.030 | 7 |

### snapshot
| client | wall | cpu | rss | n |
|---|---:|---:|---:|---:|
| suraes | 0.014 | 0.020 | 3.4 | 7 |
| suraes (no verify) | 0.013 | 0.020 | 3.4 | 7 |
| python | 0.193 | 0.230 | 49.2 | 7 |
| python (xet, high-perf) | 0.194 | 0.230 | 49.2 | 7 |
| python (no xet) | 0.193 | 0.230 | 49.1 | 7 |
| rust sync | 0.039 | 0.010 | 7.9 | 7 |
| rust tokio | 0.031 | 0.050 | 13.4 | 7 |

### cold
| client | wall | cpu | rss | mbps | n |
|---|---:|---:|---:|---:|---:|
| suraes | 1.175 | 1.250 | 7.9 | 267.8 | 3 |
| suraes (no verify) | 0.073 | 0.090 | 6.9 | 4281.8 | 3 |
| python | 0.295 | 0.250 | 351.6 | 1065.4 | 3 |
| python (xet, high-perf) | 0.303 | 0.260 | 354.4 | 1039.7 | 3 |
| python (no xet) | 0.273 | 0.250 | 351.7 | 1151.7 | 3 |
| rust sync | 0.195 | 0.170 | 7.5 | 1610.5 | 3 |
| rust tokio | 0.126 | 0.080 | 27.6 | 2493.3 | 3 |
