import {NextResponse} from "next/server";
export async function POST(req:Request,{params}:{params:Promise<{operation:string}>}){
 const {operation}=await params;
 if(!["clarify","impact"].includes(operation))return NextResponse.json({detail:"Unknown operation"},{status:404});
 try{
  const raw=await req.text();
  if(raw.length>260000)return NextResponse.json({detail:"Request too large"},{status:413});
  JSON.parse(raw);
  const response=await fetch((process.env.BACKEND_URL||"http://127.0.0.1:8000").replace(/\/$/,"")+"/"+operation,{method:"POST",headers:{"Content-Type":"application/json"},body:raw,signal:AbortSignal.timeout(30000),cache:"no-store"});
  if(!response.ok)return NextResponse.json({detail:"Review rejected. Check the submitted fields and try again."},{status:response.status});
  return NextResponse.json(await response.json());
 }catch{return NextResponse.json({detail:"Review service unavailable. Try again."},{status:503})}
}
