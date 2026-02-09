# Memory Bench

This repo runs a minimal "Hello, world!" in Java (GraalVM JIT & native), Go, and JavaScript (d8), then captures maximum resident set size (RSS) using `/usr/bin/time -v`.

## Prerequisites

```shell
git submodule update --init
```

- `java` (GraalVM) and `javac` on PATH
- `native-image` (GraalVM native-image) on PATH
- `go` on PATH
- `d8` on PATH, build d8 see https://github.com/Changqing-JING/OftenUsedBuildCommand/blob/main/V8.md
- `cmake` on PATH
- `clang` or `gcc` installed
- `/usr/bin/time`

## Run

```bash
chmod +x scripts/bench.sh
./scripts/bench.sh
```

The output is CSV:

```
language,max_rss_kb
java-hotspot,117260 KB
java-graalvm,117140 KB
java-graalvm-native,7004 KB
go,3512 KB
javascript,18860 KB
assemblyscript,4280 KB
```
