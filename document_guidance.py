# -*- coding: utf-8 -*-
"""
Actionable Document Readiness & Recovery Guidance (EN / HI / MR).

Standalone module with no Flask/DB imports. Provides:
  - why_needed: plain-language explanation of why the office requests it
  - where_to_get: official/standard issuing office or portal
  - if_missing: safe, realistic next step if the citizen does not have it
  - alternative_note: clearly labelled general guidance (never invented rules)

All guidance explicitly distinguishes verified general procedures from
scheme-specific requirements that must be confirmed with the issuing department.
"""

DOCUMENT_GUIDANCE = {
    'Aadhaar Card': {
        'en': {
            'why_needed': 'Used by many departments for identity confirmation and DBT linking.',
            'where_to_get': 'UIDAI Aadhaar Seva Kendra, designated bank branch, or post office (official portal: myaadhaar.uidai.gov.in).',
            'if_missing': 'Check if you can enrol or update details at the nearest Aadhaar centre. Carry another photo ID such as Voter ID or Ration Card while confirming whether the scheme accepts alternatives.',
            'alternative_note': 'Confirm directly with the scheme office; some schemes accept alternative identity documents during initial application.',
        },
        'hi': {
            'why_needed': 'कई विभाग पहचान की पुष्टि और DBT खाते से जोड़ने के लिए इसका उपयोग करते हैं।',
            'where_to_get': 'UIDAI आधार सेवा केंद्र, बैंक शाखा या डाकघर (आधिकारिक पोर्टल: myaadhaar.uidai.gov.in)।',
            'if_missing': 'नजदीकी आधार केंद्र पर नामांकन या सुधार कराएं। तब तक मतदाता पहचान पत्र या राशन कार्ड साथ रखें और कार्यालय से विकल्प पूछें।',
            'alternative_note': 'सीधे योजना कार्यालय से पुष्टि करें; कुछ योजनाएं प्रारंभिक आवेदन में वैकल्पिक पहचान स्वीकार करती हैं।',
        },
        'mr': {
            'why_needed': 'अनेक विभाग ओळख पडताळणी व DBT जोडणीसाठी आधार वापरतात.',
            'where_to_get': 'UIDAI आधार सेवा केंद्र, बँक शाखा किंवा पोस्ट ऑफिस (अधिकृत पोर्टल: myaadhaar.uidai.gov.in).',
            'if_missing': 'जवळच्या आधार केंद्रावर नोंदणी किंवा दुरुस्ती करा. तोपर्यंत मतदार ओळखपत्र किंवा रेशन कार्ड सोबत ठेवा व पर्याय विचारा.',
            'alternative_note': 'योजनेच्या कार्यालयात थेट खात्री करा; काही योजना पर्यायी ओळखपत्र स्वीकारतात.',
        },
    },
    'Ration Card': {
        'en': {
            'why_needed': 'Confirms household composition and often serves as food/income-category proof.',
            'where_to_get': 'State Food & Civil Supplies Department / Tehsil Supply Office / Aaple Sarkar Seva Kendra (MH: mahafood.gov.in).',
            'if_missing': 'Apply for a new ration card or request a duplicate copy at your Tehsil Supply Office / CSC. Migrant families under PMUY 2.0 may submit a prescribed self-declaration.',
            'alternative_note': 'Confirm with the local supply office whether a family composition declaration is accepted temporarily.',
        },
        'hi': {
            'why_needed': 'परिवार के सदस्यों और अक्सर आय/खाद्य श्रेणी की पुष्टि के लिए।',
            'where_to_get': 'खाद्य एवं नागरिक आपूर्ति विभाग / तहसील आपूर्ति कार्यालय / आपले सरकार सेवा केंद्र (MH: mahafood.gov.in)।',
            'if_missing': 'तहसील आपूर्ति कार्यालय या CSC में नया या डुप्लिकेट राशन कार्ड बनवाएं। PMUY 2.0 में प्रवासी परिवार स्व-घोषणा दे सकते हैं।',
            'alternative_note': 'स्थानीय आपूर्ति कार्यालय से पूछें कि क्या अस्थायी रूप से परिवार घोषणा पत्र स्वीकार्य है।',
        },
        'mr': {
            'why_needed': 'कुटुंबातील सदस्य आणि अन्न/उत्पन्न प्रवर्गाची खात्री करण्यासाठी.',
            'where_to_get': 'अन्न व नागरी पुरवठा विभाग / तहसील पुरवठा कार्यालय / आपले सरकार सेवा केंद्र (MH: mahafood.gov.in).',
            'if_missing': 'तहसील पुरवठा कार्यालयात किंवा CSC मध्ये नवीन/दुबार रेशन कार्डसाठी अर्ज करा. PMUY 2.0 अंतर्गत स्थलांतरित कुटुंबांना स्व-घोषणेचा पर्याय आहे.',
            'alternative_note': 'स्थानिक पुरवठा कार्यालयात तात्पुरत्या पर्यायाची खात्री करा.',
        },
    },
    'Income Certificate': {
        'en': {
            'why_needed': 'Verifies that annual family income falls within the scheme limit.',
            'where_to_get': 'Tehsildar Office / Setu / Aaple Sarkar Seva Kendra (Maharashtra portal: aaplesarkar.mahaonline.gov.in).',
            'if_missing': 'Apply at your local Tehsil or Aaple Sarkar Kendra with basic household income declaration/proof. In some MH schemes (e.g. Ladki Bahin), Yellow or Orange ration cards serve in place of an income certificate.',
            'alternative_note': 'Always confirm whether your specific ration card category waives the income certificate.',
        },
        'hi': {
            'why_needed': 'पुष्टि करता है कि वार्षिक पारिवारिक आय योजना की सीमा के भीतर है।',
            'where_to_get': 'तहसीलदार कार्यालय / सेतु / आपले सरकार सेवा केंद्र (MH पोर्टल: aaplesarkar.mahaonline.gov.in)।',
            'if_missing': 'तहसील या आपले सरकार केंद्र पर आवेदन करें। कुछ MH योजनाओं (जैसे लाडकी बहीण) में पीला/नारंगी राशन कार्ड आय प्रमाण पत्र का काम करता है।',
            'alternative_note': 'संबंधित कार्यालय से पुष्टि करें कि आपके राशन कार्ड पर आय प्रमाण पत्र जरूरी है या नहीं।',
        },
        'mr': {
            'why_needed': 'वार्षिक कौटुंबिक उत्पन्न योजनेच्या मर्यादेत असल्याचे सिद्ध करते.',
            'where_to_get': 'तहसीलदार कार्यालय / सेतू / आपले सरकार सेवा केंद्र (MH पोर्टल: aaplesarkar.mahaonline.gov.in).',
            'if_missing': 'तहसील किंवा आपले सरकार केंद्रात अर्ज करा. काही MH योजनांमध्ये (उदा. लाडकी बहीण) पिवळे/नारिंगी रेशन कार्ड उत्पन्नाचा पुरावा मानले जाते.',
            'alternative_note': 'तुमच्या रेशन कार्ड प्रकारासाठी उत्पन्न दाखला आवश्यक आहे का याची कार्यालयात खात्री करा.',
        },
    },
    'BPL Certificate': {
        'en': {
            'why_needed': 'Shows household inclusion in the Below Poverty Line (BPL) / SECC priority list required by NSAP and several welfare schemes.',
            'where_to_get': 'Gram Panchayat / Block Development Office (rural) or Municipal Office (urban).',
            'if_missing': 'Ask your Gram Sevak or Block Office to check whether your family name appears in the existing BPL/SECC list and how to request a certified extract.',
            'alternative_note': 'If not listed in BPL, check state schemes or AB-PMJAY 70+ / MH MJPJAY categories that may not require a BPL card.',
        },
        'hi': {
            'why_needed': 'NSAP व कई कल्याण योजनाओं के लिए BPL/SECC सूची में नाम होना आवश्यक होता है।',
            'where_to_get': 'ग्राम पंचायत / ब्लॉक विकास कार्यालय (ग्रामीण) या नगर पालिका (शहरी)।',
            'if_missing': 'ग्राम सेवक या ब्लॉक कार्यालय से जांचें कि आपका नाम BPL/SECC सूची में है या नहीं, और प्रमाणित प्रति कैसे मिलेगी।',
            'alternative_note': 'सूची में नाम न हो तो 70+ आयुष्मान वय वंदना या राज्य की अन्य योजनाएं जांचें।',
        },
        'mr': {
            'why_needed': 'NSAP व अनेक कल्याण योजनांसाठी BPL/SECC यादीतील समावेश आवश्यक असतो.',
            'where_to_get': 'ग्रामपंचायत / गट विकास कार्यालय (ग्रामीण) किंवा नगरपालिका (शहरी).',
            'if_missing': 'ग्रामसेवक किंवा गट कार्यालयात तुमचे नाव BPL/SECC यादीत आहे का ते तपासा व प्रमाणित प्रत मागा.',
            'alternative_note': 'नाव नसल्यास 70+ आयुष्मान वय वंदना किंवा राज्याच्या इतर योजना तपासा.',
        },
    },
    'Bank Account Details': {
        'en': {
            'why_needed': 'Needed for Direct Benefit Transfer (DBT) so assistance goes straight to the beneficiary account.',
            'where_to_get': 'Any nationalised/scheduled bank branch or India Post Payments Bank (zero-balance PMJDY accounts available).',
            'if_missing': 'Visit the nearest bank or post office to open a basic zero-balance account (PM Jan Dhan Yojana). Ask about Aadhaar-DBT seeding if required.',
            'alternative_note': 'Do NOT share your OTP, ATM PIN, or full account details with strangers or unofficial websites.',
        },
        'hi': {
            'why_needed': 'DBT के माध्यम से सहायता राशि सीधे लाभार्थी के खाते में भेजने के लिए।',
            'where_to_get': 'कोई भी बैंक शाखा या इंडिया पोस्ट पेमेंट्स बैंक (PM जन धन शून्य-बैलेंस खाता उपलब्ध)।',
            'if_missing': 'नजदीकी बैंक या डाकघर में शून्य-बैलेंस खाता खुलवाएं और जरूरत होने पर DBT लिंकिंग कराएं।',
            'alternative_note': 'अपना OTP, ATM PIN या खाता विवरण किसी अनजान व्यक्ति या अनधिकृत वेबसाइट पर साझा न करें।',
        },
        'mr': {
            'why_needed': 'DBT द्वारे मदत थेट लाभार्थ्याच्या बँक खात्यात जमा होण्यासाठी.',
            'where_to_get': 'कोणतीही बँक शाखा किंवा इंडिया पोस्ट पेमेंट्स बँक (PM जन धन शून्य-शिल्लक खाते उपलब्ध).',
            'if_missing': 'जवळच्या बँकेत किंवा पोस्टात शून्य-शिल्लक खाते उघडा व आवश्यक असल्यास DBT लिंकिंग करून घ्या.',
            'alternative_note': 'तुमचा OTP, ATM PIN किंवा खाते तपशील कोणालाही किंवा अनधिकृत संकेतस्थळावर देऊ नका.',
        },
    },
    'Age Proof': {
        'en': {
            'why_needed': 'Confirms age-specific thresholds (such as 21–65, 40–79, 60+, 65+, or 70+).',
            'where_to_get': 'Birth certificate (Gram Panchayat / Municipal body), school leaving certificate, Voter ID (EPIC), or Aadhaar.',
            'if_missing': 'Ask your Gram Panchayat / hospital record desk for a birth record extract, or your former school for a leaving certificate.',
            'alternative_note': 'Confirm with the scheme office which exact age proof document is accepted in your district.',
        },
        'hi': {
            'why_needed': 'आयु सीमा (जैसे 21–65, 40–79, 60+, 65+, या 70+) की पुष्टि के लिए।',
            'where_to_get': 'जन्म प्रमाण पत्र (ग्राम पंचायत / नगर निकाय), स्कूल छोड़ने का प्रमाण पत्र, वोटर ID या आधार।',
            'if_missing': 'ग्राम पंचायत/अस्पताल से जन्म रिकॉर्ड या पुराने स्कूल से प्रमाण पत्र मांगे।',
            'alternative_note': 'अपने जिले में कौन सा आयु प्रमाण मान्य है, इसकी कार्यालय से पुष्टि करें।',
        },
        'mr': {
            'why_needed': 'वयोमर्यादा (उदा. 21–65, 40–79, 60+, 65+, किंवा 70+) तपासण्यासाठी.',
            'where_to_get': 'जन्म दाखला (ग्रामपंचायत / नगरपालिका), शाळा सोडल्याचा दाखला, मतदार ओळखपत्र किंवा आधार.',
            'if_missing': 'ग्रामपंचायत/रुग्णालयातून जन्म नोंद किंवा जुन्या शाळेतून दाखला मागवा.',
            'alternative_note': 'तुमच्या जिल्ह्यात कोणता वयाचा पुरावा स्वीकारला जातो याची खात्री करा.',
        },
    },
    'Death Certificate': {
        'en': {
            'why_needed': 'Required for widow pension (IGNWPS) and family benefit schemes after death of a spouse/breadwinner.',
            'where_to_get': 'Registrar of Births & Deaths at Gram Panchayat / Municipal Corporation (portal: dc.crsorgi.gov.in).',
            'if_missing': 'Register the event with the local Registrar of Births & Deaths. If delayed beyond 30 days, ask the Tehsil/Registrar about delayed-registration steps.',
            'alternative_note': 'Delayed registration involves official verification; carry hospital/burial records if available.',
        },
        'hi': {
            'why_needed': 'विधवा पेंशन (IGNWPS) और राष्ट्रीय परिवार लाभ योजना जैसी सहायता के लिए।',
            'where_to_get': 'ग्राम पंचायत / नगर निगम में जन्म-मृत्यु रजिस्ट्रार (पोर्टल: dc.crsorgi.gov.in)।',
            'if_missing': 'स्थानीय रजिस्ट्रार के पास पंजीकरण कराएं। देरी होने पर तहसील/रजिस्ट्रार से विलंबित पंजीकरण प्रक्रिया पूछें।',
            'alternative_note': 'यदि अस्पताल या अंतिम संस्कार रिकॉर्ड हों तो उन्हें साथ रखें।',
        },
        'mr': {
            'why_needed': 'विधवा निवृत्तीवेतन (IGNWPS) व राष्ट्रीय कुटुंब लाभ योजनेसाठी आवश्यक.',
            'where_to_get': 'ग्रामपंचायत / महानगरपालिका जन्म-मृत्यू नोंदणी कार्यालय (पोर्टल: dc.crsorgi.gov.in).',
            'if_missing': 'स्थानिक नोंदणी कार्यालयात नोंद करा. उशीर झाल्यास तहसील/नोंदणी अधिकाऱ्यांना विलंबित नोंदणीची प्रक्रिया विचारा.',
            'alternative_note': 'उपलब्ध असल्यास रुग्णालय किंवा अंत्यसंस्काराच्या नोंदी सोबत ठेवा.',
        },
    },
    'Disability Certificate': {
        'en': {
            'why_needed': 'Confirms benchmark disability percentage (typically 40% or more under PwD Act, 2016) for schemes like ADIP and NDFDC loans.',
            'where_to_get': 'Government Civil/District Hospital Medical Board or apply online via the official UDID portal (swavlambancard.gov.in).',
            'if_missing': 'Visit your District Hospital disability board with ID/address proof and prior medical records to apply for assessment & UDID card.',
            'alternative_note': 'No fee should be demanded for official medical-board evaluation.',
        },
        'hi': {
            'why_needed': 'ADIP व NDFDC ऋण जैसी योजनाओं हेतु 40% या अधिक विकलांगता की पुष्टि के लिए।',
            'where_to_get': 'सरकारी जिला अस्पताल मेडिकल बोर्ड या आधिकारिक UDID पोर्टल (swavlambancard.gov.in)।',
            'if_missing': 'जिला अस्पताल में ID, पते के प्रमाण और पुराने इलाज के कागजों के साथ UDID मूल्यांकन के लिए आवेदन करें।',
            'alternative_note': 'आधिकारिक मूल्यांकन हेतु किसी भी अनधिकृत शुल्क का भुगतान न करें।',
        },
        'mr': {
            'why_needed': 'ADIP व NDFDC कर्ज यांसारख्या योजनांसाठी 40% किंवा अधिक अपंगत्व सिद्ध करण्यासाठी.',
            'where_to_get': 'शासकीय जिल्हा रुग्णालय वैद्यकीय मंडळ किंवा अधिकृत UDID पोर्टल (swavlambancard.gov.in).',
            'if_missing': 'ओळखपत्र, पत्त्याचा पुरावा व जुन्या वैद्यकीय कागदपत्रांसह जिल्हा रुग्णालयात UDID तपासणीसाठी अर्ज करा.',
            'alternative_note': 'अधिकृत तपासणीसाठी कोणतीही अनधिकृत रक्कम देऊ नका.',
        },
    },
}

# Aliases so slight label variants in SCHEME_DETAILS match cleanly.
_ALIASES = {
    "husband's death certificate": 'Death Certificate',
    'disability certificate (40%+)': 'Disability Certificate',
    'secc/bpl certificate (not required for 70+ category)': 'BPL Certificate',
    'income certificate (not required for 70+ category)': 'Income Certificate',
    'secc certificate': 'BPL Certificate',
    'secc/bpl certificate': 'BPL Certificate',
    'aadhaar card of child': 'Aadhaar Card',
    'age proof of deceased': 'Age Proof',
    'bank passbook': 'Bank Account Details',
    'bank details': 'Bank Account Details',
    'death certificate': 'Death Certificate',
    'ration card': 'Ration Card',
    'aadhaar card': 'Aadhaar Card',
    'income certificate': 'Income Certificate',
    'bpl certificate': 'BPL Certificate',
    'age proof': 'Age Proof',
    'bank account details': 'Bank Account Details',
    'disability certificate': 'Disability Certificate',
}


def get_document_guidance(doc_name, lang='en'):
    """Return structured guidance dict for a required document name, or None
    if no verified general guidance entry exists yet."""
    if not doc_name:
        return None
    lang = lang if lang in ('en', 'hi', 'mr') else 'en'
    if doc_name in DOCUMENT_GUIDANCE:
        return DOCUMENT_GUIDANCE[doc_name].get(lang, DOCUMENT_GUIDANCE[doc_name]['en'])
    lowered = doc_name.strip().lower()
    canonical = _ALIASES.get(lowered)
    if canonical and canonical in DOCUMENT_GUIDANCE:
        return DOCUMENT_GUIDANCE[canonical].get(lang, DOCUMENT_GUIDANCE[canonical]['en'])
    # Partial prefix check for compound strings like "Aadhaar Card (optional for ...)"
    for key in DOCUMENT_GUIDANCE:
        if lowered.startswith(key.lower()):
            return DOCUMENT_GUIDANCE[key].get(lang, DOCUMENT_GUIDANCE[key]['en'])
    if 'passbook' in lowered or 'bank account' in lowered:
        return DOCUMENT_GUIDANCE['Bank Account Details'].get(lang, DOCUMENT_GUIDANCE['Bank Account Details']['en'])
    return None
