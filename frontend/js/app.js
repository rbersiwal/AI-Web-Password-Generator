const $ = id => document.getElementById(id);
async function api(url, options={}) {
  const response = await fetch(url,{headers:{"Content-Type":"application/json"},...options});
  const data = await response.json().catch(()=>({}));
  if(!response.ok) throw new Error(data.error || "Something went wrong.");
  return data;
}
function message(text, error=false){$("message").textContent=text;$("message").style.color=error?"#ff9aa8":"#91a0bb";}
function updateLength(){$("lengthValue").textContent=$("length").value;}
$("length").addEventListener("input",updateLength);
function scorePassword(p){let n=0;if(p.length>=12)n++;if(/[a-z]/.test(p)&&/[A-Z]/.test(p))n++;if(/\d/.test(p))n++;if(/[^A-Za-z0-9]/.test(p))n++;return n;}
function showPassword(p){$("result").value=p;$("lengthText").textContent=`${p.length} characters`;const s=scorePassword(p);$("strengthText").textContent=["Weak","Fair","Good","Strong","Excellent"][s];$("bar").style.width=`${s*25}%`;}
async function generate(){try{const opts={length:+$("length").value};["uppercase","lowercase","numbers","symbols"].forEach(k=>opts[k]=$(k).checked);const d=await api("/api/generate",{method:"POST",body:JSON.stringify(opts)});showPassword(d.password);message("A new secure password is ready.");}catch(e){message(e.message,true);}}
$("generate").onclick=generate;
$("copy").onclick=async()=>{if(!$("result").value)return message("Generate a password first.",true);await navigator.clipboard.writeText($("result").value);message("Password copied to clipboard.");};
$("memorable").onclick=async()=>{try{const d=await api("/api/generate/memorable",{method:"POST",body:JSON.stringify({preferences:$("preferences").value})});showPassword(d.password);message(d.source==="openai"?"Generated with AI.":"Generated locally (AI key not configured or unavailable).");}catch(e){message(e.message,true);}};
async function refreshVault(){try{const me=await api("/api/me");$("authPanel").hidden=true;$("vaultPanel").hidden=false;$("authStatus").textContent="SIGNED IN";$("welcome").textContent=`Welcome, ${me.username}`;const d=await api("/api/passwords");$("savedList").innerHTML="";if(!d.passwords.length)$("savedList").textContent="No saved passwords yet.";d.passwords.forEach(p=>{const el=document.createElement("div");el.className="saved-item";const head=document.createElement("div");head.className="saved-head";const name=document.createElement("strong");name.textContent=p.label;const del=document.createElement("button");del.className="delete";del.textContent="Delete";del.onclick=async()=>{await api(`/api/passwords/${p.id}`,{method:"DELETE"});refreshVault();};head.append(name,del);const val=document.createElement("div");val.className="saved-value";val.textContent=p.password;el.append(head,val);$("savedList").append(el);});}catch{$("authPanel").hidden=false;$("vaultPanel").hidden=true;$("authStatus").textContent="NOT SIGNED IN";}}
async function auth(endpoint){try{const d=await api(endpoint,{method:"POST",body:JSON.stringify({username:$("username").value,password:$("authPassword").value})});message(d.message||"Signed in.");await refreshVault();}catch(e){message(e.message,true);}}
$("register").onclick=()=>auth("/api/register");$("login").onclick=()=>auth("/api/login");$("registerNav").onclick=()=>$("username").focus();$("loginNav").onclick=()=>$("username").focus();
$("logout").onclick=async()=>{await api("/api/logout",{method:"POST"});refreshVault();};
$("save").onclick=async()=>{if(!$("result").value)return message("Generate a password first.",true);try{const d=await api("/api/passwords",{method:"POST",body:JSON.stringify({label:$("label").value||"Untitled",password:$("result").value})});message(d.message);$("label").value="";refreshVault();}catch(e){message(e.message,true);}};
refreshVault();generate();
