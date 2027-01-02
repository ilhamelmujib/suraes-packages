// Makes what tests/spec_test.sur reads out of the old tests for exceptions, with wabt (wasm-tools does not read their form).
// node legacy.mjs FOLDER-WITH-WABT SOURCES TO. Functions with tail calls are left out.
import fs from 'fs'; import path from 'path'; import {createRequire} from 'module'
const req=createRequire(process.argv[2]+'/'); const wabt=await req('wabt')()
const src=process.argv[3], out=process.argv[4]
const F={exceptions:true,multi_value:true,reference_types:true,bulk_memory:true,tail_call:true}
function forms(t){const r=[];let d=0,s=0,line=1,l0=1;for(let i=0;i<t.length;i++){const c=t[i];if(c=='\n')line++
 if(c==';'&&t[i+1]==';'){while(t[i]!='\n'&&i<t.length)i++;line++;continue}
 if(c=='('&&t[i+1]==';'){while(!(t[i]==';'&&t[i+1]==')'))i++;i++;continue}
 if(c=='"'){i++;while(t[i]!='"'){if(t[i]=='\\')i++;i++}continue}
 if(c=='('){if(!d){s=i;l0=line}d++}else if(c==')'){d--;if(!d)r.push([t.slice(s,i+1),l0])}}return r}
const noTail=s=>{let o=s;for(const[x]of forms(s.slice(1,-1)))if(/^\(\s*func/.test(x)&&/return_call/.test(x))o=o.replace(x,'');return o}
const val=s=>[...s.matchAll(/\((i32|i64|f32|f64)\.const ([^)\s]+)\)/g)].map(m=>{let v=m[2];if(m[1]=='f32'){const b=Buffer.alloc(4);b.writeFloatLE(+v);v=b.readUInt32LE()+''}if(m[1]=='f64'){const b=Buffer.alloc(8);b.writeDoubleLE(+v);v=b.readBigUInt64LE()+''}return{type:m[1],value:v.startsWith('0x')?BigInt(v)+'':v}})
for(const f of fs.readdirSync(src)){const n=f.replace('.wast','');const cs=[];let k=0
 const mod=(s)=>{const name=`${n}.${k++}.wasm`;const m=wabt.parseWat(name,noTail(s),F);fs.writeFileSync(path.join(out,name),Buffer.from(m.toBinary({}).buffer));return name}
 for(const[s,line]of forms(fs.readFileSync(path.join(src,f),'utf8'))){const h=s.match(/^\(\s*(\w+)/)[1]
  if(h=='module')cs.push({type:h,line,filename:mod(s)})
  else if(h=='register'){cs.push({type:h,line,as:s.match(/"([^"]*)"/)[1]})}
  else if(h=='assert_return'||h=='assert_trap'||h=='assert_exception'){const iv=forms(s.slice(1))[0];const rest=s.slice(1+s.slice(1).indexOf(iv[0])+iv[0].length)
   cs.push({type:h,line,action:{type:'invoke',field:iv[0].match(/"([^"]*)"/)[1],args:val(iv[0])},expected:val(rest),...(h=='assert_trap'?{text:rest.match(/"([^"]*)"/)[1]}:{})})}
  else if(h=='assert_invalid'){try{cs.push({type:h,line,filename:mod(forms(s.slice(1))[0][0]),text:''})}catch(e){console.log(n,line,'not made:',(e.message||'').split('\n')[1])}}
  else if(h!='assert_malformed')console.log('skipped',h,line)}
 fs.writeFileSync(path.join(out,n+'.json'),JSON.stringify({commands:cs}))}
