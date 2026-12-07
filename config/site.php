<?php
// Configuration privée facultative pour hébergement mutualisé ; fichier ignoré par Git.
$private=__DIR__.'/local.php';
if (is_file($private)) {
 $values=require $private;
 foreach (['SITE_URL','SMTP_HOST','SMTP_PORT','SMTP_SECURITY','SMTP_USER','SMTP_PASSWORD','SMTP_FROM','CONTACT_TO','CONTACT_RATE_DIR'] as $key) {
  if (isset($values[$key]) && is_string($values[$key]) && !getenv($key)) putenv($key.'='.$values[$key]);
 }
}

// Ne jamais déduire les URL SEO du Host HTTP ou d’un serveur de développement.
// Une ancienne valeur localhost est ignorée, y compris dans config/local.php.
$publicUrl='https://drive-priority.fr';
$configuredUrl=rtrim(trim(getenv('SITE_URL') ?: ''), '/');
$parts=parse_url($configuredUrl);
$host=strtolower($parts['host'] ?? '');
if (filter_var($configuredUrl,FILTER_VALIDATE_URL)
 && ($parts['scheme'] ?? '')==='https'
 && str_contains($host,'.') && !filter_var($host,FILTER_VALIDATE_IP)
 && !preg_match('/(?:^|\.)(?:localhost|local|test|invalid|example)$/', $host)
 && !isset($parts['user']) && !isset($parts['pass']) && !isset($parts['port'])
 && !isset($parts['path']) && !isset($parts['query']) && !isset($parts['fragment'])) {
 $publicUrl=$configuredUrl;
}

return [
 'brand'=>'Drive Priority', 'company'=>'DRIVE PRIORITY',
 // Forme vérifiée dans l’Annuaire des entreprises, SIREN 942837154, le 7 décembre 2026.
 'legal_form'=>'Société par actions simplifiée (SAS)',
 'rcs'=>'942 837 154 RCS Pontoise',
 'publication_director'=>'Manuel Semedo da Veiga',
 'host_name'=>'HOSTINGER INTERNATIONAL LIMITED',
 'host_address'=>'61 Lordou Vironos str., 6023 Larnaca, Chypre',
 'host_email'=>'compliance@hostinger.com',
 'siren'=>'942837154', 'siret'=>'94283715400015', 'capital'=>'1 000,00 €', 'vat'=>'FR10942837154',
 'address'=>'8 rue de Cergy, 95520 Osny, France', 'phone'=>'+33 6 08 05 62 75', 'tel'=>'+33608056275', 'email'=>'contact@drive-priority.fr',
 'postal_address'=>['streetAddress'=>'8 rue de Cergy','postalCode'=>'95520','addressLocality'=>'Osny','addressRegion'=>'Île-de-France','addressCountry'=>'FR'],
 'url'=>$publicUrl,
 'updated'=>'10 novembre 2026',
];
