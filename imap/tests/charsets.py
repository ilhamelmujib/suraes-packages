# charsets.py: for each set, every letter that Python's codec knows, in lines of "set bytes utf-8" (both in hex), 50 letters a line
sets="cp1250 cp1251 cp1252 cp1253 cp1254 cp1255 cp1256 cp1257 cp1258 iso8859-1 iso8859-2 iso8859-3 iso8859-4 iso8859-5 iso8859-6 iso8859-7 iso8859-8 iso8859-9 iso8859-10 iso8859-13 iso8859-14 iso8859-15 iso8859-16 cp874 koi8-r koi8-u mac-roman cp866 cp437 cp850 cp852 shift_jis cp932 euc-jp iso-2022-jp gb2312 gbk big5 euc-kr cp949 utf-16 utf-16le utf-16be utf-7 utf-8".split()
for s in sets:
    good=[]
    for c in [*range(0xA0,0xD800),*range(0xE000,0xFFFD),*range(0x1F300,0x1F600)]:
        ch=chr(c)
        try:
            # (Python's own big5 differs from Windows in seven signs)
            codec='cp950' if s=='big5' else s
            b=ch.encode(codec)
            if b.decode(codec)!=ch: continue
        except UnicodeError: continue
        if len(b)>3 and s[:3]!='utf' and s!='iso-2022-jp' or 0xF8F0<=c<=0xF8F3 or s=='gb2312' and c in (0xB7,0x30FB,0x2014,0x2015) or s=='euc-jp' and b[0]==0x8F or s=='iso8859-1' and c<0xA0: continue
        good.append(ch)
    n=s.replace('iso8859','iso-8859').replace('mac-roman','macintosh')
    if s[:4]=='cp12' or s=='cp874': n='windows-'+s[2:]
    for i in range(0,len(good),50):
        t='a'+''.join(good[i:i+50])+' z'
        # the Japanese sets are read as Windows and browsers do, which differs for these letters
        want=t.translate(str.maketrans('¢£¬‖−〜¥‾','￠￡￢∥－～\\~')) if s in ('shift_jis','euc-jp','iso-2022-jp') else t
        print(n,t.encode(codec).hex(),want.encode().hex())
