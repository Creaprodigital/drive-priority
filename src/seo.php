<?php
// Titres de recherche distincts des titres courts utilisés dans la navigation.
$seoTitles=[
 '/'=>'Chauffeur privé Paris & Île-de-France',
 '/services'=>'Services de chauffeur privé à Paris',
 '/services/transfert-aeroports'=>'Transfert aéroport CDG, Orly & Beauvais avec chauffeur',
 '/services/transfert-gares'=>'Transfert gares de Paris avec chauffeur privé',
 '/services/mise-a-disposition'=>'Chauffeur privé à disposition à Paris',
 '/vehicules'=>'Berlines Mercedes & van avec chauffeur à Paris',
 '/contact'=>'Devis chauffeur privé Paris & transferts aéroports',
 '/faq'=>'FAQ chauffeur privé : réservation, tarifs & bagages',
];
$destinationTitles=[
 'paris'=>'Visite de Paris avec chauffeur privé',
 'paris-nuit'=>'Paris de nuit avec chauffeur privé',
 'versailles'=>'Chauffeur privé Paris → Versailles',
 'giverny'=>'Chauffeur privé Paris → Giverny',
 'fontainebleau'=>'Chauffeur privé Paris → Fontainebleau & INSEAD',
 'champagne'=>'Chauffeur privé Paris → Reims & Champagne',
 'loire'=>'Chauffeur privé Paris → Châteaux de la Loire',
 'normandie'=>'Chauffeur privé Paris → Normandie',
 'mont-saint-michel'=>'Chauffeur privé Paris → Mont-Saint-Michel',
 'bourgogne'=>'Chauffeur privé Paris → Bourgogne',
 'parc-asterix'=>'Transfert Paris → Parc Astérix avec chauffeur privé',
 'disneyland-paris'=>'Transfert Paris → Disneyland Paris avec chauffeur privé',
];
foreach($destinationTitles as $key=>$value) $seoTitles['/destinations/'.$key]=$value;
$seoTitle=($seoTitles[$path] ?? $title).' | '.$site['brand'];
$pageUrl=$site['url'].languagePath($path,$lang);

// Reprendre exclusivement les questions et réponses affichées sur cette page.
$pageFaq=[];
if($path==='/faq') foreach($faq as $category) $pageFaq=array_merge($pageFaq,$category);
elseif(str_starts_with($path,'/services/')) $pageFaq=$services[substr($path,10)]['faq'] ?? [];
elseif($guide) $pageFaq=$guide['faq'];
elseif($destination) $pageFaq=$destination['faq'] ?? [];

$breadcrumbs=[['name'=>'Accueil','path'=>'/']];
if($path!=='/') {
 foreach(['/services'=>'Nos services','/destinations'=>'Destinations','/guides'=>'Guides'] as $parent=>$label) {
  if(str_starts_with($path,$parent.'/')) $breadcrumbs[]=['name'=>$label,'path'=>$parent];
 }
 $breadcrumbs[]=['name'=>$destination['title'] ?? $guide['label'] ?? $title,'path'=>$path];
}
$businessId=$site['url'].'/#business';
$structuredData=[
 '@context'=>'https://schema.org',
 '@graph'=>[
  [
   '@type'=>'LocalBusiness','@id'=>$businessId,
   'name'=>$site['brand'],'legalName'=>$site['company'],'url'=>$site['url'].'/',
   'telephone'=>$site['tel'],'email'=>$site['email'],
   'image'=>$site['url'].assetUrl('/assets/paris-chauffeur-classe-v.webp'),
   'address'=>['@type'=>'PostalAddress']+$site['postal_address'],
   'identifier'=>['@type'=>'PropertyValue','propertyID'=>'SIRET','value'=>$site['siret']],
  ],
  [
   '@type'=>'TaxiService','@id'=>$site['url'].'/#chauffeur-service',
   'name'=>'Driver Priority — Chauffeur privé VTC','provider'=>['@id'=>$businessId],
   'serviceType'=>'Chauffeur privé VTC sur réservation',
   'areaServed'=>[
    ['@type'=>'City','name'=>'Paris'],
    ['@type'=>'AdministrativeArea','name'=>'Île-de-France'],
    ['@type'=>'Place','name'=>'Aéroport de Beauvais-Tillé, Oise'],
   ],
  ],
 ],
];
if($path!=='/') {
 $items=[];
 foreach($breadcrumbs as $position=>$crumb) $items[]=[
  '@type'=>'ListItem','position'=>$position+1,
  'name'=>$crumb['name'],'item'=>$site['url'].languagePath($crumb['path'],$lang),
 ];
 $structuredData['@graph'][]=['@type'=>'BreadcrumbList','@id'=>$pageUrl.'#breadcrumb','itemListElement'=>$items];
}
if($pageFaq) {
 $questions=[];
 foreach($pageFaq as $question=>$answer) $questions[]=[
  '@type'=>'Question','name'=>$question,
  'acceptedAnswer'=>['@type'=>'Answer','text'=>$answer],
 ];
 $structuredData['@graph'][]=['@type'=>'FAQPage','@id'=>$pageUrl.'#faq','inLanguage'=>$lang,'mainEntity'=>$questions];
}
