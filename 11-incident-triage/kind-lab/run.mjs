// Run only on an ephemeral GitHub-hosted Linux x64 runner. Do not execute on a workstation.
import {spawnSync} from "node:child_process";
import {createHash, randomBytes} from "node:crypto";
import {chmodSync, mkdirSync, mkdtempSync, readFileSync, realpathSync, rmSync} from "node:fs";
import {basename, dirname, join, relative, sep} from "node:path";
import {fileURLToPath} from "node:url";
import assert from "node:assert/strict";
import {readyEndpointUIDs, complete, progressDeadlineExceeded, assertBlocked, assertRecovered,
  assertProbeMatches, budgetMatches} from "./evidence.mjs";

const KIND_VERSION = "v0.33.0";
const KIND_SHA256 = "aee6151561422756b764a4ae28e7f44cda5af5a9eead3cc9985112b1de8d8e0d";
const K8S_VERSION = "v1.37.0";
const NODE_IMAGE = "kindest/node:v1.37.0@sha256:a1ed56cfb0e7b93589bdf97c8cd566405a265939e3620fc4f5de89adff580ae5";
const src = dirname(fileURLToPath(import.meta.url));
const ns = "readiness-lab";
const sleep = ms => new Promise(resolve => setTimeout(resolve, ms));
let phase = "environment gate", operation = "environment gate";
let primaryFailure, cleanupFailure;
function errorCode(error) {
  // Do not emit exception message, arguments, stdout/stderr, paths or stack.
  if (typeof error?.code === "string" && /^(ERR_ASSERTION|EACCES|EPERM|ENOENT|ETIMEDOUT|ENOBUFS|EIO|EEXIST|EPIPE|EINVAL|EXIT_[0-9]{1,3}|SIGNAL_SIG[A-Z0-9]+|WAIT_TIMEOUT)$/.test(error.code)) return error.code;
  if (error instanceof SyntaxError) return "INVALID_JSON";
  if (error instanceof TypeError) return "INVALID_SHAPE";
  return "FAILED";
}
function failure(error) { return {phase,operation,code:errorCode(error)}; }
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
    operation = label;
    const p = spawnSync(bin,args,{env, encoding:"utf8",timeout,maxBuffer:8*1024*1024, cwd:temp});
    // Never print raw output (including temporary kubeconfig paths or cluster addresses).
    if(p.error) throw p.error;
    if(p.status !== 0) {
      const error = new Error("subprocess failed");
      error.code = Number.isInteger(p.status) ? "EXIT_"+p.status :
        typeof p.signal==="string" ? "SIGNAL_"+p.signal : "FAILED";
      throw error;
    }
    return p.stdout.trim();
  }
  function download(url,file){
    command("verified HTTPS download","curl",["--fail","--silent","--show-error","--location",
      "--proto","=https","--proto-redir","=https","--tlsv1.2","--max-time","120","--output",file,url],135000);
  }
  function sha(file){return createHash("sha256").update(readFileSync(file)).digest("hex");}
  function k(args,timeout=40000){return command("isolated kubectl " + args[0] + (["get","patch","create","rollout","exec"].includes(args[0]) ? " " + args[1] : ""),kubectl,[
    "--kubeconfig",kubeconfig,"--context",context,"--namespace",ns,"--request-timeout=30s",...args
  ],timeout);}
  function json(args){
    const value = k([...args,"-o","json"]);
    operation = "parse kubectl " + args[0] + " " + args[1];
    return JSON.parse(value);
  }
  const deploy = () => json(["get","deployment","readiness-demo"]);
  const budget = () => json(["get","poddisruptionbudget","readiness-demo"]);
  const slices = () => json(["get","endpointslices","-l","kubernetes.io/service-name=readiness-demo"]);
  const pods = () => json(["get","pods","-l","app=readiness-demo"]);
  async function waitFor(label,predicate,seconds) {
    const until = Date.now()+seconds*1000;
    do{
      const data = predicate();
      if(data) return data;
      await sleep(2000);
    }while(Date.now()<until);
    operation = "wait for " + label;
    throw Object.assign(new Error("wait timed out"),{code:"WAIT_TIMEOUT"});
  }
  async function checkSteadyState(desired) {
    return waitFor("probe and disruption budget",()=>{
      const d = deploy();
      if (!complete(d)) return;
      const pdb = budget();
      operation = "check committed readiness probe and disruption budget";
      assertProbeMatches(desired,d);
      if (budgetMatches(pdb,d)) return {probeMatchesGit:true, disruptionsAllowed:pdb.status.disruptionsAllowed};
    },60);
  }
  function checkService(){
    const body = k(["exec","readiness-client","--","/bin/busybox","wget","-qO-","-T","5",
      "http://readiness-demo:8080/healthz"]);
    operation = "validate in-cluster HTTP response";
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
    phase = "apply versioned Kustomize resources";
    const resources = JSON.parse(readFileSync(join(src,"readiness-lab.json"),"utf8"));
    const desired = resources.items.find(r=>r.kind==="Deployment" && r.metadata.name==="readiness-demo");
    assert.ok(desired);
    k(["apply","-k",src]);

    phase = "initial ready workload and Service";
    const initial = await waitFor("baseline deployment",()=>{
      const d = deploy();
      const observedSlices = slices();
      operation = "validate baseline EndpointSlices and Deployment";
      const ids = readyEndpointUIDs(observedSlices);
      if(complete(d) && ids.length === 2) return {deployment:d,uids:ids};
    },180);
    const revision = initial.deployment.metadata.annotations["deployment.kubernetes.io/revision"];
    operation = "validate baseline deployment revision";
    assert.match(revision,/^[1-9][0-9]*$/);
    const baselineChecks = await checkSteadyState(desired);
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
    const blockedDeployment = deploy(), blockedPods = pods(), blockedSlices = slices();
    operation = "validate blocked Deployment, Pod readiness and old EndpointSlice UIDs";
    const blocked = assertBlocked(blockedDeployment,blockedPods,blockedSlices,initial.uids);
    // Old endpoints still serve; do not infer uninterrupted availability from three samples.
    checkService();

    phase = "workload rollback and Service recovery";
    k(["rollout","undo","deployment/readiness-demo","--to-revision="+revision]);
    const recovered = await waitFor("rollback",()=>{
      const d = deploy();
      const s = slices();
      operation = "validate recovered Deployment and EndpointSlices";
      if(complete(d) && readyEndpointUIDs(s).length===2 &&
        d.spec.template.spec.containers[0].readinessProbe.httpGet.path==="/healthz"){
        return assertRecovered(d,s);
      }
    },180);
    const rollbackChecks = await checkSteadyState(desired);
    checkService();

    outcome = {lab:"readiness-rollout",status:"passed",observedAtUtc:new Date().toISOString(),
      kind:KIND_VERSION,kubernetes:K8S_VERSION,
      baseline:{readyReplicas:2,readyEndpoints:2,http:"ready",...baselineChecks},
      regression:{...blocked,http:"ready"},
      rollback:{...recovered,http:"ready",...rollbackChecks}};
  }catch(error){
    primaryFailure = failure(error);
    throw error;
  }finally{
    try{
      if(attempted) command("delete this disposable cluster",kind,["delete","cluster","--name",cluster,
        "--kubeconfig",kubeconfig],120000);
    }catch(error){
      phase = "named cluster cleanup";
      cleanupFailure = failure(error);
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
  const errors = [primaryFailure || cleanupFailure || failure(error), ...(primaryFailure && cleanupFailure ? [cleanupFailure] : [])];
  for(const entry of errors) console.error("Readiness lab failed: " + JSON.stringify(entry) + "; no success evidence produced.");
  process.exitCode = 1;
});
