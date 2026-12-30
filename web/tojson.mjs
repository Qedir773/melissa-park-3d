// data/*.mpk və city.bin -> public/*.json (başlıq + base64 həndəsə): açıq linkdə yalnız adi veb formatları verilir
import fs from 'fs';
for(const f of fs.readdirSync('data/m')){ const b=fs.readFileSync('data/m/'+f), l=b.readUInt32LE(0); fs.writeFileSync('public/m/'+f.replace('.mpk','.json'),`{"h":${b.subarray(4,4+l).toString('utf8')},\n"b":"${b.subarray(4+l).toString('base64')}"}`) }
fs.writeFileSync('public/city.json',`{"b":"${fs.readFileSync('data/city.bin').toString('base64')}"}`);
