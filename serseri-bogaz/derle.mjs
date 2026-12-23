import{build}from'esbuild';import fs from'fs';import z from'zlib';
const o=await build({entryPoints:['src/main.js'],bundle:true,minify:true,format:'esm',write:false,target:'es2022'});
const js=o.outputFiles[0].text.replace(/<\/script/g,'<\\/script'),v=z.gzipSync(fs.readFileSync('src/dunya.json'),{level:9}).toString('base64');
fs.writeFileSync('index.html',fs.readFileSync('sablon.html','utf8').replace('/*VERI*/',()=>v).replace('/*KOD*/',()=>js));console.log('index.html',(fs.statSync('index.html').size/1048576).toFixed(2),'MB');
