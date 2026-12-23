# Cebuano: strings to check first

The Cebuano text (466 strings, the same keys as English and Filipino) is a first draft that no Boholano speaker has read yet.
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
| `sal-d` | This is our estimate for the position, before deductions and without allowances. The law gives the position this salary grade, and a 4th class town may pay 75% of the national rate. The lower amount comes from the 2025 table and the higher one from the 2026 table. We do not know which one the council adopted, and it can set a different rate. | Banabana ra namo kini para sa posisyon, wala pa makuhai sa mga deduction ug walay labot ang allowance. Sumala sa balaod, mao kini ang salary grade sa posisyon, ug 75% sa nasudnong kantidad ang pwede ibayad sa lungsod nga 4th class. Gikan sa listahan sa 2025 ang mas ubos nga kantidad, ug sa listahan sa 2026 ang mas taas. Wala mi kahibalo kung asa niini ang gidawat sa konseho, ug pwede kini magbutang og laing kantidad. | "Banabana" for estimate, "wala pa makuhai sa mga deduction" for before deductions. |
| `tax-pending` | We found no published Duero tax rates, due dates or discounts. Please ask the municipal treasurer before you pay. | Wala mi makakita og gipublikar nga kantidad sa buhis, petsa sa pagbayad o diskwento para sa Duero. Palihog pangutana una sa municipal treasurer sa dili pa mobayad. | "kantidad sa buhis" for tax rate; "petsa sa pagbayad" for due date. |
| `fz-rpt` | Real property tax billing and payment | Bill ug bayad sa buhis sa yuta (amilyar) | "buhis sa yuta" says land only, while the tax also covers buildings. "(amilyar)" is added for that. |
| `fz-po` | Payment order billing | Bill gikan sa payment order | "payment order" kept in English. |
| `faq-a2` | Not on this site. It never asks for money, passwords or ID numbers. The payment links open Filipizen, a separate website. | Dili niining website. Dili gyud kini mangayo og kwarta, password o numero sa ID. Ang mga link sa pagbayad moabli sa Filipizen, nga lahi nga website. | The warning that the site never asks for money or passwords. |

## Placeholder fields

| Key | English | Cebuano | What to check |
| --- | --- | --- | --- |
| `blank-head` | Head | Pangulo | Head of a municipal office. Same word as `gov-offices-d`. |
| `blank-location` | Where to find it | Asa kini makit-an | Where an office is inside the municipal hall. |
| `blank-rate` | Rate | Kantidad sa buhis | Tax rate, as in `tax-pending`. |
| `blank-discount` | Discount for paying early | Diskwento kung sayo mobayad | "sayo" for early. |
| `blank-penalty` | Penalty for paying late | Multa kung ulahi ang bayad | "Multa" or "silot"? |
| `blank-runs` | Who runs it | Kinsa ang nagdumala | Who runs the ambulance. |
| `blank-contact` | Who to call | Kinsa ang tawagan | For evacuation centers. |
| `tax-rpt` | Real property tax (amilyar) | Amilyar (buhis sa yuta ug building) | "building" kept in English, as in `fz-rpt`. |
| `safe-hosp` | Nearest hospital | Pinakaduol nga ospital |  |
| `vice-src` | As vice mayor: confirmed locally on Dec 23, 2026. No published source yet. | Isip bise mayor: gikumpirma sa lugar niadtong Dis 23, 2026. Wala pay gipublikar nga tinubdan. | "Gikumpirma sa lugar" for confirmed locally. |
| `mayor-src` | As mayor: the reports do not say whether this is permanent. | Isip mayor: wala giingon sa mga report kung permanente ba kini. | "permanente" kept from the old note. |

## Other strings I am least sure of

| Key | English | Cebuano | What to check |
| --- | --- | --- | --- |
| `mayor-note` | Elected vice mayor in 2025. Took over as mayor on September 16, 2026. | Napili nga bise mayor niadtong 2025. Milingkod isip mayor niadtong Septyembre 16, 2026. | "Milingkod isip mayor" for took over as mayor. |
| `vice-note` | Elected to the council in 2025 with the most votes. | Napili sa konseho niadtong 2025 nga labing daghag boto. | "labing daghag boto" for the most votes. |
| `gov-conflict` | The municipal website still shows Al C. Taculad as mayor and Hernes A. Bajao as vice mayor. News reports from September 2026 say otherwise, and this page follows them. | Nakabutang pa gihapon sa website sa munisipyo nga si Al C. Taculad ang mayor ug si Hernes A. Bajao ang bise mayor. Lahi ang giingon sa mga balita niadtong Septyembre 2026, ug mao kini ang gisunod niining panid. | "Lahi ang giingon" for "say otherwise". |
| `bud-read-1` | These are budgeted amounts, not money spent and not finished work. | Mga kantidad kini nga gigahin sa badyet, dili kwarta nga nagasto ug dili nahuman nga proyekto. | "gigahin" for budgeted, "nagasto" for spent. |
| `bud-read-3` | A flag means a person should check the line. It is not a finding of wrongdoing. | Ang flag nagpasabot nga angay susihon sa tawo ang badyet. Dili kini pamatuod og sayop o kalapasan. | "kalapasan" is stronger than "mali". Check that it does not sound like an accusation. |
| `bud-totals-d` | Only lines that name Duero alone are added up. Some may repeat the same project, so the totals can be too high. | Mga badyet nga Duero ra ang gihisgotan ang giapil. Posible nga nasubli ang ubang proyekto, busa mahimong sobra ang kinatibuk-an. | "mahimong sobra" for "can be too high". |
| `bud-related` | Lines that may be the same project | Mga badyet nga posibleng usa ra ka proyekto | "posibleng usa ra ka proyekto" for may be the same project. |
| `b27-d` | Congress approved the final 2027 budget on December 23, 2026. The President still has to sign it and can remove items. Only Duero National High School is named in it, and no public works project names Duero. | Giaprobahan sa Kongreso ang pinal nga badyet sa 2027 niadtong Disyembre 23, 2026. Kinahanglan pa kining pirmahan sa Presidente, nga pwede motangtang og pipila ka bahin. Duero National High School ra ang gihisgotan niini, ug walay proyekto sa public works nga naghisgot sa Duero. | "giaprobahan", "pirmahan" and "motangtang og pipila ka bahin". |
| `con-note` | The status and progress are what DPWH lists. We have not checked the work on site. Amounts are contract amounts, not payments. | Ang kahimtang ug progreso kay sumala sa listahan sa DPWH. Wala pa namo masusi ang trabaho mismo. Kantidad kini sa kontrata, dili bayad. | "kahimtang" for status, "masusi" for checked. |
| `cmci-note` | DTI added resiliency in 2017 and innovation in 2022, so do not compare scores across those years. It shows no score for 2018. | Gidugang sa DTI ang kalig-on sa katalagman niadtong 2017 ug ang inobasyon niadtong 2022, busa ayaw itandi ang puntos anang mga tuiga. Wala kini gipakita nga puntos para sa 2018. | "kalig-on sa katalagman" for resiliency. |
| `gov-offices-d` | The law says every town must have these offices. We have not confirmed who heads them yet. | Sumala sa balaod, kinahanglan naay ingon ani nga mga opisina ang matag lungsod. Wala pa namo makumpirma kung kinsa ang mga pangulo. | "mga pangulo" for heads of offices. |
| `bud-shared` | Shared with Jagna, not counted | Kabahin ang Jagna, wala giihap | "Kabahin ang Jagna" for shared with Jagna. |
| `bud-pilar` | Probably Pilar, not counted | Lagmit sa Pilar, wala giihap | "Lagmit" for probably; some say "Basin". |
| `flag-possible_same_project` | Another line has nearly the same title or a different phase of it. Check whether they are one project before counting them separately. | Naay laing badyet nga halos pareha og titulo o laing hugna niini. Susiha una kung usa ra ba ka proyekto sa dili pa ihapon og tagsa. | "hugna" for project phase. |
| `flag-barangay_unclear` | The title says "Poblacion", which is not one of Duero's 21 barangay names. It probably means San Antonio, the listed poblacion. | "Poblacion" ang naa sa titulo, nga wala sa mga ngalan sa 21 ka barangay sa Duero. Lagmit San Antonio ang gipasabot, ang nalista nga poblacion. | "Poblacion" sentence. |
| `brgy-inland` | Inland | Dili baybayon | "Dili baybayon" for inland. Is there a better local word? |
| `brgy-off` | Names come from DILG's directory, which does not say when it was last updated. Officials elected in October 2023 stay in office until the next barangay election on November 13, 2028. | Gikan sa direktoryo sa DILG ang mga ngalan, ug wala giingon kung kanus-a kini kataposang gi-update. Magpabilin sa pwesto ang mga napili niadtong Oktubre 2023 hangtod sa sunod nga eleksyon sa barangay sa Nobyembre 13, 2028. | "kataposang gi-update" for last updated. |
| `brgy-map-src` | Boundaries for reference only, not for settling land disputes. | Para reperensya ra ang mga utlanan, dili para sa panagbangi sa yuta. | "panagbangi sa yuta" for land dispute. |
| `pl-camp-d` | A wooded cliff described as a last stronghold of Boholano insurgents. The municipal page mixes two wars, so the date still needs checking. | Lasangnong pangpang nga gihulagway nga kataposang kuta sa mga Boholanong rebolusyonaryo. Nagkasagol ang duha ka gubat sa panid sa munisipyo, busa angay pang susihon ang petsa. | "rebolusyonaryo" for insurgents, "pangpang" for cliff. |
| `pl-eskaya-d` | Home of the Eskaya, an indigenous community known for its own language and script. Visitors are asked to write to NCIP Bohol first. | Pinuy-anan sa mga Eskaya, usa ka lumad nga komunidad nga nailhan sa kaugalingong pinulongan ug sinulatan. Gihangyo ang mga mobisita nga mosulat una sa NCIP Bohol. | "lumad" for indigenous. Please check that the Eskaya are comfortable with it. |
| `pl-anib-d` | A Second World War memorial site. | Dapit sa paghandom sa Ikaduhang Gubat sa Kalibotan. | "Dapit sa paghandom" for memorial site. |
| `pl-sagungan-d` | A mountain you can hike. Ask the Municipal Tourism Office before you go. | Bukid nga pwede masaka. Pangutana una sa Municipal Tourism Office sa dili pa moadto. | "Bukid nga pwede masaka" for a mountain you can hike. |
| `pl-eskaya-alt` | Statue of Mariano Datahan at the Eskaya school in Taytay, 2006 | Estatwa ni Mariano Datahan sa eskwelahan sa Eskaya sa Taytay, 2006 | Photo caption. |
| `hist-tagline` | Town tagline | Bansag sa lungsod | "Bansag" for tagline. |
| `home-lead` | Town leadership | Mga pangulo sa lungsod | "Mga pangulo sa lungsod" for town leadership. |
| `footer-resources` | Resources | Mga kapanguhaan | "Mga kapanguhaan" is formal. "Resources" may be easier. |
| `st-area-col` | Figure | Gidaghanon | "Gidaghanon" for figure. |
| `faq-a6` | Open an issue on GitHub. The Cebuano text is a first draft, so corrections from Boholanos are very welcome. | Pag-abli og issue sa GitHub. Unang draft pa ang Binisaya dinhi, busa dako namong pasalamat sa mga pagtul-id sa mga Bol-anon. | "Bol-anon" and "Binisaya" as we call ourselves and the language. |
| `ac-6` | Budget titles stay in English, as published. | Magpabilin sa Iningles ang mga titulo sa badyet, sumala sa pagkapublikar. | "pagkapublikar" for as published. |
