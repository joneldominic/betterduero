# Cebuano: strings to check first

The Cebuano text (409 strings, the same keys as English and Filipino) is a first draft that no Boholano speaker has read yet.
To fix one, change it in `i18n/ceb.json` and run `python3 scripts/build_pages.py`.

Names of officials, offices, programs and budget titles stay as published. The Filipino text is a first draft too.

## Emergency numbers, fees and requirements

| Key | English | Cebuano | What to check |
| --- | --- | --- | --- |
| `safe-desc` | In an emergency, call 911 first. | Kung emerhensiya, tawag una sa 911. | "Kung emerhensiya, tawag una sa 911": is "Kung emerhensiya" or "Sa emerhensiya" what people say? |
| `safe-warn` | Every local number shows how many sources we found for it. If one does not answer, call 911. | Nakabutang sa matag lokal nga numero kung pila ang among nakit-ang tinubdan niini. Kung walay motubag, tawag sa 911. | "tinubdan" for source; some may only know "gigikanan" or "source". |
| `conf-two` | Two sources agree on this number | Nagkauyon ang duha ka tinubdan niining numeroha | "Nagkauyon" for two sources that agree; "Managsama" may be clearer. |
| `conf-one` | One source only. Not confirmed yet; in an emergency call 911. | Usa ra ka tinubdan. Wala pa makumpirma; kung emerhensiya, tawag sa 911. | "Wala pa makumpirma" must read as "do not rely on this alone". |
| `safe-missing` | We have no confirmed direct numbers for a hospital or an ambulance, and no confirmed list of evacuation centers. Call 911 or MDRRMO Duero. | Wala pa mi kumpirmadong direktang numero sa ospital o ambulansya, ug wala pay kumpirmadong listahan sa mga evacuation center. Tawag sa 911 o sa MDRRMO Duero. | "katalagman", "evacuation center" and the mix with English terms. |
| `hl-pnp` | Duero Municipal Police Station | Estasyon sa Pulis sa Duero | "Estasyon sa Pulis" or "Police Station"? |
| `hl-mdrrmo` | MDRRMO Duero, disaster and rescue | MDRRMO Duero, katalagman ug rescue | "katalagman" for disaster; "kalamidad" is common too. |
| `hl-bfp` | Duero Fire Station | Estasyon sa Bombero sa Duero | "Estasyon sa Bombero" or "Fire Station"? |
| `hl-8888` | Citizens' Complaint Hotline | Hotline sa Reklamo sa Katawhan | "Hotline sa Reklamo sa Katawhan" is my own wording, not an official name. |
| `safe-offline` | This page is saved on your phone after your first visit, so you can open it without a signal. | Ma-save kining panid sa imong selpon human sa imong unang pagbisita, busa maablihan nimo kini bisan walay signal. | "Ma-save" and "signal" are left as people use them. |
| `off-text` | This page was not saved on your device. The emergency numbers below still work for calls. | Wala ma-save kining panid sa imong device. Magamit gihapon sa pagtawag ang mga numero sa ubos. | Shown when there is no signal, so it must be clear at once. |
| `svc-missing-d` | The Citizen's Charter page on the municipal website is empty, so we have no confirmed fees, requirements or steps for these. Please ask at the municipal hall. | Walay sulod ang panid sa Citizen's Charter sa website sa munisipyo, busa wala pa mi kumpirmadong bayranan, requirement o lakang para niini. Palihog pangutana sa munisipyo. | Fees and requirements: "bayranan", "requirement", "lakang". |
| `biz-pending` | We found no published list of requirements, fees or processing times for Duero. We will add them once the municipal hall confirms them. | Wala mi makakita og gipublikar nga listahan sa mga requirement, bayranan o gidugayon sa proseso para sa Duero. Idugang namo kini kung makumpirma na sa munisipyo. | "gidugayon sa proseso" for processing time. |
| `tax-pending` | We found no published Duero tax rates, due dates or discounts. Please ask the municipal treasurer before you pay. | Wala mi makakita og gipublikar nga kantidad sa buhis, petsa sa pagbayad o diskwento para sa Duero. Palihog pangutana una sa municipal treasurer sa dili pa mobayad. | "kantidad sa buhis" for tax rate; "petsa sa pagbayad" for due date. |
| `fz-rpt` | Real property tax billing and payment | Bill ug bayad sa buhis sa yuta (amilyar) | "buhis sa yuta" says land only, while the tax also covers buildings. "(amilyar)" is added for that. |
| `fz-po` | Payment order billing | Bill gikan sa payment order | "payment order" kept in English. |
| `faq-a2` | Not on this site. It never asks for money, passwords or ID numbers. The payment links open Filipizen, a separate website. | Dili niining website. Dili gyud kini mangayo og kwarta, password o numero sa ID. Ang mga link sa pagbayad moabli sa Filipizen, nga lahi nga website. | The warning that the site never asks for money or passwords. |

## Other strings I am least sure of

| Key | English | Cebuano | What to check |
| --- | --- | --- | --- |
| `mayor-note` | Elected vice mayor in 2025. Took over as mayor on September 16, 2026. The reports do not say whether this is permanent. | Napili nga bise mayor niadtong 2025. Milingkod isip mayor niadtong Septyembre 16, 2026. Wala giingon sa mga report kung permanente ba kini. | "Milingkod isip mayor" for took over as mayor. |
| `gov-conflict` | The municipal website still shows Al C. Taculad as mayor and Hernes A. Bajao as vice mayor. News reports from September 2026 say otherwise, and this page follows them. | Nakabutang pa gihapon sa website sa munisipyo nga si Al C. Taculad ang mayor ug si Hernes A. Bajao ang bise mayor. Lahi ang giingon sa mga balita niadtong Septyembre 2026, ug mao kini ang gisunod niining panid. | "Lahi ang giingon" for "say otherwise". |
| `bud-read-1` | These are budgeted amounts, not money spent and not finished work. | Mga kantidad kini nga gigahin sa badyet, dili kwarta nga nagasto ug dili nahuman nga proyekto. | "gigahin" for budgeted, "nagasto" for spent. |
| `bud-read-3` | A flag means a person should check the line. It is not a finding of wrongdoing. | Ang flag nagpasabot nga angay susihon sa tawo ang badyet. Dili kini pamatuod og sayop o kalapasan. | "kalapasan" is stronger than "mali". Check that it does not sound like an accusation. |
| `bud-totals-d` | Only lines that name Duero alone are added up. Some may repeat the same project, so the totals can be too high. | Mga badyet nga Duero ra ang gihisgotan ang giapil. Posible nga nasubli ang ubang proyekto, busa mahimong sobra ang kinatibuk-an. | "mahimong sobra" for "can be too high". |
| `bud-shared` | Shared with Jagna, not counted | Kabahin ang Jagna, wala giihap | "Kabahin ang Jagna" for shared with Jagna. |
| `bud-pilar` | Probably Pilar, not counted | Lagmit sa Pilar, wala giihap | "Lagmit" for probably; some say "Basin". |
| `flag-possible_same_project` | Another line has nearly the same title or a different phase of it. Check whether they are one project before counting them separately. | Naay laing badyet nga halos pareha og titulo o laing hugna niini. Susiha una kung usa ra ba ka proyekto sa dili pa ihapon og tagsa. | "hugna" for project phase. |
| `flag-barangay_unclear` | The title says "Poblacion", which is not one of Duero's 21 barangay names. It probably means San Antonio, the listed poblacion. | "Poblacion" ang naa sa titulo, nga wala sa mga ngalan sa 21 ka barangay sa Duero. Lagmit San Antonio ang gipasabot, ang nalista nga poblacion. | "Poblacion" sentence. |
| `brgy-inland` | Inland | Dili baybayon | "Dili baybayon" for inland. Is there a better local word? |
| `brgy-map-src` | Boundaries for reference only, not for settling land disputes. | Para reperensya ra ang mga utlanan, dili para sa panagbangi sa yuta. | "panagbangi sa yuta" for land dispute. |
| `pl-camp-d` | A wooded cliff described as a last stronghold of Boholano insurgents. The municipal page mixes two wars, so the date still needs checking. | Lasangnong pangpang nga gihulagway nga kataposang kuta sa mga Boholanong rebolusyonaryo. Nagkasagol ang duha ka gubat sa panid sa munisipyo, busa angay pang susihon ang petsa. | "rebolusyonaryo" for insurgents, "pangpang" for cliff. |
| `pl-eskaya-d` | Home of the Eskaya, an indigenous community known for its own language and script. Visitors are asked to write to NCIP Bohol first. | Pinuy-anan sa mga Eskaya, usa ka lumad nga komunidad nga nailhan sa kaugalingong pinulongan ug sinulatan. Gihangyo ang mga mobisita nga mosulat una sa NCIP Bohol. | "lumad" for indigenous. Please check that the Eskaya are comfortable with it. |
| `pl-anib-d` | A Second World War memorial site. | Dapit sa paghandom sa Ikaduhang Gubat sa Kalibotan. | "Dapit sa paghandom" for memorial site. |
| `hist-tagline` | Town tagline | Bansag sa lungsod | "Bansag" for tagline. |
| `home-lead` | Town leadership | Mga pangulo sa lungsod | "Mga pangulo sa lungsod" for town leadership. |
| `footer-resources` | Resources | Mga kapanguhaan | "Mga kapanguhaan" is formal. "Resources" may be easier. |
| `st-area-col` | Figure | Gidaghanon | "Gidaghanon" for figure. |
| `faq-a6` | Open an issue on GitHub. The Cebuano text is a first draft, so corrections from Boholanos are very welcome. | Pag-abli og issue sa GitHub. Unang draft pa ang Binisaya dinhi, busa dako namong pasalamat sa mga pagtul-id sa mga Bol-anon. | "Bol-anon" and "Binisaya" as we call ourselves and the language. |
| `ac-6` | Budget titles stay in English, as published. | Magpabilin sa Iningles ang mga titulo sa badyet, sumala sa pagkapublikar. | "pagkapublikar" for as published. |
