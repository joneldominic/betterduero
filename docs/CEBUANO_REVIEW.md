# Cebuano: questions for a Boholano speaker

The Cebuano text (542 strings, the same keys as English and Filipino) is a first draft that no Boholano speaker has read yet.
These 36 strings need a decision from someone who speaks it. The rest needs a read-through too.
To fix one, change it in `i18n/ceb.json` and run `npm run build`.

Names of officials, offices, programs and budget titles stay as published. The Filipino text is a first draft too.

## Emergency numbers

Check these first. People may read them in a hurry.

| Key | English | Cebuano | Question |
| --- | --- | --- | --- |
| `safe-desc` | In an emergency, call 911 first. | Kung emerhensiya, tawag una sa 911. | "Kung emerhensiya" or "Sa emerhensiya"? |
| `conf-one` | One source only. Not confirmed yet; in an emergency call 911. | Usa ra ka tinubdan. Wala pa makumpirma; kung emerhensiya, tawag sa 911. | Does this read as "do not rely on this number alone"? |
| `conf-two` | Two sources agree on this number | Managsama ang numero gikan sa duha ka tinubdan | Is it clear that both sources give the same number? |
| `safe-missing` | We have no confirmed direct numbers for a hospital or an ambulance, and no confirmed list of evacuation centers. Call 911 or MDRRMO Duero. | Wala pa mi kumpirmadong direktang numero sa ospital o ambulansya, ug wala pay kumpirmadong listahan sa mga evacuation center. Tawag sa 911 o sa MDRRMO Duero. | Is it clear that we have no hospital or ambulance number, and who to call instead? |
| `hl-mdrrmo` | MDRRMO Duero, disaster and rescue | MDRRMO Duero, katalagman ug rescue | "Katalagman" or "kalamidad" for disaster? `cmci-re` and `cmci-note` use the same word. |
| `hl-pnp` | Duero Municipal Police Station | Estasyon sa Pulis sa Duero | "Estasyon sa Pulis" or "Police Station"? |
| `hl-bfp` | Duero Fire Station | Estasyon sa Bombero sa Duero | "Estasyon sa Bombero" or "Fire Station"? |
| `hl-8888` | Citizens' Complaint Hotline | Hotline sa Reklamo sa Katawhan | This is our own wording, not an official name. Is there a usual one? |
| `off-text` | This page was not saved on your device. The emergency numbers below still work for calls. | Wala ma-save kining panid sa imong device. Magamit gihapon sa pagtawag ang mga numero sa ubos. | Shown when there is no signal. Is it clear at once? |

## Money, taxes and salaries

| Key | English | Cebuano | Question |
| --- | --- | --- | --- |
| `fz-rpt` | Real property tax billing and payment | Bill ug bayad sa amilyar (buhis sa yuta ug bilding) | Is "amilyar" the word people use for the tax on land and buildings? |
| `blank-rate` | Rate | Rate sa buhis | We kept "rate". Is there a Cebuano word people would know? |
| `blank-due` | Due dates | Kataposang adlaw sa pagbayad | Does this read as the deadline? |
| `blank-penalty` | Penalty for paying late | Multa kung ulahi ang bayad | "Multa" or "silot"? |
| `biz-pending-h` | Requirements, fees and processing times | Mga requirement, bayranan ug gidugayon sa proseso | "Gidugayon sa proseso" for processing time? |
| `sal-d` | This is our estimate for the position, before deductions and without allowances. The law gives the position this salary grade, and a 4th class town may pay 75% of the national rate. The lower amount comes from the 2025 table and the higher one from the 2026 table. We do not know which one the council adopted, and it can set a different rate. | Banabana ra namo kini para sa posisyon, wala pa makuhai sa mga deduction ug walay labot ang allowance. Sumala sa balaod, mao kini ang salary grade sa posisyon, ug 75% sa nasudnong kantidad ang pwede ibayad sa lungsod nga 4th class. Gikan sa listahan sa 2025 ang mas ubos nga kantidad, ug sa listahan sa 2026 ang mas taas. Wala mi kahibalo kung asa niini ang gidawat sa konseho, ug pwede kini magbutang og laing kantidad. | Is "banabana" right for an estimate, and is the rest easy to follow? |
| `faq-a2` | Not on this site. It never asks for money, passwords or ID numbers. The payment links open Filipizen, a separate website. | Dili niining website. Dili gyud kini mangayo og kwarta, password o numero sa ID. Ang mga link sa pagbayad moabli sa Filipizen, nga lahi nga website. | Is the warning about money and passwords strong enough? |

## Budget and contracts

These must not sound like an accusation, or like proof that something was built.

| Key | English | Cebuano | Question |
| --- | --- | --- | --- |
| `bud-read-1` | These are budgeted amounts, not money spent and not finished work. | Mga kantidad kini nga gigahin sa badyet, dili kwarta nga nagasto ug dili nahuman nga proyekto. | "Gigahin" for budgeted and "nagasto" for spent? |
| `bud-read-3` | A flag means a person should check the line. It is not a finding of wrongdoing. | Ang flag nagpasabot nga angay susihon sa tawo ang badyet. Dili kini pamatuod og sayop o kalapasan. | Does "kalapasan" sound like an accusation? |
| `bud-pilar` | Probably Pilar, not counted | Lagmit sa Pilar, wala giihap | "Lagmit" or "basin" for probably? |
| `flag-possible_same_project` | Another line has nearly the same title or a different phase of it. Check whether they are one project before counting them separately. | Naay laing badyet nga halos pareha og titulo o laing hugna niini. Susiha una kung usa ra ba ka proyekto sa dili pa ihapon og tagsa. | "Hugna" for a project phase? |
| `con-note` | The status and progress are what DPWH lists. We have not checked the work on site. Amounts are contract amounts, not payments. | Ang kahimtang ug progreso kay sumala sa listahan sa DPWH. Wala pa namo masusi ang trabaho mismo. Kantidad kini sa kontrata, dili bayad. | "Kahimtang" for status and "masusi" for checked? |

## Officials and offices

| Key | English | Cebuano | Question |
| --- | --- | --- | --- |
| `mayor-note` | Elected vice mayor in 2025. Took over as mayor on September 16, 2026. | Napili nga bise mayor niadtong 2025. Milingkod isip mayor niadtong Septyembre 16, 2026. | "Milingkod isip mayor" for took over as mayor? |
| `vice-src` | As vice mayor: confirmed locally on Dec 23, 2026. No published source yet. | Isip bise mayor: gikumpirma sa lugar niadtong Dis 23, 2026. Wala pay gipublikar nga tinubdan. | "Gikumpirma sa lugar" for confirmed locally? |
| `blank-head` | Head | Pangulo | "Pangulo" for the head of an office? `home-lead` uses it for the town's leaders too. |

## Places and history

| Key | English | Cebuano | Question |
| --- | --- | --- | --- |
| `pl-eskaya-d` | Home of the Eskaya, an indigenous community known for its own language and script. Visitors are asked to write to NCIP Bohol first. | Pinuy-anan sa mga Eskaya, usa ka lumad nga komunidad nga nailhan sa kaugalingong pinulongan ug sinulatan. Gihangyo ang mga mobisita nga mosulat una sa NCIP Bohol. | Is "lumad" a word the Eskaya are comfortable with? |
| `pl-anib-d` | A Second World War memorial site. | Dapit sa paghandom sa Ikaduhang Gubat sa Kalibotan. | "Dapit sa paghandom" or "handumanan" for a memorial? |
| `pl-camp-d` | A wooded cliff described as a last stronghold of Boholano insurgents. The municipal page mixes two wars, so the date still needs checking. | Lasangnong pangpang nga gihulagway nga kataposang kuta sa mga Boholanong rebolusyonaryo. Nagkasagol ang duha ka gubat sa panid sa munisipyo, busa angay pang susihon ang petsa. | "Rebolusyonaryo" for insurgents, and "pangpang" for a cliff? |
| `brgy-inland` | Inland | Dili baybayon | Is there a local word for a barangay away from the coast? |
| `brgy-map-src` | Boundaries for reference only, not for settling land disputes. | Para reperensya ra ang mga utlanan, dili para sa panagbangi sa yuta. | "Panagbangi sa yuta" for a land dispute? |
| `hist-tagline` | Town tagline | Bansag sa lungsod | "Bansag" for a town's tagline? |
| `k-attraction` | Attraction | Pasyalanan | "Pasyalanan" or "suroyanan"? |

## Words used all over the site

| Key | English | Cebuano | Question |
| --- | --- | --- | --- |
| `source` | Source: | Tinubdan: | "Tinubdan", "gigikanan" or "source"? |
| `pending-title` | Not yet available | Wala pa dinhi | It says "not here yet". Is that clear for facts we could not find? |
| `footer-resources` | Resources | Mga kapanguhaan | Is "kapanguhaan" too formal? "Resources" may be easier. |
| `wx-overcast` | Overcast | Panganuron | "Panganuron" or "dag-om" for an overcast sky? |
| `faq-a6` | Open an issue on GitHub. The Cebuano text is a first draft, so corrections from Boholanos are very welcome. | Pag-abli og issue sa GitHub. Unang draft pa ang Binisaya dinhi, busa dako namong pasalamat sa mga pagtul-id sa mga Bol-anon. | "Bol-anon" for the people and "Binisaya" for the language? |
