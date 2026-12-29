// How US venison cuts (UNECE / North American) line up with German Wildbret (Jägersprache), Austria, France, Italy, Spain, Greece and Britain.
// A missing country means no reliable distinct venison name was found.
const LANDS=Object.fromEntries(Object.entries({us:'en',de:'de',at:'de',fr:'fr',it:'it',es:'es',gr:'el',uk:'en'}).map(([k,l])=>[k,[L.lands[k],l]]));
// Borders along the 13-rib + 6-lumbar red deer back: 5.5 is between ribs 5 and 6, 13.5 is the step from rib 13 to lumbar vertebra L1.
const BACK={
de:[['Vorderer Rücken',1,5.5,'Vord. Rücken'],['Hirschkarree',5.5,13.5,'Karree'],['Hirschrücken',13.5,19.0,'Rücken']],
at:[['Vorderer Rücken',1,5.5,'Vord. Rücken'],['Hirschkarree',5.5,13.5,'Karree'],['Rücken (Ziemer)',13.5,19.0,'Rücken']],
fr:[['Collier / Épaule',1,5.5,'Épaule'],['Carré de côtes',5.5,12.5,'Carré'],['Selle / Filet',12.5,19.0,'Selle']],
uk:[['Fore-end',1,4.5,'Fore'],['Rack (8-rib)',4.5,12.5,'Rack'],['Loin (Saddle)',12.5,19.0,'Loin']],
gr:[['Σπάλα',1,5.5,'Σπάλα'],['Καρέ',5.5,12.5,'Καρέ'],['Κοντραφιλέτο',12.5,19.0,'Κοντραφιλέτο']]};
const EU={
'venison-rack':{g:['de-karree'],de:'Hirschkarree, Kotelettstrang',at:'Hirschkarree',fr:'Carré de côtes, côtelettes',it:'Carrè, costolette',es:'Costillar de lomo',gr:'Καρέ, παϊδάκια',uk:'Venison rack, best end',
 x:'Export and British specs typically cut an 8-rib Frenched rack (ribs 5 to 12); German Wildbret keeps the whole thoracic rib back together as Hirschkarree.'},
backstrap:{g:['de-ruecken'],de:'Hirschrücken, Hirschlachs',at:'Ausgelöster Rücken',fr:'Filet, longe, faux-filet',it:'Controfiletto, sella (%bone)',es:'Lomo',gr:'Κοντραφιλέτο, φιλέτο ράχης',uk:'Venison loin, backstrap',
 x:'Two classic quirks: US hunters lift the entire muscle from rib 1 to hip as one boneless “backstrap” (German Hirschlachs), and French game kitchens often call this outer loin “filet” and the inner tenderloin “filet mignon”.'},
saddle:{g:['de-ruecken'],de:'Hirschrücken (%bone), Ziemer',at:'Rücken (%bone), Ziemer',fr:'Selle de cerf',it:'Sella di cervo',es:'Lomo con hueso',uk:'Saddle of venison',
 x:'In Britain, France and Germany the lumbar back is traditionally roasted whole on both sides of the spine as a saddle, selle or Ziemer so the bone protects the ultra-lean meat.'},
tenderloin:{g:['de-filet'],de:'Hirschfilet, Lendenfilet',at:'Lungenbraten, Filet',fr:'Filet mignon, filet',it:'Filetto',es:'Solomillo',gr:'Φιλέτο',uk:'Venison fillet',
 x:'The same slender inner muscle everywhere. In Austria it is Lungenbraten; in German watch the word Lende, which can mean either the Filet or the lumbar back.'},
sirloin:{g:['de-huefte'],de:'Hüfte, Blume',at:'Hüferl, Hüferscherzel',fr:'Rumsteck de cuissot',it:'Scamone',es:'Cadera',uk:'Haunch rump, chump',
 x:'European hunters group the hip (Hüfte / Blume) with the haunch (Keule) and prize it as the tenderest grilling steak in the leg.'},
'chuck-eye':{g:['de-karree'],de:'Vorderer Rücken, Kammstück',at:'Vorderer Rücken',fr:'Basse côte',it:'Reale',es:'Aguja',uk:'Fore-end, chuck',
 x:'In German game cutting these front five ribs stay attached to the thoracic back (Vorderer Rücken) or go into braising cuts.'},
'flat-iron':{g:['de-blatt'],de:'Schaufelstück, Flat Iron',at:'Schulterscherzel',fr:'Paleron',it:'Cappello del prete',es:'Llana',uk:'Feather blade',
 x:'Traditionally left inside the whole shoulder (Blatt) for stew; once separated and stripped of its central tendon it grills like a fine steak.'},
'mock-tender':{g:['de-blatt'],de:'Falsches Filet',at:'Mageres Meisel',fr:'Jumeau',es:'Pez',uk:'Chuck tender',
 x:'Usually stays inside the German Blatt for goulash or braised shoulder.'},
shoulder:{g:['de-blatt'],de:'Blatt, Schulter',at:'Blatt, Schulter',fr:'Épaule',it:'Spalla',es:'Paletilla',gr:'Σπάλα',uk:'Venison shoulder',
 x:'German hunters call the foreleg shoulder “Blatt” (literally leaf/blade) and lift it cleanly along the natural seam off the ribcage during Zerwirken.'},
neck:{g:['de-traeger'],de:'Träger, Hals',at:'Träger, Hals',fr:'Collier',it:'Collo',es:'Cuello',gr:'Λαιμός',uk:'Venison neck',
 x:'In German hunting language (Jägersprache) the deer’s neck is called the Träger (“carrier”), cut cleanly between C7 and T1.'},
brisket:{g:['de-rippen'],de:'Brust, Brustkern',at:'Brust',fr:'Poitrine',it:'Petto',es:'Pecho',gr:'Στήθος',uk:'Venison breast',
 x:'Too thin on a deer to smoke like beef brisket; European butchers group it with the ribs for stocks, ragout or venison sausage.'},
ribs:{g:['de-rippen'],de:'Rippen, Schälrippen',at:'Rippen',fr:'Plat de côtes',it:'Costine',es:'Costillar',gr:'Πλευρά',uk:'Thin rib, ribs',
 x:'In Germany grouped with the breast as Rippen und Brust — traditionally boned out for Wildhack, bratwurst or stock.'},
flank:{g:['de-duennung'],de:'Dünnung, Bauchlappen',at:'Dünnung, Bauch',fr:'Flanc, flanchet',it:'Pancia',es:'Falda',gr:'Κοιλιά',uk:'Flank',
 x:'Thin abdominal wall behind the last rib; mostly rolled, braised or minced for game sausage.'},
'top-round':{g:['de-oberschale'],de:'Oberschale',at:'Schale',fr:'Tende de tranche',it:'Fesa',es:'Tapa',gr:'Τρανς',uk:'Topside',
 x:'The prime roasting and schnitzel piece inside the haunch (Keule / Schlögel).'},
'bottom-round':{g:['de-unterschale'],de:'Unterschale',at:'Tafelstück',fr:'Gîte à la noix, sous-noix',it:'Sottofesa',es:'Contra',uk:'Silverside',
 x:'Often kept together with the eye of round (Rolle) for German Hirschbraten or Sauerbraten.'},
'eye-round':{g:['de-rolle'],de:'Rolle, Semerrolle',at:'Weißes Scherzel',fr:'Rond de gîte',it:'Girello, magatello',es:'Redondo',gr:'Νουά',uk:'Salmon cut, eye round',
 x:'The tidy lean cylinder along the rear edge of the haunch, prized for carpaccio and air-dried Wildschinken.'},
knuckle:{g:['de-nuss'],de:'Nuss, Kugel',at:'Nuss',fr:'Noix, tranche grasse',it:'Noce',es:'Babilla',gr:'Στρογγυλό',uk:'Thick flank, knuckle',
 x:'The rounded four-muscle bundle in front of the thigh bone — called thick flank in Britain even though it sits in the haunch.'},
shank:{g:['de-haxe'],de:'Haxe, Lauf, Wadel',at:'Stelze, Wadschinken',fr:'Jarret, gîte',it:'Stinco, ossobuco (%sliced)',es:'Jarrete, morcillo',gr:'Κότσι',uk:'Venison shank, shin',
 x:'Called Lauf (“runner”) in German hunting terminology and Wadel or Stelze in the south and Austria.'},
cheek:{g:['de-baeckchen'],de:'Hirschbäckchen',at:'Hirschbackerl',fr:'Joue',it:'Guancia',es:'Carrillera',gr:'Μάγουλα',uk:'Venison cheek',
 x:'Small, collagen-rich jaw muscle — a prized braising delicacy everywhere.'}};
const DE_GROUPS=['Rücken','Keule (Schlegel)','Blatt und Träger','Rippen, Brust und Bauch','Haxe und Kopf'];
const DE_CUTS=[
{id:'de-karree',n:'Hirschkarree',a:'Kotelettstrang, Vorderer Rücken',g:0,us:['venison-rack','chuck-eye'],p:'long_chuck spin_chuck comp_chuck mult_chuck ilio_chuck long_rib spin_rib comp_rib mult_rib ilio_rib backribs'.split(' '),s:9.0,rg:[1,13.5],rr:[6,13],
 w:'The thoracic back (ribs 1 to 13, or trimmed as an 8-rib Karree) with the slender ribs Frenched.',
 c:'Roast whole on the bone or slice into Hirschkoteletts; pull at 52–55 °C.',
 x:'German Wildbret splits the back at the last rib: ribs 1–13 form the Vorderer Rücken / Karree, lumbar L1–L6 the Hinterer Rücken.'},
{id:'de-ruecken',n:'Hirschrücken',a:'Ziemer (%bone), Hirschlachs',g:0,us:['backstrap','saddle'],p:['long_loin','mult_loin','ilio_loin','psoas'],s:15.5,rg:[13.5,19.0],rr:[13],
 w:'The lumbar back behind the last rib (L1 to L6); often sold whole on the bone as Ziemer or boned out as Hirschlachs.',
 c:'Roast whole on the bone for festive Sunday game, or sear boned medallions in butter and juniper.',
 x:'Switch to bone-in and the Hirschfilet sits underneath the spine — together they make the classic saddle (Ziemer).'},
{id:'de-filet',n:'Hirschfilet',a:'Lendenfilet',g:0,us:['tenderloin']},
{id:'de-huefte',n:'Hüfte',a:'Blume, Steakhüfte',g:1,us:['sirloin'],c:'The tenderest steak cut in the Keule: hot pan, rare to medium-rare.'},
{id:'de-oberschale',n:'Oberschale',g:1,us:['top-round'],c:'Hirschrouladen, medallions, schnitzel or pink roast.'},
{id:'de-unterschale',n:'Unterschale',g:1,us:['bottom-round','eye-round'],p:['bicep_f','eye_round'],sh:['Biceps femoris','Semitendinosus'],
 w:'The outside and rear edge of the haunch (Keule).',c:'Classic Hirschbraten, Sauerbraten or cured venison ham.',
 x:'Often stays paired with the Rolle (eye of round) during Zerwirken.'},
{id:'de-rolle',n:'Rolle',a:'Semerrolle, Schwanzrolle',g:1,us:['eye-round']},
{id:'de-nuss',n:'Nuss',a:'Kugel',g:1,us:['knuckle'],c:'Tender Hirschbraten, medallions or Geschnetzeltes.'},
{id:'de-blatt',n:'Blatt',a:'Schulter, Bug',g:2,us:['shoulder','flat-iron','mock-tender'],p:['triceps','arm','teres','serratus','infra','supra'],sh:['Infraspinatus','Triceps brachii'],
 w:'The whole foreleg shoulder lifted cleanly along the natural seam off the ribcage.',
 c:'Hirschgulasch, braised shoulder roast or ragout; separated cleanly, the Schaufelstück makes a fine flat iron steak.',
 x:'In German Jägersprache the shoulder is called Blatt — traditionally kept whole for braising rather than cut into US sub-steaks.'},
{id:'de-traeger',n:'Träger',a:'Hals, Nacken',g:2,us:['neck'],c:'Braised Hirschragout, goulash, game stock or wild burger.'},
{id:'de-rippen',n:'Rippen und Brust',a:'Brustkern, Leiter',g:3,us:['ribs','brisket'],p:['ribs','brisket'],v:[18,-4,1.5,.12,0],
 w:'The lower ribcage and sternum floor beneath the rack and shoulder.',
 c:'Boned out for Wildhack, game bratwurst and rich Wildfond, or slow-braised on the bone.'},
{id:'de-duennung',n:'Dünnung',a:'Bauchlappen, Flanke',g:3,us:['flank']},
{id:'de-haxe',n:'Haxe',a:'Lauf, Wadel',g:4,us:['shank'],c:'Slow-braised whole (geschmorte Hirschhaxe) or cross-cut as venison ossobuco.'},
{id:'de-baeckchen',n:'Hirschbäckchen',a:'Bäckchen',g:4,us:['cheek']}
];
const plain=t=>typeof t==='string'?t.replace(/%(\w+)/g,(m,k)=>L.tok[k]):t;
if(L.cuts){CUTS.forEach(c=>['w','j','l','c'].forEach((k,i)=>c[k]=L.cuts[c.id][i]));DE_CUTS.forEach(c=>Object.assign(c,L.decuts[c.id]||{}));for(const k in EU)EU[k].x=L.eu[k];
  for(const k in FACE)[FACE[k].n,FACE[k].t]=L.face[k];for(const k in ORGANS)[ORGANS[k][0],ORGANS[k][2]]=L.organs[k];GROUPS.splice(0,9,...L.groups);DE_GROUPS.splice(0,9,...L.degroups)}
for(const k in EU)for(const l in LANDS)EU[k][l]=plain(EU[k][l]);DE_CUTS.forEach(c=>{c.a=plain(c.a);for(const l in c.names)c.names[l]=plain(c.names[l])});
DE_CUTS.forEach(c=>{const u=CUTS.find(k=>k.id===c.us[0]),e=EU[c.us[0]];for(const k of ['p','sh','v','w','j','l','c'])if(c[k]==null)c[k]=u[k];c.sys='de';c.x=c.x||e.x;c.eu=Object.assign({},e,c.names)});
CUTS.forEach(c=>{c.sys='us';c.eu=EU[c.id];c.x=c.eu.x});
