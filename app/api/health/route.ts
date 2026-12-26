import { NextResponse } from 'next/server';
export const runtime = 'nodejs';
export async function GET(){const required=['TELEGRAM_API_ID','TELEGRAM_API_HASH','TELEGRAM_SESSION_STRING'];const missing=required.filter(k=>!process.env[k]);return NextResponse.json({status:missing.length?'setup_required':'configured',service:'socializor-search',telegram:{configured:missing.length===0,missing},crawler:'GitHub Actions; requires bot token and both channel IDs'});}
