import {NextResponse} from "next/server";
export const maxDuration=60;
export async function POST(req:Request){
 try{
  const raw=await req.text();
  if(raw.length>50000)return NextResponse.json({detail:"Request too large."},{status:413});
  const body=JSON.parse(raw);
  if(typeof body.request!=="string"||body.request.trim().length<5||body.request.length>12000)return NextResponse.json({detail:"Enter 5–12,000 characters."},{status:400});
  const response=await fetch((process.env.BACKEND_URL||"http://127.0.0.1:8000").replace(/\/$/,"")+"/analyze",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({request:body.request,use_ai:body.use_ai===true}),signal:AbortSignal.timeout(55000),cache:"no-store"});
  if(!response.ok)return NextResponse.json({detail:"Analysis service rejected the request."},{status:response.status});
  return NextResponse.json(await response.json());
 }catch{return NextResponse.json({detail:"Analysis service is unavailable. Try again or open the manual template."},{status:503})}
}
