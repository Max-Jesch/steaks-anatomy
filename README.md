# Steak’s Anatomy

**Find your cut in the cow, pig or red deer.** Three interactive 3D anatomical animals you can turn, open up and click, showing where beef, pork and venison cuts sit in the body, why they differ, and what they are called across Europe.

**Live page: https://max-jesch.github.io/steaks-anatomy/**

Switch between **Cow** (`/`), **Pig** (`/pig/`) and **Deer** (`/deer/`) right in the header, each in [English](https://max-jesch.github.io/steaks-anatomy/), [German](https://max-jesch.github.io/steaks-anatomy/de/), [Greek](https://max-jesch.github.io/steaks-anatomy/el/), [Spanish](https://max-jesch.github.io/steaks-anatomy/es/), [French](https://max-jesch.github.io/steaks-anatomy/fr/) and [Italian](https://max-jesch.github.io/steaks-anatomy/it/).

![A cow with a see-through body and the T-bone marked in red on its back, next to a drawn T-bone steak](assets/preview.jpg)

- Pick a cut from the list or click the animal.
- Slide the knife along the back and watch the steak change from chuck eye to ribeye, strip, T-bone and porterhouse.
- Switch the whole cow from US cuts to 25 German cuts, from Fehlrippe to Ochsenschwanz.
- See on one ruler where the US, Germany, Austria, France and Britain cut the same back, and what your slice is called in each.
- Switch between boneless and bone-in, and between the cut alone, all muscles, the organs and the live cow.
- Point at any muscle or organ to see its name.
- Zoom in on any spot with two fingers or the mouse wheel. Move the cow with two fingers, the right mouse button or Shift.
- Every cut shows where it is, what the muscle does, how it looks on the plate, how to cook it, its names in Germany, Austria, France, Italy, Spain, Greece and Britain where a reliable one was found, and its tenderness where it was measured.

## How accurate is it?

The cow is an anatomical model built from 3D scans of real bones and from published muscle and organ weights. Skull, jaw, thigh bone, upper arm and forearm are cattle. Shoulder blade, hip and lower legs are water buffalo, most neck and chest vertebrae are deer, all fitted to cattle proportions. Ribs and tail follow an anatomical atlas of 1898. The 119 muscles run between their real attachment points and were grown until they reached their weights. 39 of those weights come from published cutting tests, the rest are estimates. It is one plausible cow and has not been checked by a vet.

Pig and deer were built the same way, with fewer scans of the right animal: see [Pig model](#pig-model) and [Deer model](#deer-model) for which bones come from where.

The rib cuts start and end where the USDA specification puts them. The steak outlines were traced by eye from labelled Texas A&M teaching sections at four points along the back and blended in between, and the back muscles in the cow follow them.

The country borders on the ruler are the textbook ones. Real shops move them by a rib or two, and names change from region to region.

Found a mistake? Please open an issue.

## Build

The site is plain static files: `index.html`, one folder per language and `assets/`. No server code, no tracking, no requests to other sites.

To change text, cuts or behaviour, edit `src/page.html`, `src/cuts.js`, `src/europe.js` (German cuts and European names), `src/organs.js` or `src/app.js`, then:

```sh
cd src && python3 make.py
```

It also writes `offline/steaks-anatomy.html`, one file of about 7 MB with every animal and language inside. It needs nothing beside it and works without a connection. It is not committed.

This also writes a `debug.html` next to every page, a self-test build that is not committed. Open it with `?selftest=1` and read the console.

### Languages

English texts live in `src/cuts.js`, `src/europe.js`, `src/organs.js` and `src/lang/en.json`. Every other language is one file, such as `src/lang/de.json`. `make.py` stops if a text, a placeholder or a cut is missing. To add a language, copy `src/lang/de.json`, translate it, add its code to `ORDER` in `make.py`, and run `python3 share.py xx` for its share picture.

The translations were not checked by native-speaking butchers. Corrections are very welcome, as an issue or a pull request.


To change only the drawn steak outlines, edit `src/keys.py`, then run `python3 keys.py && python3 make.py` in `src/` (needs `numpy` and `scipy`).

The 3D shapes in `src/data.json` come from a separate model project. `src/cow.py` splits its muscles along the butcher's cutting lines, simplifies them and packs them for the page. The table `CUTS` in that file says which muscles make up which cut:

```sh
cd src && <model project>/tools/venv/bin/python cow.py <model project> && python3 make.py
```

`src/volume.py`, `bones.py`, `parts.py`, `pack.py` and `models/` made the simpler shapes of the first version. The page no longer uses them. They stay because the [making-of page](making-of.html) describes them.

## Licence

Copy it, change it, publish your own version, also commercially.

- **Code, texts, translations and drawings:** [MIT](LICENSE). Keep the licence file.
- **The 3D animals** (`assets/cow.js`, `assets/pig.js`, `assets/deer.js`, `src/**/data.json` and pictures of them): [CC BY 4.0](assets/cow-LICENSE.txt) ([pig](assets/pig-LICENSE.txt), [deer](assets/deer-LICENSE.txt)), because they are built from other people's scans. Keep the credits listed under [Cow model](#cow-model), [Pig model](#pig-model) and [Deer model](#deer-model).
- **three.js and the Sofia Sans font** keep their own licences, linked below.

## Sources and credits

- Steak sections: [Texas A&M Meat Science](https://meat.tamu.edu/meat-science/teaching/ansc-307-meats/)
- Cut limits: [USDA Institutional Meat Purchase Specifications, Series 100](https://www.ams.usda.gov/sites/default/files/media/IMPS100SeriesDraft2020.pdf)
- Tenderness: [ranking of 40 beef muscles](https://meat.tamu.edu/?p=4435), University of Nebraska and NCBA
- European names: [AMA cut database](https://www.fleisch-teilstuecke.at/de-at) (Austria, Germany, Britain, Italy, France), checked against the [AHDB Meat Purchasing Guide](https://projectblue.blob.core.windows.net/media/Default/Trade/MPG/Meat_Purchasing_Guide_2019.pdf), the [French agriculture ministry's cut list](https://info.agriculture.gouv.fr/boagri/document_administratif-d6f82b4e-054e-4a1a-95a7-789a1e46213c/telechargement) and the [USMEF nomenclature guide](https://northernbeef.com/wp-content/uploads/2026/02/1064.GUIDE_beef-cuts_ingles_09oct13.pdf)
- Spanish names: [USMEF international guide](https://www.usa-beef.org/wp-content/uploads/2020/07/1063.GU%C3%8DA_beef-cuts_espa%C3%B1ol_09oct13.pdf) and the [Spanish ministry's magazine](https://www.mapa.gob.es/ministerio/pags/Biblioteca/Revistas/pdf_DYC/DYC_2011_116_72_76.pdf)
- Greek names and borders: several Greek butchers' guides, above all [this one](https://faghta-giagias.blogspot.com/2012/03/blog-post_15.html), which gives the limits by vertebra, and [Cookout](https://cookout.skai.gr/articles/symvoules-gia-mosxari)
- Borders along the back: Germany from the DLG rules as described on [German Wikipedia](https://de.wikipedia.org/wiki/Roastbeef), Austria from the [federal ministry](https://www.bmluk.gv.at/themen/lebensmittel/trad-lebensmittel/speisen/rostbraten.html), France from the ministry list and [butcher training notes](https://data.over-blog-kiwi.com/0/53/96/36/201308/ob_e10b17_technologie-avt-5-boeuf-1-11.pdf), Britain from AHDB
- Hide model of the first version: [Black Angus Cow by Mint](https://mint.gg/free-3d-models/black-angus-cow), CC0
- [three.js](https://threejs.org), MIT ([licence](assets/three-LICENSE.txt))
- [Sofia Sans](https://github.com/lettersoup/Sofia-Sans), SIL Open Font License ([licence](assets/SofiaSans-OFL.txt))

### Cow model

All scans were repaired, reshaped to fit one animal and simplified. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) unless noted.

| Part | Source |
|---|---|
| Skull with horns, lower jaw | [Mammal Research Institute PAS, Open Forest Data](https://doi.org/10.48370/OFD/CR4JZV) |
| Thigh bone | [Smithsonian 3D, USNM PAL 710293](https://3d.si.edu/object/3d/bos-taurus%3A185df298-ab1e-4f4b-887f-6b51c40edac2), CC0 |
| Upper arm | [spogna](https://sketchfab.com/3d-models/675694971dcb44e09f32353604a7a01d) |
| Forearm | [ravi.dhoni.dsvrr](https://sketchfab.com/3d-models/fca9ac4d612d43ba8cb2534974a2d2f2) |
| Loin vertebra | [RISD Nature Lab](https://sketchfab.com/3d-models/6438949e18864e919f6401bd521437bd) |
| Heart | [Visible Heart Laboratories](https://sketchfab.com/3d-models/c49f873ba4be4193b880bdf624957dc4) |
| Shoulder blade, hip, shin and foot bones (water buffalo) | [Piotr Osypiński, Institute of Archaeology and Ethnology PAS](https://zenodo.org/records/10294842) |
| Neck and chest vertebrae, sacrum, talus (deer) | [msorrel](https://sketchfab.com/msorrel), [ebauer4](https://sketchfab.com/ebauer4), [khiggins](https://sketchfab.com/3d-models/89622c14bea94d3480da514ecea4c4fe) |
| Vessels, brain, tongue, larynx, kidneys, uterus, bladder | Leo White for Google, [open-3d-viewer](https://code.google.com/archive/p/open-3d-viewer/), Apache 2.0 |

Layout and muscle courses: Ellenberger, Baum and Dittrich, [*Handbuch der Anatomie der Tiere für Künstler: Rind*, 1898](https://doi.org/10.34726/dig.17763586). Attachments and organ positions: Sisson, [*The Anatomy of the Domestic Animals*, 1914](https://archive.org/details/anatomyofdomesti00siss). Both public domain. Weights: [AHDB Beef Yield Guide](https://www.superiormeats.co.uk/wp-content/uploads/2019/04/beef-yield-guide.pdf) and [Brackebusch et al. 1991](https://doi.org/10.2527/1991.692625x).

### Pig model

Built for a ~115 kg domestic market pig (*Sus scrofa domesticus*; 14 rib pairs, 6 lumbar vertebrae, separate radius/ulna and tibia/fibula, 4 toes per foot, monogastric stomach and conical spiral colon). All scans are [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) and were repaired and fitted to Sisson (1914) proportions.

| Part | Source |
|---|---|
| Skull (wild boar) | [RISD Nature Lab](https://sketchfab.com/3d-models/9e41b058930a4d7889c6e4006ba13e80) |
| Lower jaw (wild boar) | [julianmalik](https://sketchfab.com/3d-models/2efe52a8f95248369131b49de0b51fa1) |
| Upper arm, hip (pig) | portlandmuseum: [upper arm](https://sketchfab.com/3d-models/e9f71612b27b40e78cc1fa903ee56423), [hip](https://sketchfab.com/3d-models/e1ee1a8086ed4bbaa9873341a9f9b448) |
| Heart (pig) | [Visible Heart Laboratories](https://sketchfab.com/3d-models/a83d71eb78104078a501ae569b481ad9) |
| Brain (pig) | [tyork22](https://sketchfab.com/3d-models/f6a8bb1ea7c54b4690d7b42859eceebe) |
| Shoulder blade, shin, heel, hock and toe bones (water buffalo) | [Piotr Osypiński](https://zenodo.org/records/10294842) |
| Neck and chest vertebrae, sacrum, talus (deer) | [msorrel](https://sketchfab.com/msorrel), [ebauer4](https://sketchfab.com/ebauer4), [khiggins](https://sketchfab.com/3d-models/89622c14bea94d3480da514ecea4c4fe) |
| Loin vertebra | [RISD Nature Lab](https://sketchfab.com/3d-models/6438949e18864e919f6401bd521437bd) |
| Thigh bone (cattle) | [Smithsonian 3D](https://3d.si.edu/object/3d/bos-taurus%3A185df298-ab1e-4f4b-887f-6b51c40edac2), CC0 |

Radius, ulna, fibula, wrist, metacarpals, metatarsals, ribs and all organs except heart and brain are modelled, not scanned.

Weights & cuts: Kauffman & St. Clair (1965), Richmond & Berg (1971), USDA IMPS Series 400, DLG, AMA, INAPORC/CIV, AHDB Pork, INTERPORC, and [UNL Porcine Myology](https://porcine.unl.edu/).

### Deer model

Built for a ~140 kg adult European red deer stag (*Cervus elaphus*; 130 cm withers height, 13 rib pairs, 6 lumbar vertebrae, 12-point antlers, intermediate-feeder 4-chamber ruminant stomach, smooth unlobed kidneys, and no gallbladder). All scans are [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) and were fitted to published *Cervus elaphus* osteometry (von den Driesch 1976).

| Part | Source |
|---|---|
| Red deer skull & mandible (*Cervus elaphus*) | [laboratorinatura](https://sketchfab.com/3d-models/0ef7864f14964b3085ce6fec0b98e9fc), [mandible](https://sketchfab.com/3d-models/1c1bd6842b934b309c363b14dc491365) (Museu de Ciències Naturals de Barcelona) |
| Red deer antlers | [tuliii](https://sketchfab.com/3d-models/45356277d64f4bcb8df290bc98f46f0a) |
| Cervine heart | [Visible Heart Laboratories](https://sketchfab.com/3d-models/dc9c67f8136e42708aff938e0a733a01) |
| Vertebrae, sacrum, pelvis, femur, radius/ulna, tibia, metacarpal | [ebauer4](https://sketchfab.com/ebauer4) |
| Scapula, vertebrae, calcaneus, talus, phalanges | [msorrel](https://sketchfab.com/msorrel), [khiggins](https://sketchfab.com/3d-models/89622c14bea94d3480da514ecea4c4fe) |
| Upper arm (cattle), toe tips and one hock bone (water buffalo) | [spogna](https://sketchfab.com/3d-models/675694971dcb44e09f32353604a7a01d), Piotr Osypiński ([Zenodo 10294842](https://zenodo.org/records/10294842)) |

Ribs and all organs except the heart are modelled, not scanned. The metatarsal is a reshaped metacarpal.

Weights, tenderness & cuts: Drew (1985), Tan & Fennessy (1981), Purchas et al. (2010), Hutchison et al. (2014), Bureš et al. (2015), [UNECE Standard for Deer Meat (2013)](https://unece.org/trade/documents/2013/12/deer-meat-carcases-and-cuts), DJV Wildbret, AMA, and British Deer Society.
