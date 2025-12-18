#!/usr/bin/env python3
"""
Script to add comprehensive Hindi translations
"""

import re

def update_hindi_translations():
    translations = {
        # Basic terms
        "Welcome": "स्वागत है",
        "Digital Farm Management Portal": "डिजिटल फार्म प्रबंधन पोर्टल",
        "Implementing Biosecurity Measures in Pig and Poultry Farms": "सुअर और मुर्गी फार्मों में जैव सुरक्षा उपायों का कार्यान्वयन",
        "Manage your farm animals, track vaccinations, generate QR codes, and visualize your farm data with our comprehensive platform.": "हमारे व्यापक प्लेटफॉर्म के साथ अपने खेत के जानवरों का प्रबंधन करें, टीकाकरण ट्रैक करें, क्यूआर कोड जेनरेट करें, और अपने फार्म डेटा को देखें।",
        "Get Started": "शुरुआत करें",
        "User Management": "उपयोगकर्ता प्रबंधन",
        "Register new users or login for existing users. Manage your farm profile and location details.": "नए उपयोगकर्ताओं को पंजीकृत करें या मौजूदा उपयोगकर्ताओं के लिए लॉगिन करें। अपने फार्म प्रोफाइल और स्थान विवरण प्रबंधित करें।",
        "Animal Tracking": "पशु ट्रैकिंग",
        "Record detailed information about your animals including age, breed, vaccination dates, and health records.": "अपने जानवरों के बारे में विस्तृत जानकारी रिकॉर्ड करें जिसमें उम्र, नस्ल, टीकाकरण की तारीख और स्वास्थ्य रिकॉर्ड शामिल हैं।",
        "QR Code Generation": "क्यूआर कोड जेनरेशन",
        "Generate unique QR codes for each animal with print option for easy identification and tracking.": "आसान पहचान और ट्रैकिंग के लिए प्रिंट विकल्प के साथ प्रत्येक जानवर के लिए अनूठे क्यूआर कोड जेनरेट करें।",
        "Cloud Database": "क्लाउड डेटाबेस",
        "All your data is securely stored in MongoDB Atlas cloud database, accessible from anywhere.": "आपका सारा डेटा MongoDB Atlas क्लाउड डेटाबेस में सुरक्षित रूप से संग्रहीत है, कहीं से भी पहुंच योग्य।",
        "Data Visualization": "डेटा विजुअलाइजेशन",
        "View your farm statistics through interactive charts and tables for better decision making.": "बेहतर निर्णय लेने के लिए इंटरैक्टिव चार्ट और तालिकाओं के माध्यम से अपने फार्म के आंकड़े देखें।",
        "Ready to Modernize Your Farm Management?": "अपने फार्म प्रबंधन को आधुनिक बनाने के लिए तैयार हैं?",
        "Join thousands of farmers who trust our platform for their biosecurity needs.": "हजारों किसानों में शामिल हों जो अपनी जैव सुरक्षा आवश्यकताओं के लिए हमारे प्लेटफॉर्म पर भरोसा करते हैं।",
        "Start Your Free Account": "अपना मुफ्त खाता शुरू करें",
        
        # Login/Register
        "Login to Your Account": "अपने खाते में लॉगिन करें",
        "Email Address": "ईमेल पता",
        "Password": "पासवर्ड",
        "Don't have an account?": "खाता नहीं है?",
        "Register here": "यहाँ पंजीकरण करें",
        "Create New Account": "नया खाता बनाएं",
        "Full Name": "पूरा नाम",
        "Location": "स्थान",
        "City, State/Province, Country": "शहर, राज्य/प्रांत, देश",
        "Farm Details": "फार्म विवरण",
        "Describe your farm (size, type, specialties, etc.)": "अपने फार्म का वर्णन करें (आकार, प्रकार, विशेषताएं, आदि)",
        "Create Account": "खाता बनाएं",
        "Already have an account?": "पहले से खाता है?",
        "Login here": "यहाँ लॉगिन करें",
        
        # Dashboard
        "Farm Dashboard": "फार्म डैशबोर्ड",
        "Add New Animal": "नया पशु जोड़ें",
        "Total Animals": "कुल पशु",
        "Pigs": "सुअर",
        "Poultry": "मुर्गी",
        "Recent Vaccinations": "हाल की टीकाकरण",
        "Your Animals": "आपके पशु",
        "Animal ID": "पशु आईडी",
        "Type": "प्रकार",
        "Breed": "नस्ल",
        "Age (months)": "उम्र (महीने)",
        "Last Vaccination": "अंतिम टीकाकरण",
        "Actions": "कार्य",
        "Pig": "सुअर",
        "Not vaccinated": "टीका नहीं लगाया गया",
        "View": "देखें",
        "QR Code": "क्यूआर कोड",
        "No animals registered yet": "अभी तक कोई पशु पंजीकृत नहीं",
        "Start by adding your first animal to the system.": "सिस्टम में अपना पहला पशु जोड़कर शुरू करें।",
        "Add Your First Animal": "अपना पहला पशु जोड़ें",
        
        # Add Animal
        "e.g., PIG001, CHK001": "उदा., PIG001, CHK001",
        "Animal Type": "पशु प्रकार",
        "Select Type": "प्रकार चुनें",
        "e.g., Yorkshire, Leghorn": "उदा., यॉर्कशायर, लेगहॉर्न",
        "Age (in months)": "उम्र (महीनों में)",
        "Last Vaccination Date": "अंतिम टीकाकरण की तारीख",
        "Leave empty if never vaccinated": "यदि कभी टीका नहीं लगाया गया तो खाली छोड़ें",
        "Existing Diseases or Health Conditions": "मौजूदा बीमारियां या स्वास्थ्य स्थितियां",
        "List any known diseases or health conditions": "किसी भी ज्ञात बीमारी या स्वास्थ्य स्थिति की सूची बनाएं",
        "Leave empty if no known health issues": "यदि कोई ज्ञात स्वास्थ्य समस्या नहीं है तो खाली छोड़ें",
        "Add Animal & Generate QR Code": "पशु जोड़ें और क्यूआर कोड जेनरेट करें",
        "Back to Dashboard": "डैशबोर्ड पर वापस जाएं",
        
        # Analytics
        "Farm Analytics": "फार्म एनालिटिक्स",
        "Animal Types Distribution": "पशु प्रकार वितरण",
        "Age Distribution": "आयु वितरण",
        "Breed Distribution": "नस्ल वितरण",
        "Detailed Animal Records": "विस्तृत पशु रिकॉर्ड",
        "Health Status": "स्वास्थ्य स्थिति",
        "Added Date": "जोड़ने की तारीख",
        "days ago": "दिन पहले",
        "Has conditions": "स्थितियां हैं",
        "Healthy": "स्वस्थ",
        
        # Animal Details
        "Animal Details": "पशु विवरण",
        "Animal Information": "पशु जानकारी",
        "Age": "उम्र",
        "months": "महीने",
        "Added": "जोड़ा गया",
        "Health Information": "स्वास्थ्य जानकारी",
        "Health Conditions": "स्वास्थ्य स्थितियां",
        
        # QR Code
        "QR Code for": "के लिए क्यूआर कोड",
        "Print": "प्रिंट",
        "QR Code not available": "क्यूआर कोड उपलब्ध नहीं",
        "Owner": "मालिक",
        
        # Admin
        "Admin Dashboard": "एडमिन डैशबोर्ड",
        "Manage Users": "उपयोगकर्ता प्रबंधन",
        "Total Users": "कुल उपयोगकर्ता",
    }
    
    # Read the current Hindi translations file
    with open('translations/hi/LC_MESSAGES/messages.po', 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Add new translations
    for english, hindi in translations.items():
        # Look for msgid lines that match our English text
        pattern = f'msgid "{re.escape(english)}"\\nmsgstr ""'
        replacement = f'msgid "{english}"\\nmsgstr "{hindi}"'
        content = re.sub(pattern, replacement, content)
    
    # Write back the updated content
    with open('translations/hi/LC_MESSAGES/messages.po', 'w', encoding='utf-8') as f:
        f.write(content)
    
    print("✅ Hindi translations updated!")

if __name__ == '__main__':
    update_hindi_translations()
