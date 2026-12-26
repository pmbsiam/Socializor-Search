import os,json,time,hashlib,ipaddress,socket,urllib.parse,urllib.robotparser,asyncio
import requests
from bs4 import BeautifulSoup
from telethon import TelegramClient
from telethon.sessions import StringSession
API_ID=int(os.environ['TELEGRAM_API_ID']); API_HASH=os.environ['TELEGRAM_API_HASH']; BOT_TOKEN=os.environ['TELEGRAM_BOT_TOKEN']
CONTENT=os.environ['TELEGRAM_CONTENT_CHANNEL_ID']; INDEX=os.environ['TELEGRAM_INDEX_CHANNEL_ID']
SEEDS=[x.strip() for x in os.getenv('SEED_URLS','https://example.com').split(',') if x.strip()]
MAX_PAGES=max(1,min(int(os.getenv('MAX_PAGES_PER_RUN','20')),100)); HEADERS={'User-Agent':'SocializorSearchBot/0.1 (+crawler; respects robots.txt)'}
def safe_url(url):
 p=urllib.parse.urlparse(url)
 if p.scheme not in ('http','https') or not p.hostname:return False
 try:
  for info in socket.getaddrinfo(p.hostname,None):
   if not ipaddress.ip_address(info[4][0]).is_global:return False
 except Exception:return False
 return True
def fetch(url):
 if not safe_url(url):return None
 p=urllib.parse.urlparse(url);rp=urllib.robotparser.RobotFileParser();rp.set_url(f'{p.scheme}://{p.netloc}/robots.txt')
 try:rp.read()
 except Exception:return None
 if not rp.can_fetch(HEADERS['User-Agent'],url):return None
 try:
  r=requests.get(url,headers=HEADERS,timeout=15,allow_redirects=False,stream=True)
  if r.status_code!=200 or 'text/html' not in r.headers.get('content-type','').lower():return None
  raw=r.raw.read(1500000,decode_content=True);soup=BeautifulSoup(raw,'html.parser')
  for el in soup(['script','style','noscript','svg','nav','footer']):el.decompose()
  title=(soup.title.get_text(' ',strip=True) if soup.title else p.netloc)[:300];tag=soup.find('meta',attrs={'name':'description'}) or soup.find('meta',attrs={'property':'og:description'})
  desc=(tag.get('content') or '')[:800] if tag else '';text=' '.join(soup.get_text(' ',strip=True).split())[:12000]
  canonical=soup.find('link',rel='canonical');final=urllib.parse.urljoin(url,canonical.get('href')) if canonical and canonical.get('href') else url
  return {'id':hashlib.sha256(final.encode()).hexdigest(),'url':final,'title':title,'description':desc or text[:500],'text':text,'domain':p.netloc,'category':'web','crawled_at':int(time.time())}
 except Exception:return None
async def main():
 client=TelegramClient(StringSession(),API_ID,API_HASH);await client.start(bot_token=BOT_TOKEN);seen=set();queue=list(SEEDS);count=0
 try:
  while queue and count<MAX_PAGES:
   url=queue.pop(0)
   if url in seen:continue
   seen.add(url);item=fetch(url)
   if not item:continue
   await client.send_message(CONTENT,json.dumps(item,ensure_ascii=False))
   compact={k:item[k] for k in ('id','url','title','description','domain','category','crawled_at')}
   await client.send_message(INDEX,json.dumps(compact,ensure_ascii=False))
   count+=1;print(f'Indexed page {count}: {item["url"]}');time.sleep(1.5)
  print(f'Run complete: {count} pages indexed.')
 finally:await client.disconnect()
if __name__=='__main__':asyncio.run(main())
