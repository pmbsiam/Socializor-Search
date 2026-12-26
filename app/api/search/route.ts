import { NextRequest, NextResponse } from 'next/server';
import { TelegramClient } from 'telegram';
import { StringSession } from 'telegram/sessions';
export const runtime='nodejs';
export const dynamic='force-dynamic';
export async function GET(req:NextRequest){
 const q=(req.nextUrl.searchParams.get('q')||'').trim();
 const type=(req.nextUrl.searchParams.get('type')||'all').toLowerCase();
 if(!q)return NextResponse.json({results:[]});
 const apiId=Number(process.env.TELEGRAM_API_ID),apiHash=process.env.TELEGRAM_API_HASH,session=process.env.TELEGRAM_SESSION_STRING,channel=process.env.TELEGRAM_INDEX_CHANNEL_ID;
 if(!apiId||!apiHash||!session||!channel)return NextResponse.json({results:[],error:'Search index is not configured yet. Add Telegram API credentials, session string, and index channel ID in Vercel environment variables.'},{status:503});
 let client:TelegramClient|undefined;
 try{
  client=new TelegramClient(new StringSession(session),apiId,apiHash,{connectionRetries:2,requestRetries:1});
  await client.connect();
  const messages=await client.getMessages(channel,{search:q,limit:30});
  const results=messages.map(m=>{
   try{
    const d=JSON.parse(String(m.message||''));
    const url=String(d.url||'');
    if(!(url.startsWith('https://')||url.startsWith('http://')))return null;
    return {id:String(m.id),title:d.title||url, url, description:d.description||'',domain:d.domain||'',category:d.category||'web'};
   }catch{return null;}
  }).filter((x):x is NonNullable<typeof x>=>x!==null);
  const filtered=type==='all'?results:results.filter(r=>r.category.toLowerCase().includes(type));
  return NextResponse.json({results:filtered,message:filtered.length?'':'No matching indexed pages yet.'});
 }catch{
  return NextResponse.json({results:[],error:'Could not read Telegram index. Check session and channel permissions.'},{status:502});
 }finally{if(client)await client.disconnect().catch(()=>{});}
}
