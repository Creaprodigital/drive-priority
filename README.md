# DRIVE PRIORITY

Site PHP 8.2+ sans framework, créé à partir de la maquette fournie. Le dépôt initial ne contenait aucun commit ni site à conserver. Identité noir, blanc et or, gabarits partagés, responsive, FAQ native accessible au clavier, formulaire PHP avec SMTP TLS.

## Développement

PHP 8.2+ avec `session`, `openssl`, `mbstring`, `dom` ; Python 3 et OpenSSL pour les tests. Aucun service de base de données ni installation npm n’est nécessaire à l’application. PHPMailer 6.10.0 est inclus dans `vendor/phpmailer` avec sa licence LGPL 2.1.

Depuis la racine du dépôt :

```sh
php -S 0.0.0.0:3000 router.php
```

Dans l’environnement cloud préparé, PHP est accessible via `/workspace/.tools/bin/php`. Les bibliothèques système nécessaires sont extraites localement, sans modification du système.

```sh
PHP_BIN=/workspace/.tools/bin/php python3 tests/smoke.py
```

Les tests démarrent deux serveurs PHP temporaires et un SMTP TLS local avec certificat de test. Ils n’envoient aucun email extérieur. Ports de test : 8090, 8091 et 25252. Tests : 56 routes et métadonnées, 404 et fichiers privés, CSRF, antispam, échappement et validation, succès SMTP, absence de configuration et limitation d’envoi. Les certificats de test ne sont jamais utilisés par l’application en production.

## Configuration et Hostinger

Les coordonnées de l’entreprise sont centralisées dans `config/site.php`. Injecter les variables documentées dans `.env.example` au processus PHP. Ce fichier n’est pas chargé automatiquement. Sur un hébergement mutualisé, copier `config/local.example.php` vers `config/local.php` et compléter ce fichier privé directement sur le serveur ; il est ignoré par Git. Les variables du processus ont priorité.

- `SITE_URL` : origine HTTPS publique pour canonical, Open Graph, hreflang, données structurées et sitemap. Par défaut : `https://drive-priority.fr`. Les valeurs locales, HTTP ou non valides retombent sur cette origine publique. Les URL sont calculées en PHP à chaque requête ; aucun build statique n’est nécessaire. Ne pas utiliser l’en-tête Host de la requête pour les URL SEO.
- `SMTP_HOST`, `SMTP_PORT` (587 par défaut), `SMTP_SECURITY` (`tls` ou `ssl`), `SMTP_USER`, `SMTP_PASSWORD` : paramètres du fournisseur de messagerie réel.
- `SMTP_FROM` : adresse expéditrice autorisée ; `CONTACT_TO` : destinataire des demandes. Aucune adresse n’est inventée ou préconfigurée.
- `CONTACT_RATE_DIR` : répertoire privé, accessible en écriture, hors de la racine web. À défaut : répertoire système temporaire. Chaque adresse réseau est limitée à 5 tentatives valides par heure, y compris en cas d’échec SMTP ; ce compteur résiste aux changements de session. Ne pas activer un proxy de confiance sans adapter l’identification réseau à la configuration réelle.

Le formulaire n’enregistre pas les messages dans une base et ne journalise pas les identifiants SMTP. Une confirmation n’est affichée qu’après acceptation par le serveur SMTP ; cela ne garantit pas la délivrance finale au destinataire. TLS et la vérification du certificat restent activés.

Sur Hostinger, utiliser PHP 8.2+ et Apache/LiteSpeed avec réécriture et `.htaccess` activées. Transférer le site (y compris `.htaccess`, assets et vendor) dans le dossier web. Les dossiers internes sont interdits par `.htaccess`. Ne pas transférer `.git`, `tests`, `.env`, ni les fichiers de développement inutiles. Avec un serveur autre qu’Apache/LiteSpeed, configurer les mêmes interdictions et le contrôleur frontal avant de publier.

Activer HTTPS, cookies sécurisés, `display_errors=Off`, sauvegardes et permissions minimales. Prévoir une tâche planifiée supprimant uniquement les fichiers `.json` de `CONTACT_RATE_DIR` inactifs depuis plus d’une heure (ex. `find /chemin/prive/compteurs -type f -name '*.json' -mmin +65 -delete`). Ne pas utiliser cette commande sur un répertoire partagé contenant d’autres données.

Vérifier après déploiement les URLs propres, les pages privées inaccessibles, la canonical, le sitemap et un véritable envoi sur la messagerie configurée. L’hébergement Hostinger et l’envoi extérieur ne sont pas testés par les tests locaux.

## Pages et visuels

`/`, `/services`, les trois pages de services, `/vehicules`, `/destinations`, `/faq`, `/contact`, `/mentions-legales`, `/politique-confidentialite`, `/cgv`, `/sitemap.xml`, `/robots.txt`.

Les images WebP sont des illustrations générées ou retouchées pour ce projet, inspirées de la maquette. La Classe V reprend le modèle de la photo fournie par l’utilisateur, aussi bien dans les cartes véhicules que dans la scène du hero partagée par les bannières et la page Contact. Ces visuels ne prouvent ni la possession, ni la disponibilité, ni le millésime des véhicules. Les capacités sont présentées à titre indicatif et soumises à confirmation. Aucun faux avis ou engagement commercial non confirmé n’est ajouté. Aucun traceur non essentiel, police distante ou carte embarquée n’est chargé. Le lien Itinéraire n’ouvre Google Maps que sur action de l’utilisateur.

## À compléter avant publication

Les pages juridiques sont des projets. Vérifier forme juridique, RCS, responsable de publication, inscription VTC, assurances, horaires, médiateur effectivement désigné, clauses de paiement/annulation/attente, droit de rétractation selon la qualification de chaque prestation, conservation des demandes et localisation/sous-traitants. Les coordonnées de l’entité Hostinger contractante n’ont pas été vérifiées : les compléter depuis le contrat et les sources officielles. Ne pas considérer ces textes comme une validation juridique.

Le déploiement Hostinger reste une opération distincte de la publication du code sur GitHub.

Contrôles navigateur facultatifs (serveur 3000 actif) :

```sh
NODE_PATH=/workspace/.tools/browser/node_modules node tests/browser.cjs
```

Ce contrôle utilise Playwright et Chromium (`/usr/bin/chromium`), déjà installés dans l’environnement préparé. Il vérifie les liens internes, les H1, les débordements mobiles, le menu et l’accordéon au clavier, puis enregistre les captures dans `/tmp/driver-*.png`.

## Cache et actualisation des visuels

Les liens des ressources utilisent une empreinte SHA-256 de leur contenu (`?v=…`), et non la date du fichier. La feuille `/styles.css` est générée en PHP à partir de `assets/style.css` et versionne chaque image de fond. Sa propre empreinte change aussi lorsqu’une image change : le hero, les cartes et les bannières suivent donc les mises à jour sans renommer manuellement les fichiers. Les pages HTML demandent une revalidation ; Contact reste en `no-store`. Les styles versionnés peuvent rester en cache longtemps.

Après le premier déploiement de ce correctif, purger une fois les caches Hostinger/LiteSpeed/CDN déjà constitués : du code PHP ne peut pas retirer une ancienne page HTML servie en amont sans exécution de PHP. Conserver les paramètres de requête dans les clés du cache CDN. Les déploiements suivants utilisent automatiquement de nouvelles URL lorsque le contenu change. Ces réglages doivent être contrôlés sur l’hébergement réel après déploiement.

Tests du renouvellement des URL, y compris avec dates et tailles de fichiers conservées : `PHP_BIN=/workspace/.tools/bin/php python3 tests/cache.py`. Les tests HTTP de `tests/smoke.py` vérifient aussi les en-têtes et les images CSS versionnées.

La carte Mercedes Classe V possède désormais son propre visuel parisien (`assets/classe-v-paris-card.webp`), avec le van seul et entier. Ce visuel est indépendant du hero et partagé entre l’accueil et la page Véhicules. Son URL est versionnée automatiquement comme les autres images de fond.

Les Classes C et E disposent également de leurs propres illustrations parisiennes (`classe-c-paris-card.webp` et `classe-e-paris-card.webp`), avec chaque berline entière et un cadrage identique à la Classe V. Ces images n’affectent pas le hero.

Les trois cartes véhicules affichent une grande photographie sur toute leur largeur, au-dessus des informations, avec un zoom adapté à chaque modèle et un cadrage conservant les véhicules entiers.

## Destinations & escapades

La rubrique DESTINATIONS du menu ouvre une galerie originale noir et or avec 12 images générées pour Drive Priority : Paris de jour et de nuit, Versailles, Giverny, Fontainebleau & INSEAD, Reims & Champagne, Val de Loire, Normandie, Mont-Saint-Michel, Bourgogne, Parc Astérix et Disneyland Paris. Les textes et la mise en page sont propres à ce site ; le visuel d’un autre site fourni en référence n’est pas réutilisé.

Chaque destination dispose de sa fiche (`/destinations/<slug>`), de métadonnées et d’une entrée dans le sitemap. Les images WebP sont versionnées et chargées progressivement. Les filtres fonctionnent au clavier ; sans JavaScript, toutes les destinations restent accessibles. Les devis préremplissent le service et l’objet du formulaire Contact, sans ajouter de réservation ni paiement automatique. Aucun billet, guide, dégustation ou partenariat commercial n’est présumé inclus.

Test fonctionnel supplémentaire : `NODE_PATH=/workspace/.tools/browser/node_modules node tests/destinations.cjs` (serveur PHP sur le port 3000 actif). Vérifie les 12 fiches, les images et leur versionnement, 7 largeurs d’écran, les filtres clavier, le menu actif, le devis prérempli et échappé et l’accès sans JavaScript.

## Guides SEO et version anglaise

Le footer affiche les coordonnées déjà renseignées dans le projet : DRIVE PRIORITY, 8 rue de Cergy, 95520 Osny, France, SIRET 94283715400015. « Drive Priority » est la marque publique ; « DRIVE PRIORITY » reste la raison sociale dans les informations légales. L’adresse et le SIRET doivent être maintenus à jour dans `config/site.php`.

`/guides` présente trois articles originaux autour de « chauffeur privé VAN » : visites de Paris, transferts aéroports et transferts gares. Chaque guide comprend des conseils pratiques, un sommaire, des questions fréquentes, des liens internes, une demande de devis et des données structurées Article. Les textes ne promettent pas de prix, d’attente gratuite ni de prestations non confirmées.

Le site comprend 28 pages françaises et 28 équivalents anglais sous `/en`, avec des URL anglaises, une canonical propre, des alternates `hreflang` réciproques `fr`/`en` et `x-default`, un sitemap bilingue limité aux 50 pages indexables et `Content-Language`. Le sélecteur FR/EN mène à la page équivalente. Les URL françaises existantes restent inchangées. Les chemins sont définis dans `src/i18n.php`.

La traduction est produite côté serveur à partir du catalogue éditorial `src/translations/en.json`, sans API externe ni traduction JavaScript. Les textes, attributs accessibles et métadonnées sont localisés ; les liens et actions des formulaires restent dans la langue choisie. Les valeurs techniques des services, les identifiants, jetons CSRF et les saisies utilisateur sont préservés. Le formulaire anglais conserve ses validations et protections ; les confirmations et erreurs sont traduites et la redirection après envoi reste en anglais. Les coordonnées publiques du catalogue utilisent des marqueurs liés à `config/site.php`.

Toute nouvelle formulation française doit recevoir une entrée anglaise dans ce catalogue. Les paragraphes des pages juridiques sont également traduits et restent des projets à compléter et valider ; la traduction ne remplace pas une validation juridique. Les traductions ne modifient pas les conditions commerciales.

Validation : `PHP_BIN=/workspace/.tools/bin/php python3 tests/smoke.py` exécute 14 tests, dont SMTP TLS local en français et en anglais et préservation/échappement des saisies. `NODE_PATH=/workspace/.tools/browser/node_modules node tests/i18n.cjs` vérifie les 56 pages sur 6 largeurs, les canonical/hreflang, les liens, le footer, les langues équivalentes, les filtres et le devis prérempli anglais. Les autres tests navigateur et de cache restent disponibles.

## Correctif SEO — décembre 2026

La valeur par défaut de `SITE_URL` est désormais `https://drive-priority.fr`. Même si une ancienne variable contient `http://localhost:8080`, les URL SEO utilisent le domaine public. `.env.example` n’est toujours pas chargé automatiquement. Sur Hostinger, renseigner également `SITE_URL=https://drive-priority.fr` dans la configuration PHP ou `config/local.php` pour aligner la configuration effective. Ne pas écraser les paramètres SMTP et autres valeurs privées existantes.

Les titres de recherche sont définis dans `src/seo.php`, séparément des H1 et libellés de navigation. Les 12 destinations disposent de conseils de trajet et de questions propres à chaque destination dans `src/destination-details.php`, traduits via le catalogue anglais. Les pages qui affichent une FAQ fournissent le même contenu dans FAQPage. Le graphe JSON-LD comporte LocalBusiness avec PostalAddress, TaxiService et BreadcrumbList sur les pages internes. Les identifiants de l’entreprise et du service restent identiques entre les langues. Les pages 404 et les six pages légales françaises et anglaises en attente de validation sont en noindex. Beauvais-Tillé est situé explicitement dans l’Oise, hors Île-de-France.

Ces balises aident les moteurs à interpréter le contenu ; elles ne garantissent pas une indexation, une position ni un résultat enrichi. Aucun montant ni avis client n’est ajouté sans information réelle fournie par l’exploitant. L’adresse publique est `contact@drive-priority.fr`, confirmée active et testée par l’exploitant. Les identifiants SMTP restent privés et ne sont pas modifiés automatiquement sur le serveur.

Après validation locale :

1. Sauvegarder les fichiers du site en production, puis transférer le correctif dans le dossier web existant en conservant `config/local.php` et les secrets SMTP. L’application PHP n’a pas d’étape npm de build.
2. Mettre à jour la valeur effective de `SITE_URL` et purger le cache Hostinger/LiteSpeed/CDN. Si nécessaire, actualiser OPcache selon la procédure de l’hébergeur.
3. Vérifier la source de `/`, `/services/transfert-aeroports`, `/destinations/versailles` et leurs équivalents anglais : canonical, og:url, og:image et hreflang doivent commencer par `https://drive-priority.fr`.
4. Vérifier `/robots.txt` et les 50 entrées indexables de `/sitemap.xml`, ainsi que l’accès public à une image Open Graph. Aucune URL localhost ne doit rester dans ces réponses.
5. Dans la propriété vérifiée Google Search Console de `https://drive-priority.fr/` (ou la propriété de domaine), ouvrir **Sitemaps**, soumettre `https://drive-priority.fr/sitemap.xml`, puis vérifier le statut. Utiliser ensuite l’inspection d’URL pour demander l’indexation de l’accueil et des pages prioritaires. Une soumission du sitemap n’est pas une garantie d’indexation immédiate.
6. Créer ou revendiquer la fiche Google Business Profile avec la marque Drive Priority, la bonne catégorie et les zones réellement desservies. Si l’adresse n’accueille pas le public, la masquer sur la fiche et configurer une activité de zone desservie. Terminer la vérification demandée par Google avant d’intégrer des avis réels, leur source et leur lien.

Les tests locaux ne constituent pas une preuve de mise en ligne sur Hostinger ni de soumission dans Search Console. Ces deux opérations nécessitent les accès aux services concernés.

## Pages légales, marque et contenus VTC

La marque publique est **Drive Priority**, avec **DRIVE PRIORITY** comme raison sociale. Le logo textuel, les titres, le copyright, les emails applicatifs et les données structurées suivent cette identité. Les fiches Google et les réseaux sociaux sont à harmoniser depuis leurs comptes respectifs ; aucune modification de ces services n’est effectuée par le code du site.

L’adresse publique est `contact@drive-priority.fr`, confirmée active et testée par l’utilisateur. Les exemples privés de configuration emploient cette adresse pour `SMTP_FROM` et `CONTACT_TO`. Reporter ces valeurs dans la configuration réelle du serveur, avec les paramètres SMTP de la boîte autorisée, puis tester un véritable envoi. Un test local avec un SMTP simulé ne confirme pas la configuration du serveur Hostinger.

Les trois documents juridiques restent en attente des informations légales et commerciales vérifiées. En français et en anglais, ils reçoivent une balise robots et l’en-tête HTTP `X-Robots-Tag: noindex, follow`. Ils restent en HTTP 200, accessibles depuis le footer et autorisés dans robots.txt pour que les moteurs puissent lire la directive. Ils sont exclus du sitemap, qui contient donc 50 URL au lieu de 56. La description des CGV est descriptive. Les annotations éditoriales ont été retirées du rendu public à la demande de l’utilisateur. **Le noindex ne rend pas les documents juridiquement complets et ne provoque pas un retrait instantané des résultats déjà indexés.**

Pour finaliser les mentions légales, obtenir la forme juridique, le RCS et sa ville, le responsable de publication, l’inscription au registre VTC et les coordonnées de l’entité d’hébergement contractante. Pour les CGV, valider les paiements, annulations, attente, assurances, réclamations, médiateur désigné et régime applicable aux prestations. Pour la confidentialité, documenter les sous-traitants réels, la localisation et les durées de conservation appliquées. Après validation, mettre à jour le texte français et sa traduction, puis retirer uniquement la route validée de `$legalDraftRoutes` dans `src/legal.php` ; vérifier l’absence de noindex et sa réintégration au sitemap avant toute nouvelle demande d’indexation.

Le terme VTC figure dans les titles et H1 de l’accueil, des services, de leurs trois fiches et des véhicules. Les descriptions précisent les trajets, les rendez-vous et les modalités de devis. Les pages accueil, services et véhicules disposent de textes pratiques propres à chaque page, traduits en anglais. Aucun service 24h/24, suivi de vol ou temps d’attente gratuit n’est annoncé sans confirmation.

## Vérifications d’identité — 7 décembre 2026

La forme SAS, le capital, le siège et l’identité du président Manuel Semedo da Veiga ont été vérifiés dans l’attestation RNE INPI disponible depuis l’Annuaire des entreprises : https://annuaire-entreprises.data.gouv.fr/entreprise/drive-priority-942837154. Le RCS 942 837 154 RCS Pontoise figure dans la fiche Pappers et son annonce BODACC : https://www.pappers.fr/entreprise/drive-priority-942837154. Les conditions universelles Hostinger désignent HOSTINGER INTERNATIONAL LIMITED, 61 Lordou Vironos str., 6023 Larnaca, Chypre, pour les clients établis en France : https://www.hostinger.com/fr/legal/termes-universels-de-contrat-de-service. Ces éléments sont centralisés dans `config/site.php` et affichés en français et anglais. Le numéro de téléphone de l’hébergeur, le numéro EVTC et l’assurance restent à justifier. L’absence de médiateur désigné a été confirmée par l’utilisateur : aucune adhésion n’est présumée.

Les clauses commerciales ont été rédigées à la demande de l’utilisateur : devis sept jours sous réserve de disponibilité, confirmation écrite, virement avant le début de la prestation et absence d’acompte par défaut, annulation avant prise en charge sans frais par défaut sauf condition particulière chiffrée et acceptée, remboursement des sommes non dues sous quatorze jours, traitement des réclamations sous quatorze jours. Ces règles concernent les futures réservations après leur communication et ne modifient pas les contrats déjà conclus.

Les CGV limitent expressément leur champ au transport de passagers avec chauffeur. Elles ne couvrent pas la location sans chauffeur également mentionnée dans l’objet social. La clause de rétractation distingue ces prestations et ne présume pas que toute activité commercialisée sous l’appellation VTC est automatiquement exclue du droit de rétractation.

Les documents restent en noindex jusqu’à réception des justificatifs nécessaires. Les annotations de brouillon ont été retirées du rendu public à la demande de l’utilisateur ; les points à finaliser restent suivis dans ce document et le dossier de finalisation. Les paramètres réels de conservation Hostinger et de messagerie ne sont pas accessibles depuis ce dépôt : aucune durée non appliquée n’est présentée comme une configuration technique vérifiée.

## Retrait des annotations éditoriales

À la demande explicite de l’utilisateur, les mentions « à compléter », « à valider », « à renseigner » et les instructions de vérification destinées à l’éditeur ne sont plus affichées dans les six pages légales françaises et anglaises. Le bandeau conserve uniquement la date de mise à jour. Les coordonnées vérifiées, les conditions commerciales et les pages sont conservées. Le noindex et l’exclusion du sitemap restent actifs.

Ce nettoyage ne crée aucun numéro EVTC, contrat d’assurance, adhésion à un médiateur ou durée de conservation non vérifiés. L’absence de médiateur reste indiquée comme un fait, sans annotation de brouillon. Les informations et actions manquantes sont suivies dans le dossier de finalisation ; le retrait des annotations ne vaut pas validation juridique.
