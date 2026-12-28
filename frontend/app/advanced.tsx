"use client";
import {useState} from "react";
import {CheckCircle2,AlertTriangle,FileDown,GitBranch,ShieldCheck,ArrowRight,MessageSquare} from "lucide-react";

export type Clarification={field:string;text:string;applied:boolean;reason:string};
export type Answer={field:string;text:string;client_confirmed:true};
export type Reliability={issues:{code:string;field:string;message:string;finding_ids:string[];quotes:string[];severity:string}[];polarity_checks:number;exclusions:number;exact_quotes:number;rejected:number;method:string};
type Question={field:string;text:string;priority:string;weight:number};
type Change={field:string;label:string;kind:string;old:string;new:string;added:string[];removed:string[];dependencies:string[];delta:string|null;can_approve:boolean};
type Decision={decision:"Approved"|"Rejected";hours:string;note:string};
type Version={version:number;created:string;changes:{field:string;label:string;old:string;new:string;decision:Decision}[];scope:Record<string,string>};
export async function callV2(operation:string,body:unknown){
 const r=await fetch("/api/v2/"+operation,{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(body)});
 const data=await r.json();if(!r.ok)throw Error(typeof data.detail==="string"?data.detail:"Request rejected.");return data;
}
export function ClarificationPanel({questions,history,fields,current,busy,onApply}:{questions:Question[];history:Clarification[];fields:Record<string,string>;current:boolean;busy:boolean;onApply:(a:Answer)=>Promise<void>}){
 const [field,setField]=useState("");const [answer,setAnswer]=useState("");const [confirmed,setConfirmed]=useState(false);
 const chosen=field||questions[0]?.field||"deliverable";
 const q=questions.find(i=>i.field===chosen);
 return <div className="v2-panel">
 <div className="subhead"><h3><MessageSquare size={17}/> Interactive clarification</h3><span className="mode">{history.filter(h=>h.applied).length} applied</span></div>
 <p className="fine muted">Record a real client answer, then regenerate the validated brief, questions, checklist and readiness. Earlier source text remains in the evidence record. This is a local reassessment; no external AI request.</p>
 <div className="v2-form"><label>Requirement to clarify<select aria-label="Requirement to clarify" value={chosen} onChange={e=>{setField(e.target.value);setAnswer("");setConfirmed(false)}}>{Object.entries(fields).map(([k,v])=><option key={k} value={k}>{v}{questions.some(q=>q.field===k)?" — unresolved":""}</option>)}</select></label>
 <div className="notice">{q?.text||"Replace a previously settled requirement only if the client explicitly agreed to the change."}</div>
 <label>Exact client response<textarea aria-label="Exact client response" rows={4} maxLength={1000} value={answer} onChange={e=>{setAnswer(e.target.value);setConfirmed(false)}} placeholder="e.g. Deadline: 30 December 2026. Use an explicit, field-specific sentence."/></label>
 <label className="ai-toggle"><input type="checkbox" checked={confirmed} onChange={e=>setConfirmed(e.target.checked)}/><div><strong>The client explicitly confirmed this answer</strong><small>I understand this can replace earlier findings for the selected field. Review conflicting or ambiguous answers manually.</small></div></label>
 <button className="primary" disabled={!current||busy||!confirmed||answer.trim().length<5} onClick={async()=>{await onApply({field:chosen,text:answer.trim(),client_confirmed:true});setAnswer("");setConfirmed(false)}}>{busy?"Reassessing…":"Apply answer and regenerate"} <ArrowRight size={16}/></button></div>
 {history.length>0&&<><h4 className="v2-title">Clarification record</h4>{history.map((h,i)=><article className="finding" key={i}><div className="finding-head"><strong>{fields[h.field]}</strong><span className={"tag "+(h.applied?"confirmed":"unclear")}>{h.applied?"Applied":"Needs review"}</span></div><div className="quote">{h.text}</div><small>{h.reason}</small></article>)}</>}
 </div>
}
export function ReliabilityPanel({report}:{report?:Reliability}){
 return <div className="v2-panel"><div className="subhead"><h3><ShieldCheck size={17}/> Requirement reliability</h3></div>
 {!report?<p className="muted">Analyse a request to run the automated reliability checks.</p>:<>
 <div className="v2-kpis"><div><strong>{report.exact_quotes}</strong><span>Exact-source quotes</span></div><div><strong>{report.polarity_checks}</strong><span>Concept checks</span></div><div><strong>{report.rejected}</strong><span>Rejected evidence</span></div></div>
 <div className="notice">{report.method}</div>
 <h4 className="v2-title">Consistency findings ({report.issues.length})</h4>
 {report.issues.length?report.issues.map((r,i)=><article className="finding" key={i}><span className="tag unclear"><AlertTriangle size={13}/> Review required</span><p className="v2-message">{r.message}</p>{r.quotes.map(q=><blockquote className="quote" key={q}>{q}</blockquote>)}</article>):<div className="notice"><CheckCircle2 size={16}/> No contradiction found by the implemented checks. This does not guarantee correctness.</div>}
 <p className="fine muted">{report.exclusions} findings contain exclusion wording. Evidence checks verify source matches; they do not prove complete semantic understanding. Review all outputs before client approval.</p></>}
 </div>
}
export function ImpactPanel({baseline,proposed,current,onCommit}:{baseline:Record<string,string>|null;proposed:Record<string,string>;current:boolean;onCommit:(scope:Record<string,string>)=>void}){
 const [report,setReport]=useState<{key:string;changes:Change[];notice:string}|null>(null);
 const [decisions,setDecisions]=useState<Record<string,Decision>>({});const [history,setHistory]=useState<Version[]>([]);const [busy,setBusy]=useState(false);const [error,setError]=useState("");
 const signature=JSON.stringify([baseline,proposed]);const data=report?.key===signature?report:null;
 const changes=data?.changes||[];const selected=changes.filter(c=>decisions[c.field]?.decision);
 async function calculate(){if(!baseline)return;setBusy(true);setError("");try{const r=await callV2("impact",{baseline,proposed});setReport({key:signature,...r});setDecisions({})}catch(e){setError(String(e))}finally{setBusy(false)}}
 function choice(field:string,decision:Decision["decision"]){setDecisions(prev=>({...prev,[field]:{decision,hours:prev[field]?.hours||"",note:prev[field]?.note||""}}))}
 function update(field:string,key:"hours"|"note",value:string){setDecisions(prev=>({...prev,[field]:{...prev[field],[key]:value}}))}
 function commit(){if(!baseline||!data||!changes.length||selected.length!==changes.length||!current)return;const scope={...baseline};for(const c of changes){if(decisions[c.field].decision==="Approved"&&c.can_approve)scope[c.field]=c.new}const version={version:history.length+1,created:new Date().toISOString(),changes:changes.map(c=>({field:c.field,label:c.label,old:c.old,new:c.new,decision:{...decisions[c.field]}})),scope};setHistory([...history,version]);setReport(null);setDecisions({});onCommit(scope)}
 function exportHistory(){const a=document.createElement("a");const url=URL.createObjectURL(new Blob([JSON.stringify({notice:"Session-only user decisions, not authenticated client approval.",versions:history},null,2)],{type:"application/json"}));a.href=url;a.download="scopeguard-scope-versions.json";a.click();setTimeout(()=>URL.revokeObjectURL(url),1000)}
 return <div className="v2-panel"><div className="subhead"><h3><GitBranch size={17}/> Scope impact & approval</h3></div>
 <p className="fine muted">Save a reviewed baseline under Compare, analyse a revised request, then assess the changes below. Only accepted, settled changes update the baseline. An unspecified field is not automatically removed.</p>
 <button className="secondary wide" disabled={!baseline||!current||busy} onClick={calculate}>{busy?"Calculating…":"Calculate scope impact"}</button>
 {!baseline&&<p className="notice">No baseline saved. Open Compare to save one.</p>}{error&&<div role="alert" className="alert">{error}</div>}
 {data&&<><div className="notice">{data.notice}</div><div className="compare-summary">{changes.length} changes · {selected.length} decisions recorded</div>{changes.map(c=><article className="finding" key={c.field}><div className="finding-head"><strong>{c.label}</strong><span className="tag unclear">{c.kind}</span></div><div className="diff before"><small>Baseline</small>{c.old}</div><div className="diff after"><small>Proposed</small>{c.new}</div>{c.delta&&<div className="notice">Stated value difference: {c.delta}</div>}<p className="v2-message"><strong>Review dependencies:</strong> {c.dependencies.join(", ")}</p>
 <div className="decision-row"><button className={"secondary "+(decisions[c.field]?.decision==="Approved"?"decision-approved":"")} disabled={!c.can_approve} onClick={()=>choice(c.field,"Approved")}>Approve change</button><button className={"secondary "+(decisions[c.field]?.decision==="Rejected"?"decision-rejected":"")} onClick={()=>choice(c.field,"Rejected")}>Reject / retain baseline</button></div>
 {!c.can_approve&&<p className="fine muted">Unresolved proposal cannot be approved; clarify it first or retain the baseline.</p>}
 {decisions[c.field]&&<div className="v2-form"><label>Estimated extra effort (hours, optional)<input type="number" min="0" max="100000" step="0.5" value={decisions[c.field].hours} onChange={e=>update(c.field,"hours",e.target.value)} placeholder="Estimate supplied by team"/></label><label>Timeline / approval note<textarea rows={2} value={decisions[c.field].note} maxLength={1000} onChange={e=>update(c.field,"note",e.target.value)} placeholder="e.g. Moves testing by two days; client approved via email"/></label></div>}
 </article>)}
 {changes.length>0&&<><p className="fine muted">Accepted estimates total: {changes.filter(c=>decisions[c.field]?.decision==="Approved").reduce((sum,c)=>sum+(Number(decisions[c.field]?.hours)||0),0)} hours (only entered estimates; missing values are not estimates).</p><button className="primary" disabled={selected.length!==changes.length||!current||changes.some(c=>{const h=decisions[c.field]?.hours;return h!==undefined&&h!==""&&(!Number.isFinite(Number(h))||Number(h)<0||Number(h)>100000)})} onClick={commit}>Commit decisions & create version</button></>}
 </>}
 <div className="subhead"><h3>Version history</h3><button className="secondary" disabled={!history.length} onClick={exportHistory}><FileDown size={15}/> Export JSON</button></div>
 {history.length===0?<p className="fine muted">No versions committed yet. History is session-only.</p>:history.map(v=><article className="finding" key={v.version}><strong>Version {v.version}</strong><small>{new Date(v.created).toLocaleString()}</small>{v.changes.map(c=><p key={c.field} className="v2-message">{c.label}: <span className={"tag "+(c.decision.decision==="Approved"?"confirmed":"missing")}>{c.decision.decision}</span>{c.decision.note&&" · "+c.decision.note}</p>)}</article>)}
 </div>
}
