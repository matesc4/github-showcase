// Run only on an ephemeral GitHub-hosted Linux x64 runner. Do not execute on a workstation.
import {spawnSync} from "node:child_process";
import {createHash, randomBytes} from "node:crypto";
import {chmodSync, mkdirSync, mkdtempSync, readFileSync, realpathSync, rmSync} from "node:fs";
import {basename, dirname, join, relative, sep} from "node:path";
import {fileURLToPath} from "node:url";
import assert from "node:assert/strict";
import {readyEndpointUIDs, complete, progressDeadlineExceeded, assertBlocked, assertRecovered} from "./evidence.mjs";

const KIND_VERSION = "v0.33.0";
const KIND_SHA256 = "aee6151561422756b764a4ae28e7f44cda5af5a9eead3cc9985112b1de8d8e0d";
const K8S_VERSION = "v1.37.0";
const NODE_IMAGE = "kindest/node:v1.37.0@sha256:a1ed56cfb0e7b93589bdf97c8cd566405a265939e3620fc4f5de89adff580ae5";
const src = dirname(fileURLToPath(import.meta.url));
const ns = "readiness-lab";
const sleep = ms => new Promise(resolve => setTimeout(resolve, ms));
let phase = "environment gate";
function gate(env = process.env) {
  assert.ok(process.platform === "linux" && process.arch === "x64" &&
    env.GITHUB_ACTIONS === "true" && env.RUNNER_ENVIRONMENT === "github-hosted" &&
    env.RUNNER_OS === "Linux" && env.RUNNER_ARCH === "X64" && env.RUNNER_TEMP,
    "only run on an ephemeral GitHub-hosted Linux x64 runner");
  for (const key of ["DOCKER_HOST","DOCKER_CONTEXT","DOCKER_TLS_VERIFY","DOCKER_CERT_PATH","KUBECONFIG"]) {
    assert.ok(!env[key], "refuse existing Docker/Kubernetes context overrides");
  }
}

async function main() {
  gate();
  const runnerTemp = realpathSync(process.env.RUNNER_TEMP);
  const temp = mkdtempSync(join(runnerTemp, "showcase-readiness-"));
  const cleanPath = !relative(runnerTemp,temp).includes(sep) && basename(temp).startsWith("showcase-readiness-");
  assert.ok(cleanPath, "unexpected temporary directory");
  const cluster = "showcase-readiness-" + randomBytes(8).toString("hex");
  const context = "kind-" + cluster;
  const kubeconfig = join(temp,"kubeconfig");
  const dockerConfig = join(temp,"docker");
  mkdirSync(dockerConfig);
  // Only a narrow subprocess environment. No existing GitHub token, cloud credentials,
  // user kubeconfig, Docker login, agent socket or inherited credential variables.
  const env = {
    PATH: process.env.PATH || "/usr/bin:/bin", HOME:temp, TMPDIR:temp,
    LANG:"C.UTF-8", DOCKER_CONFIG:dockerConfig, DOCKER_HOST:"unix:///var/run/docker.sock",
    KUBECONFIG:kubeconfig, KIND_EXPERIMENTAL_PROVIDER:"docker"
  };
  const kind = join(temp,"kind"), kubectl = join(temp,"kubectl");
  let attempted = false;
  let outcome;
  function command(label, bin, args, timeout = 30000) {
    const p = spawnSync(bin,args,{env, encoding:"utf8",timeout,maxBuffer:8*1024*1024, cwd:temp});
    // Never print raw output (including temporary kubeconfig paths or cluster addresses).
    if(p.error || p.status !== 0) throw new Error(label + " failed or timed out");
    return p.stdout.trim();
  }
  function download(url,file){
    command("verified HTTPS download","curl",["--fail","--silent","--show-error","--location",
      "--proto","=https","--proto-redir","=https","--tlsv1.2","--max-time","120","--output",file,url],135000);
  }
  function sha(file){return createHash("sha256").update(readFileSync(file)).digest("hex");}
  function k(args,timeout=40000){return command("isolated kubectl " + args[0],kubectl,[
    "--kubeconfig",kubeconfig,"--context",context,"--namespace",ns,"--request-timeout=30s",...args
  ],timeout);}
  function json(args){return JSON.parse(k([...args,"-o","json"]));}
  const deploy = () => json(["get","deployment","readiness-demo"]);
  const slices = () => json(["get","endpointslices","-l","kubernetes.io/service-name=readiness-demo"]);
  const pods = () => json(["get","pods","-l","app=readiness-demo"]);
  async function waitFor(label,predicate,seconds) {
    const until = Date.now()+seconds*1000;
    do{
      const data = predicate();
      if(data) return data;
      await sleep(2000);
    }while(Date.now()<until);
    throw new Error(label + " timed out");
  }
  function checkService(){
    const body = k(["exec","readiness-client","--","/bin/busybox","wget","-qO-","-T","5",
      "http://readiness-demo:8080/healthz"]);
    assert.equal(body,"ready","unexpected HTTP response");
  }
  try{
    phase = "local Docker and verified tool downloads";
    assert.match(command("local Linux Docker","docker",["info","--format","{{.OSType}}/{{.Architecture}}"]), /^linux\/(x86_64|amd64)$/);
    download("https://github.com/kubernetes-sigs/kind/releases/download/"+KIND_VERSION+"/kind-linux-amd64",kind);
    assert.equal(sha(kind),KIND_SHA256,"kind release digest mismatch");
    chmodSync(kind,0o700);
    // Version is fixed; Kubernetes publishes the matching checksum on its release endpoint.
    const release = "https://dl.k8s.io/release/"+K8S_VERSION+"/bin/linux/amd64/kubectl";
    download(release,kubectl);
    const checksumFile = join(temp,"kubectl.sha256");
    download(release+".sha256",checksumFile);
    const expected = readFileSync(checksumFile,"utf8").trim();
    assert.match(expected,/^[a-f0-9]{64}$/);
    assert.equal(sha(kubectl),expected,"kubectl release digest mismatch");
    chmodSync(kubectl,0o700);
    assert.match(command("kind version",kind,["version"]), /^kind v0\.33\.0\b/);
    const client = JSON.parse(command("kubectl version",kubectl,["version","--client","-o","json"]));
    assert.equal(client.clientVersion.gitVersion,K8S_VERSION);
    phase = "disposable cluster creation";
    const oldClusters = command("list isolated kind clusters",kind,["get","clusters"]).split(/\s+/);
    assert.ok(!oldClusters.includes(cluster),"unique cluster already exists");
    attempted = true;
    command("create disposable cluster",kind,["create","cluster","--name",cluster,"--image",NODE_IMAGE,
      "--kubeconfig",kubeconfig,"--wait","150s"],240000);
    const cfg = JSON.parse(k(["config","view","-o","json"]));
    assert.equal(cfg["current-context"],context);
    assert.equal(cfg.contexts.length,1);
    assert.equal(cfg.clusters.length,1);
    assert.equal(cfg.users.length,1);
    const api = new URL(cfg.clusters[0].cluster.server);
    assert.equal(api.protocol,"https:");
    assert.equal(api.hostname,"127.0.0.1");
    assert.equal(json(["get","nodes"]).items.length,1);
    k(["create","namespace",ns]);
    k(["apply","-f",join(src,"readiness-lab.json")]);

    phase = "initial ready workload and Service";
    const initial = await waitFor("baseline deployment",()=>{
      const d = deploy();
      const ids = readyEndpointUIDs(slices());
      if(complete(d) && ids.length === 2) return {deployment:d,uids:ids};
    },180);
    const revision = initial.deployment.metadata.annotations["deployment.kubernetes.io/revision"];
    assert.match(revision,/^[1-9][0-9]*$/);
    await waitFor("in-cluster client",()=>{
      const p = json(["get","pod","readiness-client"]);
      return p.status?.conditions?.some(c=>c.type==="Ready" && c.status==="True");
    },120);
    checkService();

    phase = "intentional readiness regression";
    // Intentionally break only the disposable workload's readiness path.
    k(["patch","deployment","readiness-demo","--type=json","-p",JSON.stringify([{
      op:"replace", path:"/spec/template/spec/containers/0/readinessProbe/httpGet/path",value:"/missing"
    }])]);
    await waitFor("ProgressDeadlineExceeded",()=>progressDeadlineExceeded(deploy()),120);
    const blocked = assertBlocked(deploy(),pods(),slices(),initial.uids);
    // Old endpoints still serve; do not infer uninterrupted availability from three samples.
    checkService();

    phase = "workload rollback and Service recovery";
    k(["rollout","undo","deployment/readiness-demo","--to-revision="+revision]);
    const recovered = await waitFor("rollback",()=>{
      const d = deploy();
      const s = slices();
      if(complete(d) && readyEndpointUIDs(s).length===2 &&
        d.spec.template.spec.containers[0].readinessProbe.httpGet.path==="/healthz"){
        return assertRecovered(d,s);
      }
    },180);
    checkService();

    outcome = {lab:"readiness-rollout",status:"passed",observedAtUtc:new Date().toISOString(),
      kind:KIND_VERSION,kubernetes:K8S_VERSION,
      baseline:{readyReplicas:2,readyEndpoints:2,http:"ready"},
      regression:{...blocked,http:"ready"},
      rollback:{...recovered,http:"ready"}};
  }finally{
    try{
      if(attempted) command("delete this disposable cluster",kind,["delete","cluster","--name",cluster,
        "--kubeconfig",kubeconfig],120000);
    }catch(error){
      phase = "named cluster cleanup";
      throw error;
    }finally{
      if(cleanPath) rmSync(temp,{recursive:true,force:true});
    }
  }
  // Print only a successful observed summary, after named cluster cleanup succeeds.
  console.log(JSON.stringify({...outcome,cleanup:"completed"},null,2));
}
main().catch(error=>{
  // All assertion messages and command labels are controlled. Suppress values and stack traces.
  console.error("Readiness lab failed at " + phase + "; no success evidence produced.");
  process.exitCode = 1;
});
