import {openSync, statSync, fstatSync, readSync, closeSync, constants} from "node:fs";
import core from "./core.js";
const paths=process.argv.slice(2);
const strict=paths[0]==="--strict";
if(strict) paths.shift();
if(paths.length!==2 || paths.some(path=>path.startsWith("--"))){
  console.error("Usage: node compare.mjs [--strict] LEFT.gguf RIGHT.gguf");process.exitCode=2;
} else {
  function prefix(path){
    // Reject devices and pipes before opening; nonblocking open plus fstat also
    // guards against a path being swapped for a FIFO between the two checks.
    if(!statSync(path).isFile())throw new Error("not a regular file");
    const fd=openSync(path,constants.O_RDONLY | (constants.O_NONBLOCK ?? 0));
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
    const report=core.compare(left,right);
    console.log(JSON.stringify(report,null,2));
    if(strict) process.exitCode=core.strictExitCode(report);
  }catch(e){console.error("Comparison stopped:",e.code||e.message);process.exitCode=1;}
}

