import {build} from 'esbuild';
import {readFileSync,writeFileSync} from 'node:fs';
const result=await build({entryPoints:['src/main.tsx'],bundle:true,minify:true,write:false,format:'iife',jsx:'automatic'});
const js=result.outputFiles[0].text.replace(/<\/script/gi,'<\\/script');
writeFileSync('persian-ocr-audit.html','<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Persian OCR Audit</title><style>'+readFileSync('src/style.css','utf8')+'</style><div id="root"></div><script>'+js+'</script></html>');
