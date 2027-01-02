# writes src/machine.sur: the loop goes through a tree of ifs
import re
L={}  # op -> (length, body lines)
def o(op,n,body): L[op]=(n,body.strip('\n'))
A='raw.word(pc + 4)'
def R(k): return f'fp + raw.word(pc + {k*4})'
d,a,b=R(1),R(2),R(3)
o(0,3,f'raw.st({d}, raw.ld({a}))')
o(1,2,f'''left -= raw.word(pc + 4)
if left < 0 {{
    if !store.goesOn(left) {{ return store.trap("stopped") }}
    left = store.left
}}''')
def jump(cond,k): return f'pc += if {cond} {{ raw.word(pc + {k*4}) }} else {{ {k*4+4} }}'
o(2,0,'pc += raw.word(pc + 4)')
o(3,0,jump(f'raw.ld({R(1)}) != 0',2))
o(4,0,jump(f'raw.ld({R(1)}) == 0',2))
OUT='store.trap("out of bounds memory access")'
def load(op,size,rd):
    o(op,4,f'''let p = raw.ld({a}) + raw.ld32(pc + 12)
if p + {size} > size {{ return {OUT} }}
raw.st({d}, {rd})''')
def store(op,size,wr):
    o(op,4,f'''let p = raw.ld({R(1)}) + raw.ld32(pc + 12)
if p + {size} > size {{ return {OUT} }}
{wr}(memory + p, raw.ld({R(2)}))''')
m='memory + p'
load(5,4,f'raw.ld32({m})'); store(6,4,'raw.st32'); load(7,8,f'raw.ld({m})'); store(8,8,'raw.st'); load(9,1,f'raw.ld8({m})'); store(10,1,'raw.st8')
load(56,1,f'raw.ld8s({m}) & M'); load(57,2,f'raw.ld16({m})'); load(58,2,f'raw.ld16s({m}) & M'); store(59,2,'raw.st16'); load(60,1,f'raw.ld8s({m})'); load(61,2,f'raw.ld16s({m})'); load(62,4,f'raw.ld32s({m})')
o(11,0,f'''let to = raw.ld(functions + raw.word(pc + 4) * 8)
let base = {R(2)}
pc += 12
if raw.ld(to) == 0 {{
    store.left = left
    if !store.host(to, base, instance, depth) {{ return false }}
    left = store.left
    (memory, size) = store.memoryOf(instance)
}} else {{
    if base + raw.ld(to + 8) > end || depth >= most {{ return store.trap("call stack exhausted") }}
    raw.st(calls + depth * 24, pc)
    raw.st(calls + depth * 24 + 8, fp)
    raw.st(calls + depth * 24 + 16, f)
    depth += 1
    (fp, f) = (base, to)
    enter(fp, f)
    pc = raw.ld(f)
    if raw.ld(f + 48) != instance {{
        instance = raw.ld(f + 48)
        functions = raw.ld(instance + 24)
        globals = raw.ld(instance + 8)
        (memory, size) = store.memoryOf(instance)
    }}
}}''')
call=L[11][1]
o(13,0,f'''let table = raw.ld(raw.ld(instance + 16) + raw.word(pc + 4) * 8)
let i = raw.ld({R(3)})
if i >= raw.ld(table + 8) {{ return store.trap("undefined element") }}
let to = raw.ld(raw.ld(table) + i * 8)
if to == 0 {{ return store.trap("uninitialized element") }}
if raw.ld(to + 56) != raw.ld(raw.ld(instance + 32) + raw.word(pc + 8) * 8) {{ return store.trap("indirect call type mismatch") }}
let base = {R(4)}
pc += 20
'''+'\n'.join(call.split('\n')[3:]))
o(12,0,'''depth -= 1
if depth < ground {
    store.left = left
    return true
}
pc = raw.ld(calls + depth * 24)
fp = raw.ld(calls + depth * 24 + 8)
f = raw.ld(calls + depth * 24 + 16)
if raw.ld(f + 48) != instance {
    instance = raw.ld(f + 48)
    functions = raw.ld(instance + 24)
    globals = raw.ld(instance + 8)
}
(memory, size) = store.memoryOf(instance)''')
o(14,3,f'raw.st({d}, raw.ld(raw.ld(globals + raw.word(pc + 8))))')
o(15,3,f'raw.st(raw.ld(globals + raw.word(pc + 8)), raw.ld({R(1)}))')
def cmp(k,x,y):
    U='UInt64.wrap'
    X,Y=f'raw.ld({x})',f'raw.ld({y})'
    X3,Y3=f'raw.ld32s({x})',f'raw.ld32s({y})'
    return [f'{X} == {Y}',f'{X} != {Y}',f'{X3} < {Y3}',f'{X} < {Y}',f'{X3} <= {Y3}',f'{X} <= {Y}',
            f'{X} == {Y}',f'{X} != {Y}',f'{X} < {Y}',f'{U}({X}) < {U}({Y})',f'{X} <= {Y}',f'{U}({X}) <= {U}({Y})'][k]
for k in range(12):
    o(16+k,0,jump(cmp(k,R(1),R(2)),3))
    o(28+k,4,f'raw.st({d}, if {cmp(k,a,b)} {{ 1 }} else {{ 0 }})')
X,Y=f'raw.ld({a})',f'raw.ld({b})'
def bi(op,e): o(op,4,f'raw.st({d}, {e})')
bi(40,f'({X} + {Y}) & M'); bi(41,f'({X} - {Y}) & M'); bi(42,f'{X}.wrappingMul({Y}) & M')
bi(43,f'{X} & {Y}'); bi(44,f'{X} | {Y}'); bi(45,f'{X} ^ {Y}')
bi(46,f'{X} << ({Y} & 31) & M'); bi(47,f'{X} >> ({Y} & 31)'); bi(48,f'raw.ld32s({a}) >> ({Y} & 31) & M')
bi(49,f'{X}.wrappingAdd({Y})'); bi(50,f'{X}.wrappingSub({Y})'); bi(51,f'{X}.wrappingMul({Y})')
bi(52,f'{X} << ({Y} & 63)'); bi(53,f'shifted({X}, {Y} & 63)'); bi(54,f'{X} >> ({Y} & 63)')
o(55,5,f'raw.st({d}, raw.ld(if raw.ld({a}) != 0 {{ {b} }} else {{ {R(4)} }}))')
o(63,3,f'raw.st({d}, raw.ld32({a}))'); o(64,3,f'raw.st({d}, raw.ld32s({a}))')
for base,g,s in ((65,'raw.real64','raw.setReal64'),(73,'raw.real32','raw.setReal32')):
    for k,c in enumerate('+-*/'): o(base+k,4,f'{s}({d}, {g}({a}) {c} {g}({b}))')
    for k,c in enumerate(['==','!=','<','<=']): o(base+4+k,4,f'raw.st({d}, if {g}({a}) {c} {g}({b}) {{ 1 }} else {{ 0 }})')
o(81,4,f'raw.st({d}, raw.ld32(pc + 8) | raw.word(pc + 12) << 32)')
o(82,0,f'''let i = raw.ld({R(1)})
let n = raw.word(pc + 8)
pc += raw.word(pc + 12 + (if i < n {{ i }} else {{ n }}) * 4)''')
APART='''store.left = left
let n = apart.one(store, op, pc, fp, instance)
if n <= 0 {
    if n == 0 { return false }
    // (an exception: who is asked first is the function it comes from)
    let to = store.catcher(pc + (if op == ops.THROW { 16 } else { 8 }), fp, f, depth, ground)
    if to == 0 { return store.trap("uncaught exception") }
    (pc, fp, f, depth) = (to, store.caughtFp, store.caughtIn, store.caughtDepth)
    instance = raw.ld(f + 48)
    functions = raw.ld(instance + 24)
    globals = raw.ld(instance + 8)
} else { pc += n * 4 }
left = store.left
(memory, size) = store.memoryOf(instance)'''
names={}
for line in open('src/ops.sur'):
    mm=re.match(r'public const (\w+) = (\d+)$',line.strip())
    if mm and mm.group(1) not in('WIDE','APART'): names.setdefault(int(mm.group(2)),mm.group(1))
w={0:8,1:5,2:3,3:3,4:3,5:10,6:7,7:5,8:5,9:5,10:3,11:3,12:3,13:1,14:2,15:2,40:10,41:5,42:2,43:4,44:2,45:2,46:4,47:3,48:1,49:4,50:2,51:3,52:1,53:2,55:2}
for k in range(16,28): w[k]=3
for k in (65,66,67): w[k]=3
ops=sorted(L)
W=[w.get(k,.4) for k in ops]+[2]
# optimal alphabetic tree, by the weight each has
N=len(W)
P=[0]
for x in W:P.append(P[-1]+x)
C=[[0]*(N+1) for _ in range(N+1)];S={}
for ln in range(2,N+1):
    for i in range(0,N-ln+1):
        j=i+ln
        best=min((C[i][k]+C[k][j],k) for k in range(i+1,j))
        C[i][j]=best[0]+P[j]-P[i];S[i,j]=best[1]
print('mean depth',C[0][N]/P[N])
out=[]
def emit(i,j,ind):
    p=' '*ind
    if j-i==1:
        if i==N-1: body=APART
        else:
            n,body=L[ops[i]]
            if n: body+=f'\npc += {n*4}'
        for l in body.split('\n'): out.append(p+l)
        return
    k=S[i,j]
    lim=96 if k==N-1 else ops[k]
    # (say which instruction a leaf is)
    out.append(f'{p}if op < {"ops.APART" if lim==96 else lim} {{'+('' if k-i>1 else f' // {lname(i)}'))
    emit(i,k,ind+4)
    out.append(f'{p}}} else {{'+('' if j-k>1 else f' // {lname(k)}'))
    emit(k,j,ind+4)
    out.append(f'{p}}}')
def lname(i):
    if i==N-1: return 'those apart'
    k=ops[i]; n=k
    while n not in names: n-=1
    return names[n]+(f' + {k-n}' if k!=n else '')
emit(0,N,12)
HEAD='''//! Runs what `check` made of a module. One loop goes from instruction to instruction; which one it is, is asked in halves, so that what
//! comes often is found after few questions. This file is written by `tools/machine.py`, from the instructions and how often they come.

import apart
import ops
import raw
import store.{Store}

const M = 0xffffffff

@inline
fun shifted(v: Int, n: Int) -> Int = if n == 0 { v } else { v >> n & ~(-1 << (64 - n)) }

/// The locals begin as 0, and the constants are put where the code looks for them.
@inline
unsafe fun enter(fp: Int, f: Int) {
    var p = fp + raw.ld(f + 16) * 8
    let end = p + raw.ld(f + 24) * 8
    while p < end {
        raw.st(p, 0)
        p += 8
    }
    let n = raw.ld(f + 40) * 8
    if n != 0 {
        let (from, to) = (raw.ld(f + 32), fp + raw.ld(f + 104))
        var i = 0
        while i < n {
            raw.st(to + i, raw.ld(from + i))
            i += 8
        }
    }
}

/// Runs the function `first` with its values at `base`, where what it gives is then. `false` when it stopped: `store.why` says why.
public fun run(store: Store, first: Int, base: Int) -> Bool {
    unsafe {
        let calls = store.calls
        let end = store.stack + store.limits.stack
        let most = store.limits.calls
        let ground = store.depth + 1
        var depth = ground
        if base + raw.ld(first + 8) > end || depth >= most { return store.trap("call stack exhausted") }
        var (fp, f) = (base, first)
        enter(fp, f)
        var pc = raw.ld(f)
        var instance = raw.ld(f + 48)
        var functions = raw.ld(instance + 24)
        var globals = raw.ld(instance + 8)
        var (memory, size) = store.memoryOf(instance)
        var left = store.left
        loop {
            let op = raw.word(pc)
'''
open('src/machine.sur','w').write(HEAD+'\n'.join(out)+'\n        }\n    }\n}\n')
