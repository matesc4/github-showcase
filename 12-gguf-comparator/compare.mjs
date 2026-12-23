import {openSync, fstatSync, readSync, closeSync} from "node:fs";
import core from "./core.js";
const paths=process.argv.slice(2);
if(paths.length!==2){
  console.error("Usage: node compare.mjs LEFT.gguf RIGHT.gguf");process.exitCode=2;
} else {
  function prefix(path){
    const fd=openSync(path,"r");
    try{
      const info=fstatSync(fd);
      if(!info.isFile())throw new Error("not a regular file");
      const data=Buffer.alloc(Math.min(info.size,core.LIMIT.bytes));
      let n=0,r;while(n<data.length && (r=readSync(fd,data,n,data.length-n,n))>0)n+=r;
      return data.subarray(0,n);
    }finally{closeSync(fd);}
  }
  try{
    const left=core.parse(prefix(paths[0])),right=core.parse(prefix(paths[1]));
    console.log(JSON.stringify(core.compare(left,right),null,2));
  }catch(e){console.error("Comparison stopped:",e.code||e.message);process.exitCode=1;}
}

