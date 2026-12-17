(() => {
  "use strict";
  const $ = id => document.getElementById(id);
  const input = $("inputCode");
  const terminal = $("terminalBody");
  const passMap = {fold:"const-fold",const:"const-prop",copy:"copy",cse:"cse",algebra:"algebraic",peephole:"peephole",dce:"dce"};
  const example = `a = 10
b = 20
t1 = a + b
t2 = t1 * 2
t3 = t2 + 0
unused = 100
return t3`;

  function lineCount(value) { return value.trim() ? value.replace(/\r/g,"").split("\n").length : 0; }
  function updateEditor() {
    const count = Math.max(1, lineCount(input.value));
    $("lineNumbers").textContent = Array.from({length:count},(_,i)=>i+1).join("\n");
    $("inputCount").textContent = `${lineCount(input.value)} lines`;
  }
  function updatePassCount() {
    const count = document.querySelectorAll(".pass-grid input:checked").length;
    $("passCount").textContent = `${count} selected`;
  }
  function showTerminal(content, kind="normal") {
    terminal.replaceChildren();
    const pre = document.createElement("pre");
    pre.className = kind === "error" ? "terminal-output terminal-error" : "terminal-output";
    pre.textContent = content;
    terminal.appendChild(pre);
    $("outputCount").textContent = `${lineCount(content)} lines`;
  }
  function setStatus(message, ok=true) {
    $("runStatus").innerHTML = `<i class="status-dot" style="background:${ok ? "#55c98a" : "#dc796e"}"></i> ${message}`;
  }
  async function execute() {
    const source = input.value.trim();
    if (!source) { showTerminal("Input required. Enter TAC instructions in the editor.", "error"); setStatus("Input required",false); return; }
    const selected = [...document.querySelectorAll(".pass-grid input:checked")].map(x=>passMap[x.value]);
    $("executeBtn").disabled = true;
    $("executeBtn").textContent = "Executing…";
    setStatus("Running Python optimizer…");
    const started = performance.now();
    try {
      const response = await fetch("/api/optimize", {
        method:"POST", headers:{"Content-Type":"application/json"},
        body:JSON.stringify({source,passes:selected})
      });
      const data = await response.json();
      if (!response.ok) throw new Error(data.error || "Optimization failed");
      const result = data.optimized || "# No instructions remain after optimization.";
      showTerminal(result);
      const stats = Object.entries(data.stats || {}).map(([name,value])=>`${name}: ${value}`).join("  |  ");
      const meta = document.createElement("div");
      meta.className = "terminal-meta";
      meta.textContent = `✓ Optimization complete${stats ? "  ·  "+stats : ""}`;
      terminal.appendChild(meta);
      $("outputCount").textContent = `${lineCount(result)} output lines`;
      $("runTime").textContent = `${(performance.now()-started).toFixed(0)} ms`;
      setStatus("Completed");
    } catch (error) {
      showTerminal(`Error: ${error.message}\n\nCheck that the local Python server is running. Double-click launch.bat, then refresh this page.`, "error");
      setStatus("Backend error",false);
    } finally {
      $("executeBtn").disabled = false;
      $("executeBtn").innerHTML = '<span class="tool-symbol">▶</span> Execute';
    }
  }

  $("executeBtn").addEventListener("click",execute);
  input.addEventListener("input",updateEditor);
  input.addEventListener("scroll",()=>{$("lineNumbers").scrollTop=input.scrollTop;});
  input.addEventListener("keydown",event=>{
    if(event.key==="Tab"){event.preventDefault();const start=input.selectionStart,end=input.selectionEnd;input.setRangeText("    ",start,end,"end");updateEditor();}
    if(event.key==="Enter"&&(event.ctrlKey||event.metaKey)){event.preventDefault();execute();}
  });
  $("exampleBtn").addEventListener("click",()=>{input.value=example;updateEditor();input.focus();});
  $("clearBtn").addEventListener("click",()=>{input.value="";updateEditor();input.focus();});
  $("beautifyBtn").addEventListener("click",()=>{
    input.value=input.value.split(/\r?\n/).map(line=>line.trim()).filter((line,i,arr)=>line!==""|| (i>0&&arr[i-1]!=="")).join("\n");
    updateEditor();input.focus();setStatus("TAC whitespace cleaned");
  });
  $("shareBtn").addEventListener("click",async()=>{
    try { await navigator.clipboard.writeText(input.value);setStatus("Input TAC copied"); }
    catch { setStatus("Clipboard unavailable",false); }
  });
  $("sourceBtn").addEventListener("click",()=>window.open("/README.md","_blank","noopener"));
  $("helpBtn").addEventListener("click",()=>$("helpDialog").showModal());
  $("closeHelp").addEventListener("click",()=>$("helpDialog").close());
  $("settingsBtn").addEventListener("click",()=>{$("passesPanel").hidden=!$("passesPanel").hidden;});
  $("closePasses").addEventListener("click",()=>$("passesPanel").hidden=true);
  document.querySelectorAll(".pass-grid input").forEach(x=>x.addEventListener("change",updatePassCount));
  $("copyBtn").addEventListener("click",async()=>{
    const text=terminal.innerText;
    try { await navigator.clipboard.writeText(text);setStatus("Terminal copied"); }
    catch { setStatus("Clipboard unavailable",false); }
  });
  $("downloadBtn").addEventListener("click",()=>{
    const output=terminal.querySelector("pre");
    if(!output)return;
    const url=URL.createObjectURL(new Blob([output.textContent+"\n"],{type:"text/plain"}));
    const a=document.createElement("a");a.href=url;a.download="optimized.tac";a.click();URL.revokeObjectURL(url);
  });
  updateEditor();updatePassCount();
})();