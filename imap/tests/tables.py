# tables.py: writes tables.sur, the letters of the older character sets, from Python's codecs (its cp932, gbk, cp950, cp949 and the single-byte ones).
# A letter is three characters of 6 bits; U+FFFD where there is none.
import sys
B="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/"
def code(c): return B[c>>12&63]+B[c>>6&63]+B[c&63]
def one(b,enc):
    try: s=b.decode(enc)
    except UnicodeDecodeError: return 0xFFFD
    return ord(s) if len(s)==1 and ord(s)<0x40000 else 0xFFFD
out=["//! The letters of the older character sets: three characters of 6 bits for each. Written by tests/tables.py.\n"]
def table(name,doc,cells): out.append(f"/// {doc}\ninternal const {name} = \"{''.join(code(c) for c in cells)}\"\n")
single=['cp1250','cp1251','cp1252','cp1253','cp1254','cp1255','cp1256','cp1257','cp1258','iso8859-2','iso8859-3','iso8859-4','iso8859-5','iso8859-6','iso8859-7','iso8859-8','iso8859-10','iso8859-13','iso8859-14','iso8859-15','iso8859-16','cp874','koi8-r','koi8-u','mac-roman','cp866','cp437','cp850','cp852']
table('SINGLE','The upper half of each set with one byte for a letter, one after another in the order of `SETS`.',[ (lambda x: x if x!=0xFFFD or not e.startswith('cp125') else b)(one(bytes([b]),e)) for e in single for b in range(128,256)])
def sj(row,cell):
    lead=row//2; lead=lead+0x81 if lead<31 else lead+0xC1
    t=cell+(0x9F if row%2 else 0x40)
    if not row%2 and t>=0x7F: t+=1
    return bytes([lead,t])
table('JAPANESE','120 rows of 94: JIS X 0208 with the additions of Windows.',[one(sj(r,c),'cp932') for r in range(120) for c in range(94)])
table('CHINESE','GBK: lead bytes from 0x81, 190 each.',[one(bytes([l,t]),'gbk') for l in range(0x81,0xFF) for t in [*range(0x40,0x7F),*range(0x80,0xFF)]])
table('TAIWAN','Big5: lead bytes from 0xA1 to 0xF9, 157 each.',[one(bytes([l,t]),'cp950') for l in range(0xA1,0xFA) for t in [*range(0x40,0x7F),*range(0xA1,0xFF)]])
table('KOREAN','Windows 949: lead bytes from 0x81, 178 each.',[one(bytes([l,t]),'cp949') for l in range(0x81,0xFF) for t in [*range(0x41,0x5B),*range(0x61,0x7B),*range(0x81,0xFF)]])
open(sys.argv[1],'w').write('\n'.join(out)); print(single)
