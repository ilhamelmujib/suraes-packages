# sandbox

**Programs of others inside yours:** a WebAssembly interpreter that gives them nothing but what you hand over. For plugins, rules that customers write, and code from a model. Pure Suraes, no other package.

```sh
suraes add sandbox # or sandbox@0.1.0
```

Needs Suraes 0.7.

```suraes
import std.fs
import std.net
import std.time
import pkg.sandbox.{Limits, Store, World, read, run}

fun main() {
    // built with: suraes build plugin.sur --target wasm32-wasi -o plugin.wasm
    let plugin = read(fs.readBytes("plugin.wasm").unwrap()).unwrap()
    let store = Store(Limits(memory: 64 << 20))
    let until = time.steady() + 1.0
    store.mayGoOn = some({ time.steady() < until })
    when run(plugin, World(output: { b -> print(net.text(b) ?? "") }), store) {
        ok(code) -> print("It ended with {code}.")
        err(e) -> print("It was stopped: {e.message()}")
    }
}
```

`run` is for whole programs (`_start`, WASI): they read what `input` gives them, and write to `output` and `errors`. A module with functions of its own is begun and called:

```suraes
let store = Store()
store.function("host", "add", [I32, I32], [I32]) { c -> c.give(.i32(c.int(0) + c.int(1))) }
let module = store.begin(read(bytes)?)?
print(module.call("sum", [.i32(7)])?)
```

| | |
|---|---|
| `read(bytes)` | the module, with every function checked before anything runs |
| `Store(Limits(…))` | what modules run in: memory, values on the stack, calls in each other, entries of tables |
| `store.mayGoOn` | asked every so many steps; `false` ends what runs with "stopped" |
| `store.function(module, name, params, results) { c -> … }` | something of yours that they can call; also `global`, `memory`, `table` |
| `Call` | `int(i)`, `signed(i)`, `double(i)`, `float(i)`, `give(value)`, `memory()`, `stop(reason)` |
| `Memory` | `read(at, n)`, `write(at, bytes)`, `number(at)`: nothing outside of it is reached |
| `store.begin(module)` | an `Instance`: `call(name, values)`, `global(name)` |
| `store.share(instance, name)` | the next module can import what this one exports |

## Good to know

- There are no files, no network and no other programs. `World` has the words, the variables, what is read and what is written.
- It is version 2.0 of the standard without vectors, and the exceptions that compilers wrote before version 3.0. Its 27,431 core tests pass (those for the binary form, without the vectors), and the old ones for exceptions: `sh tools/spec.sh FOLDER` gets and runs them.
- An endless loop costs nothing but its time: it is asked about `mayGoOn` after 2 million steps, some hundredths of a second.
- A `Store` is used by one task at a time. What a function of yours waits for, the program waits for.
- `input` may wait, so a program can be talked with: a line in, a line out.

## Speed

It interprets, so it is for plugins and not for heavy sums: `fib(35)`, 30 million calls, takes 1.7 s on an Apple M5, where a browser's compiler takes 0.09 s.

## Not there

- Vectors (SIMD), threads, tail calls, memory with 64-bit addresses, more than one memory, and the garbage collector of version 3.0.
- Files of WASI, and its second version (components).
- Tasks of a Suraes program inside: they run one after the other.
