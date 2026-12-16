// Offline test. No physical ports, no dependencies.
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm')
const html=fs.readFileSync(path.join(__dirname,'../Control.html'),'utf8')
const nodes={}
for(const m of html.matchAll(/<[^>]* id="([^"]+)"[^>]*>/g))nodes[m[1]]={textContent:'',value:m[0].match(/value="([^"]+)"/)?.[1],disabled:false,checked:false}
const ctx=vm.createContext({document:{getElementById:id=>nodes[id]},confirm:()=>true,navigator:{},console,assert:require('node:assert/strict'),setTimeout:()=>1,clearTimeout:()=>{}})
for(const m of html.matchAll(/<script>([\s\S]*?)<\/script>/g))vm.runInContext(m[1],ctx)
async function test(){
const hex=q=>Array.from(q,x=>x.toString(16).padStart(2,'0')).join('')
assert.equal(hex(command(1,3,2,2)),'01030002000265cb')
assert.equal(hex(command(1,6,0,1200)),'0106000004b08abe')
assert.equal(hex(command(1,6,18,1)),'010600120001e80f')
assert.equal(hex(command(1,6,18,0)),'01060012000029cf')
assert.throws(()=>command(0,6,18,1))
const q=command(1,3,2,2)
assert.throws(()=>decode(q,frame([1,131,2])))
assert.throws(()=>decode(q,frame([2,3,4,0,0,0,0])))
assert.throws(()=>decode(q,[1,3,4,0,0,0,0,0,0]))
assert.throws(()=>decode(q,frame([1,3,2,0,0])))
assert.throws(()=>decode(pair(1,500,100),frame([1,16,0,1,0,2])))
assert.equal(decode(q,frame([1,3,4,4,176,0,25]))[0],1200)
assert.equal(scaleOf([500,1000]),1);assert.equal(scaleOf([500,100]),10)
assert.throws(()=>scaleOf([500,10]))
assert.throws(()=>setValues(40,2,1));assert.throws(()=>setValues(1,8.01,1));assert.throws(()=>setValues(1,.999,10))
assert.equal(setValues(5,.1,1)[1],100);assert.equal(setValues(5,.1,10)[1],10)
assert.equal(setValues(25,3,10)[0],2500)
console.log('PASS CRC, Modbus 03/06/10, address, exceptional and malformed replies, scales and limits')
const click=async id=>{assert.equal(el(id).disabled,false,id);await el(id).onclick()}
async function start(k=1){
 await click('demo');assert.equal(last[18],0);assert(el('on').disabled&&el('apply').disabled)
 line.reg[1]=1000/k
 await click('verify');assert.equal(scale,k);assert(!el('apply').disabled)
}
async function arm(){await click('apply');el('verified').checked=true;buttons();assert(!el('on').disabled)}
for(let k of [1,10]){
 await start(k);await arm()
 assert.equal(last[1],100/k);assert.equal(last[0],500)
 await click('on');assert.equal(last[18],1);assert(el('apply').disabled)
 await click('off');assert.equal(last[18],0)
 await click('disconnect');assert.equal(line,null);assert(el('on').disabled)
}
console.log('PASS demo read, confirm, apply pair, on, off, disconnect at both scales')
for(const [reg,value] of [[5,500],[5,2400],[16,3],[18,1],[29,1],[85,751],[85,1],[93,1]]){
 await start();await arm()
 line.reg[reg]=value;const wire=line,old=wire.exchange;let writes=0
 wire.exchange=function(q){if(q[1]!==3)writes++;return old.call(this,q)}
 await click('on');assert.equal(writes,0);await click('disconnect')
}
await start();await arm();line.reg[0]=1200;await click('on');assert.equal(last[18],0);await click('disconnect')
await start();const exchange=line.exchange
line.exchange=function(q){if(q[1]===16)return;return exchange.call(this,q)}
await click('apply');assert.equal(target,'');assert(el('on').disabled);await click('disconnect')
await start();await arm();line.exchange=async()=>{throw Error('Timeout')}
await click('on');assert.equal(last,null);assert.equal(line,null);assert(el('on').disabled)
assert(el('state').textContent.includes('未知'))
console.log('PASS input, protection, output state, group, OPP, boot, stale state, missing write and lost link')
}
vm.runInContext('('+test.toString()+')()',ctx).catch(err=>{console.error(err);process.exitCode=1})
