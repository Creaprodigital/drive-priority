"""Tests locaux sans envoi extérieur : HTTP, protections et SMTP TLS simulé.
Usage : PHP_BIN=php python3 tests/smoke.py
"""
import html, http.cookiejar, json, os, re, shutil, socket, ssl, subprocess, tempfile, threading, time, unittest
import urllib.request as url
import urllib.parse as parse
import urllib.error
import xml.etree.ElementTree as ET
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
PHP=os.environ.get('PHP_BIN','php')
LEGAL_PATHS=['/mentions-legales','/politique-confidentialite','/cgv','/en/legal-notice','/en/privacy-policy','/en/terms-and-conditions']
class Client:
 def __init__(self,port):
  self.base=f'http://127.0.0.1:{port}'; self.opener=url.build_opener(url.HTTPCookieProcessor(http.cookiejar.CookieJar()))
 def get(self,path):
  try:r=self.opener.open(self.base+path)
  except urllib.error.HTTPError as e:r=e
  return r.status,r.read().decode()
 def post(self,data,path='/contact'):
  try:r=self.opener.open(self.base+path,parse.urlencode(data).encode())
  except urllib.error.HTTPError as e:r=e
  return r.status,r.read().decode()
 def form(self,path='/contact'):
  status,body=self.get(path); assert status==200
  return dict(csrf=re.search(r'name="csrf" value="([^"]+)"',body)[1],name='Test Local',email='person@example.test',phone='0600000000',subject='Test',service='Transfert Aéroports',message='Message de test synthétique',consent='1')
class Smoke(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.temp=tempfile.TemporaryDirectory(); cls.tmp=Path(cls.temp.name); cls.processes=[]; cls.messages=[]
  cert=cls.tmp/'cert.pem'; key=cls.tmp/'key.pem'
  subprocess.run(['openssl','req','-x509','-newkey','rsa:2048','-nodes','-keyout',str(key),'-out',str(cert),'-days','1','-subj','/CN=localhost','-addext','subjectAltName=DNS:localhost'],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
  ctx=ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER); ctx.load_cert_chain(cert,key)
  cls.sock=socket.socket(); cls.sock.setsockopt(socket.SOL_SOCKET,socket.SO_REUSEADDR,1); cls.sock.bind(('127.0.0.1',25252)); cls.sock.listen()
  def smtp():
   for _ in range(2):
    conn,_=cls.sock.accept()
    with ctx.wrap_socket(conn,server_side=True) as s:
     f=s.makefile('rwb'); f.write(b'220 localhost test SMTP\r\n'); f.flush()
     while line:=f.readline():
      command=line.decode().strip()
      if command.startswith('EHLO'):f.write(b'250-localhost\r\n250 SIZE 100000\r\n')
      elif command=='DATA':
       f.write(b'354 Send message\r\n'); f.flush(); data=b''
       while (line:=f.readline())!=b'.\r\n':
        if not line:break
        data+=line
       cls.messages.append(data); f.write(b'250 queued\r\n')
      elif command=='QUIT':f.write(b'221 bye\r\n'); f.flush(); break
      else:f.write(b'250 ok\r\n')
      f.flush()
  cls.thread=threading.Thread(target=smtp,daemon=True); cls.thread.start()
  for port,enabled in [(8090,False),(8091,True)]:
   env=os.environ.copy(); env['CONTACT_RATE_DIR']=str(cls.tmp/f'rates-{port}')
   env.pop('SITE_URL',None)
   for k in ['SMTP_HOST','SMTP_FROM','CONTACT_TO','SMTP_USER','SMTP_PASSWORD']:env.pop(k,None)
   if enabled:env.update(SMTP_HOST='localhost',SMTP_PORT='25252',SMTP_SECURITY='ssl',SMTP_FROM='site@example.test',CONTACT_TO='office@example.test')
   log=open(cls.tmp/f'php-{port}.log','w'); proc=subprocess.Popen([PHP,'-d',f'openssl.cafile={cert}','-S',f'127.0.0.1:{port}','router.php'],cwd=ROOT,env=env,stdout=log,stderr=log); cls.processes.append((proc,log))
   for attempt in range(50):
    try:Client(port).get('/');break
    except OSError:time.sleep(.1)
   else:raise RuntimeError('PHP startup failed')
 @classmethod
 def tearDownClass(cls):
  for proc,log in cls.processes:proc.terminate();proc.wait();log.close()
  cls.sock.close();cls.temp.cleanup()
 def test_routes_and_metadata(self):
  c=Client(8090); status,body=c.get('/sitemap.xml');self.assertEqual(status,200)
  urls=ET.fromstring(body); titles=set(); descriptions=set()
  self.assertEqual(len(urls),50)
  for path in [parse.urlparse(el[0].text).path for el in urls]+LEGAL_PATHS:
   status,body=c.get(path);self.assertEqual(status,200,path)
   self.assertEqual(len(re.findall('<h1[ >]',body)),1,path)
   title=re.search('<title>(.*?)</title>',body)[1];self.assertNotIn(title,titles);titles.add(title)
   desc=re.search('name="description" content="([^"]+)"',body)[1];self.assertNotIn(desc,descriptions);descriptions.add(desc)
  self.assertEqual(len(titles),56)
  self.assertEqual(c.get('/inconnue')[0],404)
  for path in ['/config/site.php','/.env','/vendor/phpmailer/SMTP.php','/tests/smoke.py','/README.md'] : self.assertEqual(c.get(path)[0],404)
 def test_public_url_configuration(self):
  for configured,expected in [
   ('','https://drive-priority.fr'),
   ('http://localhost:8080','https://drive-priority.fr'),
   ('https://localhost:8080','https://drive-priority.fr'),
   ('https://127.0.0.1','https://drive-priority.fr'),
   ('https://preview.local','https://drive-priority.fr'),
   ('https://drive-priority.fr/path?x=1','https://drive-priority.fr'),
   ('https://user:password@drive-priority.fr','https://drive-priority.fr'),
   ('https://www.drive-priority.fr/','https://www.drive-priority.fr'),
  ]:
   with self.subTest(configured=configured):
    result=subprocess.run([PHP,'-r',"$site=require 'config/site.php'; echo $site['url'];"],cwd=ROOT,env={**os.environ,'SITE_URL':configured},capture_output=True,text=True,check=True)
    self.assertEqual(result.stdout,expected)
 def test_seo_urls_and_structured_data(self):
  c=Client(8090); origin='https://drive-priority.fr'
  self.assertEqual(c.get('/robots.txt')[1],f'User-agent: *\nAllow: /\nSitemap: {origin}/sitemap.xml\n')
  sitemap=ET.fromstring(c.get('/sitemap.xml')[1]); image_paths=set()
  for entry in sitemap:
   for node in entry:
    self.assertTrue((node.text if node.tag.endswith('loc') else node.attrib['href']).startswith(origin+'/'))
   public_url=entry[0].text; path=parse.urlparse(public_url).path
   status,body=c.get(path)
   self.assertEqual(status,200)
   self.assertNotIn('localhost',body)
   self.assertEqual(re.search(r'rel="canonical" href="([^"]+)"',body)[1],public_url)
   self.assertEqual(re.search(r'property="og:url" content="([^"]+)"',body)[1],public_url)
   image=html.unescape(re.search(r'property="og:image" content="([^"]+)"',body)[1])
   self.assertTrue(image.startswith(origin+'/assets/')); image_paths.add(image[len(origin):])
   graph=json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>',body,re.S)[1])['@graph']
   types={item['@type']:item for item in graph}
   self.assertEqual(types['LocalBusiness']['address']['postalCode'],'95520')
   self.assertEqual(types['LocalBusiness']['identifier']['value'],'94283715400015')
   self.assertEqual(types['TaxiService']['provider']['@id'],types['LocalBusiness']['@id'])
   if path not in ['/','/en']:
    crumbs=types['BreadcrumbList']['itemListElement']
    self.assertEqual(crumbs[-1]['item'],public_url)
    self.assertEqual([x['position'] for x in crumbs],list(range(1,len(crumbs)+1)))
   if '/services/' in path or '/guides/' in path or '/destinations/' in path or path in ['/faq','/en/faq']:
    questions=types['FAQPage']['mainEntity']
    self.assertEqual(len(questions),len(re.findall('<details[ >]',body)))
    plain=html.unescape(re.sub('<[^>]+>','',body))
    for question in questions:
     self.assertIn(question['name'],plain)
     self.assertIn(question['acceptedAnswer']['text'],plain)
   else:self.assertNotIn('FAQPage',types)
   footer=re.search(r'<footer.*?</footer>',body,re.S)[0]
   self.assertIn('8 rue de Cergy',footer);self.assertIn('94283715400015',footer)
  for image in image_paths:self.assertEqual(c.opener.open(c.base+image).status,200)
  body=c.get('/destinations/versailles')[1]
  self.assertIn('Chauffeur privé Paris → Versailles | Drive Priority',body)
  self.assertIn('hors Île-de-France',c.get('/services/transfert-aeroports')[1])
  self.assertIn('noindex, follow',c.get('/inconnue')[1])
 def test_legal_drafts_excluded_from_indexing(self):
  c=Client(8090);sitemap=c.get('/sitemap.xml')[1]
  robotstxt=c.get('/robots.txt')[1]
  for path in LEGAL_PATHS:
   with self.subTest(path=path):
    response=c.opener.open(c.base+path)
    self.assertEqual(response.status,200)
    self.assertEqual(response.headers.get('X-Robots-Tag'),'noindex, follow')
    body=response.read().decode()
    self.assertIn('<meta name="robots" content="noindex, follow">',body)
    self.assertIn('https://drive-priority.fr'+path,body)
    self.assertNotIn('https://drive-priority.fr'+path+'<',sitemap)
    self.assertNotIn('application/ld+json',body)
    self.assertNotIn('Disallow: '+path,robotstxt)
    description=html.unescape(re.search(r'name="description" content="([^"]+)"',body)[1])
    self.assertNotRegex(description,r'(?i)projet|à compléter|à valider|draft|to be completed|to be validated')
  # Retirer les annotations éditoriales sans modifier les faits ou prétendre à une validation.
  for path in LEGAL_PATHS:
   body=c.get(path)[1]
   plain=html.unescape(re.sub('<[^>]+>',' ',body))
   self.assertNotRegex(plain,r'(?i)à compléter|à valider|à renseigner|reste à vérifier|restent à vérifier|to complete|to be completed|to be validated|still needs to be verified|draft document')
  self.assertIn('La société ne dispose actuellement pas d’un médiateur',c.get('/cgv')[1])
  self.assertIn('currently has no designated consumer mediator',c.get('/en/terms-and-conditions')[1])
  response=c.opener.open(c.base+'/services')
  self.assertIsNone(response.headers.get('X-Robots-Tag'))
  self.assertNotIn('name="robots" content="noindex',response.read().decode())
 def test_brand_email_and_vtc_content(self):
  c=Client(8090)
  sitemap=ET.fromstring(c.get('/sitemap.xml')[1])
  for entry in sitemap:
   path=parse.urlparse(entry[0].text).path;body=c.get(path)[1]
   self.assertNotRegex(body,r'(?i)driver priority|DRIVER <b>PRIORITY|icloud\.com')
   self.assertIn('mailto:contact@drive-priority.fr',body)
   data=json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>',body,re.S)[1])['@graph']
   business=next(x for x in data if x['@type']=='LocalBusiness')
   self.assertEqual(business['name'],'Drive Priority')
   self.assertEqual(business['email'],'contact@drive-priority.fr')
  for path in ['/','/services','/vehicules','/services/transfert-aeroports','/services/transfert-gares','/services/mise-a-disposition','/en','/en/services','/en/vehicles','/en/services/airport-transfers','/en/services/station-transfers','/en/services/hourly-chauffeur']:
   body=c.get(path)[1]
   self.assertIn('VTC',re.search(r'<title>(.*?)</title>',body)[1])
   self.assertIn('VTC',re.search(r'<h1[^>]*>(.*?)</h1>',body,re.S)[1])
   if path in ['/','/services','/vehicules','/en','/en/services','/en/vehicles']:
    main=re.search(r'<main.*?</main>',body,re.S)[0]
    words=html.unescape(re.sub('<[^>]+>',' ',main)).split()
    self.assertGreaterEqual(len(words),300,path)
 def test_verified_legal_identity(self):
  c=Client(8090)
  for path in ['/mentions-legales','/en/legal-notice']:
   body=c.get(path)[1]
   plain=html.unescape(re.sub('<[^>]+>',' ',body))
   for value in ['Société par actions simplifiée (SAS)','942 837 154 RCS Pontoise','Manuel Semedo da Veiga','HOSTINGER INTERNATIONAL LIMITED','61 Lordou Vironos str., 6023 Larnaca','compliance@hostinger.com']:
    self.assertIn(value,plain)
   self.assertNotRegex(body,r'__[A-Z_]+__')
   self.assertIn('noindex, follow',body)
  english=c.get('/en/legal-notice')[1]
  self.assertIn('Publication director: Manuel Semedo da Veiga, company president.',html.unescape(re.sub('<[^>]+>',' ',english)))
  self.assertNotIn('Directeur de la publication :',english)
  for path in ['/cgv','/en/terms-and-conditions']:
   body=c.get(path)[1]
   self.assertIn('Société par actions simplifiée (SAS)',html.unescape(re.sub('<[^>]+>',' ',body)))
   self.assertNotRegex(body,r'__[A-Z_]+__')
 def test_cache_headers_and_versioned_backgrounds(self):
  c=Client(8090)
  response=c.opener.open(c.base+'/')
  self.assertIn('no-cache',response.headers.get('Cache-Control',''))
  body=response.read().decode()
  css_url=html.unescape(re.search(r'rel="stylesheet" href="([^"]+)"',body)[1])
  self.assertRegex(css_url,r'^/styles\.css\?v=[a-f0-9]{20}$')
  response=c.opener.open(c.base+css_url)
  self.assertIn('text/css',response.headers.get('Content-Type',''))
  self.assertIn('immutable',response.headers.get('Cache-Control',''))
  css=response.read().decode()
  urls=re.findall(r"url\('(/assets/[^']+)'\)",css)
  self.assertTrue(urls)
  for asset in urls:
   self.assertRegex(asset,r'\?v=[a-f0-9]{20}$')
   self.assertEqual(c.opener.open(c.base+asset).status,200)
  response=c.opener.open(c.base+'/contact')
  self.assertIn('no-store',response.headers.get('Cache-Control',''))
 def test_csrf(self):
  c=Client(8090);data=c.form();data['csrf']='invalid';status,body=c.post(data);self.assertEqual(status,422);self.assertIn('session a expiré',body)
 def test_honeypot(self):
  c=Client(8090);data=c.form();data['website']='spam';status,body=c.post(data);self.assertEqual(status,422);self.assertIn('patienter',body)
 def test_validation_escaping(self):
  c=Client(8090);data=c.form();data.update(name='<script>alert(1)</script>',email='not-an-email',phone='oops',date='2026-02-31',consent='');status,body=c.post(data);self.assertEqual(status,422);self.assertNotIn('<script>alert',body);self.assertIn('&lt;script&gt;',body);self.assertIn('email valide',body);self.assertIn('date valide',body)
 def test_smtp_tls_success(self):
  c=Client(8091);data=c.form();time.sleep(2.1);status,body=c.post(data);self.assertEqual(status,200);self.assertIn('message a bien été envoyé',body);self.assertEqual(len(self.messages),1);self.assertIn(b'Reply-To: Test Local <person@example.test>',self.messages[0]);self.assertIn(b'office@example.test',self.messages[0]);self.assertNotIn('message a bien été envoyé',c.get('/contact')[1])
 def test_smtp_tls_success_english(self):
  c=Client(8091);data=c.form('/en/contact');time.sleep(2.1)
  status,body=c.post(data,'/en/contact')
  self.assertEqual(status,200)
  self.assertIn('Your message has been sent.',body)
  self.assertIn('<html lang="en">',body)
  self.assertNotIn('Votre message a bien été envoyé',body)
  self.assertEqual(len(self.messages),2)
  self.assertNotIn('Your message has been sent.',c.get('/en/contact')[1])
 def test_english_validation_preserves_user_text(self):
  c=Client(8090);data=c.form('/en/contact')
  data.update(email='not-an-email',name='Accueil',message='Bonjour, chauffeur privé VAN <script>alert(1)</script>')
  status,body=c.post(data,'/en/contact')
  self.assertEqual(status,422)
  self.assertIn('Enter a valid email address.',body)
  self.assertIn('value="Accueil"',body)
  self.assertEqual(html.unescape(re.search(r'<textarea[^>]*>(.*?)</textarea>',body,re.S)[1]),data['message'])
  self.assertNotIn('<script>alert(1)</script>',body)
 def test_unconfigured_and_rate_limit(self):
  c=Client(8090);data=c.form();time.sleep(2.1)
  for _ in range(5):
   status,body=c.post(data);self.assertEqual(status,422);self.assertIn('pas encore configuré',body)
  status,body=c.post(data);self.assertEqual(status,422);self.assertIn('Trop de tentatives',body)
if __name__=='__main__':unittest.main(verbosity=2)
