# Replay Report: s8-5c0a8e4d

## Original User Goal
Compare 5 CNC/VMC training institutes in Bangalore.

## Planner DAG
Nodes:
- n:1: planner
- n:2: researcher [discover]
- n:3: browser [browse]
- n:4: distiller [distilled]
- n:5: critic [validated]
- n:6: formatter [out]
- n:7: critic

Edges:
- n:2 -> n:3
- n:2 -> n:4
- n:3 -> n:4
- n:4 -> n:5
- n:4 -> n:7
- n:5 -> n:6
- n:7 -> n:6

## Browser Path Chosen
- path: deterministic
- turn_count: 13

## Browser Actions Taken
- turn 1: [{"type": "navigate", "url": "https://www.bing.com"}]
- outcome 1: https://www.bing.com/
- turn 2: [{"type": "type", "selector": "input.search-input, input[type='search'], input[placeholder*='Search'], textarea[role='combobox'], textarea[name='q']", "value": "CNC/VMC training institutes in Bangalore"}, {"type": "key", "value": "Enter"}]
- outcome 2: https://www.bing.com/search?q=CNC%2FVMC+training+institutes+in+Bangalore&form=QBLH&sp=-1&lq=0&pq=&sc=10-0&qs=n&sk=&cvid=5B39FC37C30F494CB35CC3330BEDFB7E
- turn 3: [{"type": "wait", "note": "no filter applied"}]
- outcome 3: no configured filter matched
- turn 4: [{"type": "navigate", "url": "https://www.sulekha.com/cnc-programming-training/bangalore"}]
- outcome 4: https://www.sulekha.com/cnc-programming-training/bangalore
- turn 5: [{"type": "navigate", "url": "https://www.machiningtutor.com/blog/cnc-machining-training-bengaluru"}]
- outcome 5: https://www.machiningtutor.com/blog/cnc-machining-training-bengaluru
- turn 6: [{"type": "navigate", "url": "https://www.youtube.com/watch?v=Q7JSnrK5GM0"}]
- outcome 6: https://www.youtube.com/watch?v=Q7JSnrK5GM0
- turn 7: [{"type": "navigate", "url": "https://www.youtube.com/watch?v=jl0l9FcTPbs"}]
- outcome 7: https://www.youtube.com/watch?v=jl0l9FcTPbs
- turn 8: [{"type": "navigate", "url": "http://www.startautomation.in/cnc-machine-program-training-bangalore.html"}]
- outcome 8: http://www.startautomation.in/cnc-machine-program-training-bangalore.html
- turn 9: [{"type": "open_detail_page", "url": "https://www.sulekha.com/cnc-programming-training/bangalore"}]
- outcome 9: https://www.sulekha.com/cnc-programming-training/bangalore
- turn 10: [{"type": "open_detail_page", "url": "https://www.machiningtutor.com/blog/cnc-machining-training-bengaluru"}]
- outcome 10: https://www.machiningtutor.com/blog/cnc-machining-training-bengaluru
- turn 11: [{"type": "open_detail_page", "url": "https://www.youtube.com/watch?v=Q7JSnrK5GM0"}]
- outcome 11: https://www.youtube.com/watch?v=Q7JSnrK5GM0
- turn 12: [{"type": "open_detail_page", "url": "https://www.youtube.com/watch?v=jl0l9FcTPbs"}]
- outcome 12: https://www.youtube.com/watch?v=jl0l9FcTPbs
- turn 13: [{"type": "open_detail_page", "url": "http://www.startautomation.in/cnc-machine-program-training-bangalore.html"}]
- outcome 13: http://www.startautomation.in/cnc-machine-program-training-bangalore.html

## Screenshots Or Page-State Logs
- final_url: http://www.startautomation.in/cnc-machine-program-training-bangalore.html
- browser/browser_1781346139/deterministic/turn_02_search_results.png
- browser/browser_1781346139/deterministic/turn_02_state.txt
- browser/browser_1781346139/deterministic/turn_03_entry_level_filter.png
- browser/browser_1781346139/deterministic/turn_03_state.txt
- browser/browser_1781346139/deterministic/turn_09_detail.png
- browser/browser_1781346139/deterministic/turn_09_state.txt
- browser/browser_1781346139/deterministic/turn_10_detail.png
- browser/browser_1781346139/deterministic/turn_10_state.txt
- browser/browser_1781346139/deterministic/turn_11_detail.png
- browser/browser_1781346139/deterministic/turn_11_state.txt
- browser/browser_1781346139/deterministic/turn_12_detail.png
- browser/browser_1781346139/deterministic/turn_12_state.txt
- browser/browser_1781346139/deterministic/turn_13_detail.png
- browser/browser_1781346139/deterministic/turn_13_state.txt

## Extracted Data
```json
{
  "reasoning_type": "browser_trace_extraction",
  "self_check": "Items are copied from upstream browser evidence without invented values.",
  "items": [
    {
      "title": "CNC Programming Training in Bangalore",
      "primary_price": "",
      "rating": "",
      "url": "https://www.sulekha.com/cnc-programming-training/bangalore",
      "source_page": "https://www.bing.com",
      "description": "",
      "content_excerpt": "Bangalore\nHome Bangalore Designing Tools Training in Bangalore CNC Programming Training in Bangalore 80+ Listings\nCNC Programming Training in Bangalore\nVerified Institutes\nQualified Experts\nFree Guidance\nFor which of these do you require training?\nCNC Programming\nCatia V5 / Autodesk Alias\n3D Studio Max\nCREO\nSTAAD Pro\nCatia 3D\nGoogle Sketchup\nUnigraphics NX3/NX4/NX5\nHypermesh\nSCADA\nElectrical Control Panel Design\nSmartPlant Instrumentation\nComputational Fluid Dynamics (CFD)\nMX Road Design / Autodesk InfraWorks\nNavisworks\nMechatronics\nHoneywell DCS\nSolidworks\nStructural Engineering\nPLC Design\nAutodesk Revit\nVLSI Designing\nIndustrial Automation\nETABS\nComputer Aided Engineering (CAE)\nDCS Developer\nHMI\nSolid Edge\nTekla\nRCC detailing\nETAP\nBIM\nBuilding Information Modeling\nRevit MEP\nBuilding Information Modeling\nGet Started\nWhy Sulekha?\n19+\nYears of Expertise\n196000+\nHappy Users\n14000+\nVerified Service Providers\nFind Experts\nAbout\nListings\nNew\nAsk the expert\nReviews\nRecent Enquires\nHiring Guide\nFAQs\nArticles\nCNC Programming Training Services Nearby\nMalleshwaram\nBasavanagudi\nRajaji Nagar\nIndira Nagar\nBanashankari\nMathikere\nPeenya\nYelahanka\nBasaveshwara Nagar\nBanaswadi\nRajarajeshwari Nagar\nMarathahalli\nBTM Layout\nShivaji Nagar\nBommanahalli\nElectronic City\nKalyan Nagar\nYelahanka New Town\nGanga Nagar\nJayanagar\nKoramangala\nVijayanagar\nRT Nagar\nJP Nagar\nHSR Layout\nBest CNC Programming Training in Bangalore\nas on Jun 13, 2026\nFilter\nArun M Shetti\nBasaveshwara Nagar, Bangalore, 560079\n4.3/5\nBased on 360 Reviews\n08069874563\nDesigning Tools Training\n3D CAD Training\n3D Studio Max Online Training\n+45 more\nResponse Time:\nMore than 60 Mins\nSulekha score:\n6.9\n+3 more\n\nTechnosoft, situated in Basaveshwara Nagar, Bangalore, is a dynamic technology firm that provides innovative software solutions and consulting services to a global clientele. They specialize in custom software development, system integration, and technology strategy, helping businesses transform their operations and increase efficiency. With a commitment to excellence and customer satisfaction, Technosoft employs a team of highly skilled developers and consultants who bring a wealth of knowledge and expertise to every project. Their solutions are tailored to meet the unique needs of each client, ensuring optimal results and strategic advantage in their respective markets. Technosoft also offers ongoing support and maintenance, ensuring their software solutions continue to deliver value long after implementation.\n\nMode of coaching\nClassroom\nDemo Class Offered?\nYes\nCourse Fees\nTo get more details, please contact us by phone\nLandmark\nClose to Pavithra Paradise, Basaveshwara Nagar\nA User from Bangalore\n\n\"Excellent teaching ,very much benefit for working women.\"\n\nChandana from Bangalore\n\n\"Friendly teachers and great teaching.\"\n\nRead more\nChat\nEnquire Now\n3 Profile views\n3 Enquiries sent\nArena Animation (Koramangala)\nKoramangala, Bangalore, 560034\n08069832018\nDesigning Tools Training\nVFX Course\nAbaqus Training\n+54 more\nResponse Time:\nWithin 15 Mins\nSulekha score:\n4.5\n+1 more\n\nWith the legacy of training billions and a record of placing talents in world renowned studios, Arena Animation is your gateway to a stellar career. Our alumni shine in top studios globally, contributing to block buster hits in Bollywood and Hollywood. At Arena Animation we don’t just teach; we sculpt careers, turning dreams into dazzling realities. Step into the arena of success and be the next superstar in AVGC sector! COURSES OFFERED ARE: Graphic Design, UIUX Design, 2D Animation, 3D Animation, Video Editing, Web Designing, VFX & Gaming.\n\nChat\nEnquire Now\n5 Profile views\n1 Enquiry sent\nAttention!\nProperty Owners\nLooking to Buy/Sell or Rent Your Property? Advertise on Sulekha Properties\nAdvertise Now\nDeltaT MEP Technical Academy\nJayanagar, Bangalore, 560011\n4.9/5\nBased on 21 Reviews\n08069874129\nDesigning Tools Training\n3D CAD Training\n3D Studio Max Online Training\n+46 more\nResponse Time:\nMore than 60 Mins\nSulekha score:\n5.4\n+2 more\n\ndeltaT MEP Technical Academy in Jayanagar, Bangalore, focuses on Mechanical, Electrical, and Plumbing (MEP) training. Known for its practical-oriented curriculum and experienced faculty, deltaT offers students hands-on experience with real-world MEP systems. Their facilities are designed to simulate actual working conditions, providing an excellent learning experience.\n\nMode of coaching\nClassroom\nDemo Class Offered?\nYes\nCourse Fees\nFor any additional questions, please call\nLandmark\nNear Jayanagar 4th Block Bus Stand\nChat\nEnquire Now\n1 Profile view\n2 Enquiries sent\nVion Infotech\nSivanchetti Gardens, Bangalore, 560042\n4.0/5\nBased on 3 Reviews\nDesigning Tools Training\n3D Studio Max Online Training\nAbaqus Training\n+67 more\nResponse Time:\nWithin 15 Mins\nOpen 24 Hrs\n+2 more\n\nVion Infotech Pvt Ltd, located on MG Road in Bangalore, is a leading technology firm specializing in software development and IT consultancy. They provide customized solutions that include enterprise sof",
      "structured_data": {
        "brand": "Cnc",
        "specifications": {}
      },
      "price": "",
      "product_url": "https://www.sulekha.com/cnc-programming-training/bangalore",
      "snippet": "### deltaT MEP Technical Academy\n\nVerified Business\nBusiness Locality\nBusiness ratings\n\ndeltaT MEP Technical Academy in Jayanagar, Bangalore, focuses on Mechanical, Electrical, and Plumbing (MEP) training. Known for its practical-oriented curriculum and experienced faculty, deltaT offers students hands-on experience with real-world MEP systems. Their facilities are designed to simulate actual working conditions, providing an excellent learning experience.\n\ncall to business\nChat with WhatsApp\nEnquiries Sent\nVion Infotech in Sivanchetti Gardens, Bangalore - 560042\n\n### Vion Infotech\n\nVerified Bu"
    },
    {
      "title": "Best CNC Machining Training in Bengaluru (2026): Costs, Free Programs & Online Options",
      "primary_price": "",
      "rating": "",
      "url": "https://www.machiningtutor.com/blog/cnc-machining-training-bengaluru",
      "source_page": "https://www.bing.com",
      "description": "",
      "content_excerpt": "Home\nBlog\nCourses\nContact\nBlog\nCareer & Industry Insights\nBest CNC Machining Training in Bengaluru (2026): Costs, Free Programs & Online Options\nBest CNC Machining Training in Bengaluru (2026): Costs, Free Programs & Online Options\nTuesday, April 21, 2026\n\nBengaluru has one of the strongest technical training ecosystems in India. The city gives learners access to government training centres, industry-linked institutes, advanced manufacturing labs, and software-based pathways that support modern CNC work.\n\nThat also means there are several different ways to learn. Some options are best for beginners who want practical machine operation. Some are better for people who want programming depth. Some are built for longer institutional training. And some are designed for learners who want a flexible online path without commuting.\n\nIn this guide, we break down the best CNC machining training options in Bengaluru, including short-term government courses, a full certificate program, advanced part-programming training, lab-based CNC exposure, and the best online option for students who want structure and flexibility at the same time.\n\nQuick summary: Bengaluru has a strong CNC training mix, but each path serves a different learner. GTTC is strong for short practical CNC courses, NTTF is strong for a full one-year certificate route, CMTI is strong for advanced CNC part programming, RVITM offers useful CAM lab exposure, and Machining Tutor is the best online option for flexible learning.\n1. GTTC Bangalore – Best Short Practical CNC Skills Path\n\nGovernment Tool Room & Training Centre (GTTC), Bangalore, is one of the clearest public options for CNC training in the city. Its Bangalore pages currently list CNC Operator Turning and CNC Programmer for ITI/Diploma candidates with a duration of 260 hours. GTTC also lists short-term competency courses in CNC Programming and Operations for CNC Turning and CNC Milling with a 1-month duration.\n\nCNC Operator Turning: 260 hours\nCNC Programmer: 260 hours\nCNC Programming and Operations: 1 month\nFocus: CNC turning, CNC milling, and machine operation\nBest for: Beginners who want a direct public skills route\n\nThis is a strong choice for students who want a practical entry into CNC work through a government-backed training centre with a strong manufacturing focus.\n\nBest for: Students who want the most direct public CNC training path in Bengaluru.\n\n2. NTTF Bangalore – Best One-Year Certificate Route\n\nNTTF’s Certificate Program in Conventional and CNC Machinist, or CPCCM, is a deeper training route for students who want more than a short course. The current program page says the total duration is 1 year and combines institutional training with industrial training. The curriculum includes conventional machine work, inspection, maintenance, and CNC machine operation.\n\nProgram name: Certificate Program in Conventional and CNC Machinist (CPCCM)\nDuration: 1 year\nTraining mix: Institutional + industrial training\nSkills: Machine tools, CNC operation, maintenance, inspection, tool room practices\nBest for: Students who want a stronger long-form technical pathway\n\nNTTF is a smart option for learners who want structured technical training and a stronger foundation for machine shop work.\n\nBest for: Students who want a full one-year CNC and machining certificate in Bengaluru.\n\n3. CMTI Bengaluru – Best Advanced CNC Part Programming Training\n\nCentral Manufacturing Technology Institute, Bengaluru, offers advanced short-term training for people who already have some shop-floor familiarity and want more programming depth. Its current program listing shows “Part Programming of CNC Machines” as a 5-day non-residential training programme. The same listing states a fee of Rs. 19,500 plus GST per participant and says the course covers manual part programming for 2-axis lathe and 3-axis milling machines.\n\nProgram: Part Programming of CNC Machines\nDuration: 5 days\nFee: Rs. 19,500 plus GST\nFocus: Manual CNC programming, lathe, milling, and control systems\nBest for: Engineers, supervisors, and operators moving into programming\n\nThis is a strong choice for learners who want practical programming exposure in a highly technical environment.\n\nBest for: Students and professionals who want advanced CNC programming training in Bengaluru.\n\n4. RVITM CAM Lab – Best Lab-Based CNC Exposure\n\nRVITM’s Mechanical Engineering CAM lab gives students useful exposure to the software side of CNC. The current lab page says students learn the fundamentals of numerical control technology, programming of CNC machines in NC codes using CAM systems, operation of CNC lathe and milling machines, and programming and machining of complex engineering parts.\n\nFocus: CAM-based CNC programming\nSkills: NC codes, CNC lathe, CNC milling, complex part machining\nBest for: Mechanical engineering students who want hands-on lab exposure\n\nThis is a strong route for students who want to connect theory with practice inside a university environment.\n\nBest for: Stud",
      "structured_data": {
        "brand": "Best",
        "specifications": {}
      },
      "price": "",
      "product_url": "https://www.machiningtutor.com/blog/cnc-machining-training-bengaluru",
      "snippet": "Central Manufacturing Technology Institute, Bengaluru, offers advanced short-term training for people who already have some shop-floor familiarity and want more programming depth. Its current program listing shows “Part Programming of CNC Machines” as a 5-day non-residential training programme. The same listing states a fee of Rs. 19,500 plus GST per participant and says the course covers manual part programming for 2-axis lathe and 3-axis milling machines.\n\n Program: Part Programming of CNC Machines\n Duration: 5 days\n Fee: Rs. 19,500 plus GST\n Focus: Manual CNC programming, lathe, milling, an"
    },
    {
      "title": "Learn CNC VMC Programming in just 30 Days | Skill 30 Batch by RVM Bangalore - 100% Job Assistance",
      "primary_price": "",
      "rating": "",
      "url": "https://www.youtube.com/watch?v=Q7JSnrK5GM0",
      "source_page": "https://www.bing.com",
      "description": "Centre Location - RVM CAD Rajajinagar, Bangalore \nGoogle location - https://goo.gl/maps/w4rZmXkcFRNFGVdp7\n\nLearn CNC VMC from RVM CAD Bangalore in the new Skilled-30 Batch with 100% Placement (AutoCAD Advanced + CNC Operating, Setting, Manual Programming + SOFTWARE PROGRAMMING):\n\nCNC ಪ್ರೋಗ್ರಾಮಿಂಗ್ ಬ್ಯಾಚ್ ಪ್ರತಿ ತಿಂಗಳ 1 ನೇ ತಾರೀಖಿನಿಂದ ಪ್ರಾರಂಭವಾಗುತ್ತದೆ\nBatch starts 1st of every month.\n\nCall at 7722047855, 9999931777 for details and registration.\n\n\nRVM CAD South India Job Group - https://chat.whatsapp.com/LIGcgjPWNJoEuhnGcporDR\n\n\nCourse Fees - 14000/- (Autocad + CNC)  \n14000/- (VMC Propgramming)\n18000/- (VMC Programming + Autocad)  \nFood & Stay - 5000-6000 depending on PG\n8 Hours Per Day \nIncludes AutoCAD & NX CAM\n100% Placement Support \nNo other training centre in India has a Full Setup of CNC and VMC 5 Axis machines, and covering softwares as well. We will cover Mastercam for CNC and Delcam for VMC Programming along with practical training.\n\n#CNC #Training #Career\n\nRVM CAD has been placing students in various industries since more than 20 years. Having placed over 16000+ students, we are the pioneers of industry training and placements. \n\nRVM CAD is the only Industrial and Skill Training Centre which provides a 100% Job Assistance and a Full scale research Lab.\nMechanical Courses:\nAutocad\nUG/NX Cad\nSolidworks\nCreo\nCNC/VMC Programming (Delcam, Mastercam, UG Cam)\nInterior Design Courses:\nAutocad\nRevit\n3DS Max\nLumion\nStaad Pro (Civil)\nWe Provide 100% Job Assistance, The only training institute in North India with Industry contacts, having placed over 16K Students so far.\n\nOther Centre Locations:\nRVM CAD\n5R/5 NIT 5 Neelam Chowk Faridabad (Above MRF Tyres)\nPhone numbers - 9818047027, 9654702637, 9999931777, 0129-4039027\nInterior Design Academy:\n5E 12 BP NIT 5 Faridabad (Near Yamaha Showroom)\nPhone numbers - 9818047027, 9654702637, 9999931777, 0129-4039027.\n\nRVM CAD Gurgaon Near Old Bus Stand - 9315065113\nRVM CAD Okhla Near C Lal Chowk - 8799779670\n\nThis video is based on the following topics:\nCNC Training in bangalore\nSkilled-30 Batch  by RVM CAD in bangalore\nCNC Career in bangalore\nCNC Programming in bangalore\nLearn CNC Programming in bangalore\nLearn AutoCAD 2D in bangalore\nCNC Programming Training in bangalore\nLearn CNC in 30 days in bangalore\nLearn CNC Programming in bangalore\nHow to get a job after CNC Programming in bangalore\nCNC Programming Jobs in bangalore\nCNC Router Jobs in bangalore\nCNC सीखो in 30 DAYS in bangalore\nVMC Programming in bangalore\nDelcam Programming in bangalore\nMastercam programming\ncnc operator jobs in bangalore\nCNC Operating\nCNC Setting\nCNC Manual Programming",
      "content_excerpt": "IN\nSkip navigation\nSign in\n0:00 / 4:56\nLearn CNC VMC Programming in just 30 Days | Skill 30 Batch by RVM Bangalore - 100% Job Assistance\nRVM CAD\n225K subscribers\nJoin\nSubscribe\n284\nShare\nSave\nDownload\n17K views  2 years ago  RVM CAD\nCentre Location - RVM CAD Rajajinagar, Bangalore \nGoogle location - https://goo.gl/maps/w4rZmXkcFRNFGVdp7\n …\n...more\n\n82 Comments\nSort by\nAdd a comment...\n@raghukumar3921\n2 years ago\nIam from Bangalore..... I did search training center from one year but not got...... But Now iam very happy... I want learn VMC...\n7\nReply\n·\n1 reply\n@a2zvishalblog334\n2 years ago\nSir please AutoCAD mai job and Solidwork mai please btao ya aap ek video dalo\n1\nReply\n·\n1 reply\n@lakshminarayana.k2367\n2 years ago (edited)\nIM EX GT&TC  student do you teach mold design IN GT&TC\nReply\n·\n1 reply\n@kunalsarkar955\n2 years ago\nRight now sir i am in bangalore doing cnc operating in another company hear from monday to satday i want to learn CNC & VAC programming from here is it possible\nReply\n·\n1 reply\n@heartstickersantu5208\n2 years ago\nSir, I  have good knowledge of 2D programing ,setting and operating.Sir, I want to learn master cam vmc programing so tell me pl sir course duration and about fee structure. \nAnd also tell me sir its better online or offline.\nReply\n·\n1 reply\n@yashraj-qh7gs\n2 years ago\nGreat sar jee\nReply\n·\n1 reply\n@dgartstarashhomedecorillus9579\n2 years ago\nSir, I want to learn programming with CNC operator, I am 8th class pass, how to get basic idea by watching any videos, after that I can get admission in any training center to learn details, if you tell me, it would be beneficial, thanks.\nReply\n·\nReplies\n@niteshop4233\n2 years ago\nSir, I want to learn VMC programming or VMC operating. How much will it cost sir?\nReply\n@sonelal6720\n2 years ago\nSir farukhabad me training nahi chal rahi hai kya\nReply\n·\n1 reply\n@jayankpache9350\n2 years ago\nSar main ITI fitter se kara hu  hun mujhe kya karna chahie\nReply\n·\nReplies\n@prasadhinge2151\n2 years ago\nSir please help me Nashik se hu mera abhi ITI huaa hai tool and Die Maker me to mae apprenticeship karu ya tool designing CAD/CAM plz help me plz sir\n2\nReply\n·\n1 reply\n@aniketpawar2546\n2 years ago\nMuze special jyada training chahiye 3month ka kya process hai bolo\nReply\n·\n6 replies\n@sonelal6720\n2 years ago\nSir faridabad me training nahi hoti hai kya\nReply\n·\n1 reply\n@Raizen_TN\n2 years ago\nI am mechanical engineering graduate 2018 passed out currently working as general supervisor i need to learn and change my domain to programmer coz in gulf they giving good salary package   i am from tamil nadu is there hostel fqcilities available near by\nReply\n·\n2 replies\n@AftabAA\n2 years ago\nSir i want to join i am bba dropout 3rd year non technical background.\n\nWill it benefit me or not\nReply\n·\nReplies\n@maurya986\n2 years ago\nSir CNC VMC programming ka fee kitna hai aur kitne time lagega \nPlease sir bata do\nReply\n·\n1 reply\n@sureshchandramohanty1871\n2 years ago\nSir,\nI'm interested to learn vmc programing training , how much course fees\nReply\n@HazratAliAnsari-k9c\n11 months ago\n10th Ke base per CNC per nokir lagti hai\nReply\n@parimalsamanta3993\n2 years ago\nSir ap se Akbar mobile main batt korna tha placement ke bare main\nReply\n·\n4 replies\n@navneet23034\n2 years ago\nPlease can possible in Hindi class because im from uttar Pradesh this course available in hindi\nReply\n·\n1 reply\n \n \n \n \n26:30\nCNC VMC Programming में Career? A to Z Information | CNC VMC Field की पूरी जानकरी | RVM CAD\nRVM CAD\n123K views\n•\n1 year ago\n19:35\nCAD Design Job Interview - Pune | RVM CAD is now in Pune - Learn Advanced CAD & CNC VMC Programming\nRVM CAD\n7.6K views\n•\n1 year ago\n5:32\n4 AXIS CNC ROUTER WITH FOLDABLE WORKING BED AND ATTACHED 4 AXIS ROTARY\nSumaya cnc routers\n173 views\n•\n2 days ago\nNew\n7:38\nCNC Programming Interview | CNC VMC Programming at RVM CAD with 100% Job Assistance!\nRVM CAD\n290K views\n•\n2 years ago\n12:29\nCNC VMC PROGRAMMING सीखो in 30 DAYS | INDIA का सबसे बड़ा Training Centre | Skill-30 Batch by RVM CAD\nRVM CAD\n110K views\n•\n1 year ago\n7:33\nhow to learn cnc machine opreting  | cnc opretor trening | how to learn cnc | #ekcncstudy\nEK CNC Study\n1.2M views\n•\n2 years ago\n18:42\nVMC START करना तथा OPERATOR PANEL की सभी KEYS का FUNCTION सीखें |HOW TO START VMC IN HINDI V1 & V6\nCNC & PLC TRAINING BY KRISHNA AUTOMATION\n347K views\n•\n5 years ago\n37:32\nएक वीडियो देखकर CNC ऑपरेटर बनो | 2.5d Door cuting complete knowledge | Nitish Sharma\nEr. Nitish Sharma\n308K views\n•\n1 year ago\n26:34\nStar Infotech CNC Training Review (Student Placement fraud/scam Job + training Kolhapur Institute)\nHEETSON ITI\n46K views\n•\n1 year ago\n30:00\nG-Codes for VMC  milling machine || basic G-Codes  milling\nCNC VMC TECHNOLOGY (SAJWAN SIR)\n161K views\n•\n7 years ago\n28:34\nHow to take practical on CNC Machine | This is how Abhijit Sir takes practical at Star Infotech\nStar Infotech CNC\n1.8M views\n•\n3 years ago\nAuto-dubbed\n3:13:04\ncnc programming - complete cnc programming video in 3 hours - all cnc programming chaptervise 1 -8\nCNC CAD CAM ACADEM",
      "structured_data": {
        "brand": "Learn",
        "specifications": {}
      },
      "price": "",
      "product_url": "https://www.youtube.com/watch?v=Q7JSnrK5GM0",
      "snippet": "RVM CAD is the only Industrial and Skill Training Centre which provides a 100% Job Assistance and a Full scale research Lab.\nMechanical Courses:\nAutocad\nUG/NX Cad\nSolidworks\nCreo\nCNC/VMC Programming (Delcam, Mastercam, UG Cam)\nInterior Design Courses:\nAutocad\nRevit\n3DS Max\nLumion\nStaad Pro (Civil)\nWe Provide 100% Job Assistance, The only training institute in North India with Industry contacts, having placed over 16K Students so far.\n\nOther Centre Locations:\nRVM CAD\n5R/5 NIT 5 Neelam Chowk Faridabad (Above MRF Tyres)\nPhone numbers - 9818047027, 9654702637, 9999931777, 0129-4039027\nInterior Des"
    },
    {
      "title": "Biggest CAD CAM Training Centre in Bengaluru | RVM CAD Bangalore - Autocad, 3D CAD, CNC VMC Training",
      "primary_price": "",
      "rating": "",
      "url": "https://www.youtube.com/watch?v=jl0l9FcTPbs",
      "source_page": "https://www.bing.com",
      "description": "RVM CAD ಯೊಂದಿಗೆ ನಿಮ್ಮ ವೃತ್ತಿಯನ್ನು ಪರಿವರ್ತಿಸಿ\nRVM CAD ನಲ್ಲಿನ ಎಲ್ಲಾ ಕೋರ್ಸ್‌ಗಳು 100% ಉದ್ಯೋಗ ಖಾತರಿಯೊಂದಿಗೆ ಇವೆ\n\nFollow the RVM CAD channel on WhatsApp: https://whatsapp.com/channel/0029VaLkv1ZL7UVbVmfFQo00\n\nCareer Counseling Numbers - 7722047855, 9999931777\n\nRVM CAD Bengaluru Location - Rajajinagar. Phone number - 7722047855, 9999931777\nRVM CAD Belgaum - 7722047855, 9999931777\n\nRVM CAD Bangalore Placement Cell - 9686319343\n\nRVM CAD Bangalore Address: https://goo.gl/maps/Bbhtq3jM7wfYvPaG8\n\nRVM CAD South India Job Group - https://chat.whatsapp.com/LIGcgjPWNJoEuhnGcporDR\n\nThis video shows the setup of RVM CAD Bangalore - Biggest Training centre for CAD Design and CNC VMC Programming training in Bengaluru. Akshit sir will give a walkthrough of the labs, facilities, setup of CAD Design Lab, CNC VMC Lab, Industrial Automation and Robotics Lab. \n\nRVM CAD has been placing students in various industries since more than 20 years. Having placed over 16000+ students, we are the pioneers of industry training and placements. \n\nEngineers, ITI/Diploma students and even 12th passed students can learn CAD Design to have a successful career.\n\n\nYou can call Akshit Makhija Sir for counselling anytime between 9 am to 6 pm - 7722047855\n\n\n#CAD #Career #Mechanical #bangalore \n\nThis will help you understand the profile required to clear these jobs as well as prepare yourself to get the necessary skills. \n\nRVM CAD is the only Industrial and Skill Training Centre which provides a 100% Job Assistance and a Full scale research Lab.\nMechanical Courses:\nAutocad\nUG/NX Cad\nSolidworks\nCreo\nCNC/VMC Programming (Delcam, Mastercam, UG Cam)\nInterior Design Courses:\nAutocad\nRevit\n3DS Max\nLumion\nStaad Pro (Civil)\nWe Provide 100% Job Assistance, The only training institute in North India with Industry contacts, having placed over 16K Students so far.\n\n\nWe need to be aware how to select courses, how to get a JOB, how to prepare a good resume.\n\nFor any help, you can contact RVM CAD at 7722047855, 9999931777.\n\n\njob at Bangalore\njob Bangalore\ncareer in autocad designing bangalore\nlearn autocad for mechanical engineering in bengaluru\nfast job search\nautocad jobs bangalore\ncad design\nautocad bangalore\ncad design bangalore\nlearn autocad bangalore\nget job bangalore\nautocad job vacancy bangalore\nvacancy job alert\nhow to make a successful career\njobs in cad design \nmechanical design in bangalore\ninterior design bangalore\nmechanical design bangalore\ninterior design bangalore\nmechanical engineer job\nlearn solidworks for mechanical design\nfree online courses with certificates\nautocad job mechanical \ndiploma\ndiploma mechanical\ndiploma courses bangalore\ndiploma jobs bangalore",
      "content_excerpt": "IN\nSkip navigation\nSign in\n0:00 / 5:24\nIntroduction\nBiggest CAD CAM Training Centre in Bengaluru | RVM CAD Bangalore - Autocad, 3D CAD, CNC VMC Training\nRVM CAD\n225K subscribers\nJoin\nSubscribe\n57\nShare\nSave\nDownload\n3.4K views  2 years ago  BENGALURU\nRVM CAD ಯೊಂದಿಗೆ ನಿಮ್ಮ ವೃತ್ತಿಯನ್ನು ಪರಿವರ್ತಿಸಿ\nRVM CAD ನಲ್ಲಿನ ಎಲ್ಲಾ ಕೋರ್ಸ್‌ಗಳು 100% ಉದ್ಯೋಗ ಖಾತರಿಯೊಂದಿಗೆ ಇವೆ\n …\n...more\n\n13 Comments\nSort by\nAdd a comment...\n@OmPatil-nc4dp\n2 years ago\n12th pcm not eligibal this course\nReply\n·\n1 reply\n@सिंहसहब-ज\n2 years ago\nMai gradution ka student hu kya proggming sikh kar job pa sakta hu ya muche diploma karna hoga\nReply\n·\n1 reply\n@faisal5179\n6 months ago\nSir please kindly share me how do I apply for this training program\nReply\n@heartstickersantu5208\n2 years ago\nHello sir, I want to training in Auto cad and master cam..... \nSir plz tell me about course duration .\nReply\n@i_tapas_21\n2 years ago\nIn Which language is taught here,eng or Hindi?\n2\nReply\n·\n2 replies\n@Defence360War\n9 months ago\nSir nx fee\nReply\n@shrikantbadiger5289\n2 years ago\nSir please explain in kannada language\nReply\n·\n2 replies\nTop is selected, so you'll see featured comments\n23:48\nTrying Most Advanced Dosa Place in Banglore\nAayush Sapra Daily\n223K views\n•\n20 hours ago\nNew\n12:46\nVLSI vs Embedded vs IT | Hardware vs Software |  The brutal truth ⁉️\nSanchit Kulkarni\n168K views\n•\n1 year ago\n14:57\nIs Mechanical Engineering a Good Option in 2025? Mechanical Branch लेनी चाहिए? RVM CAD\nRVM CAD\n436K views\n•\n1 year ago\n2:18:03\nPad Man (2018) 4K Full Hindi Movie | Akshay Kumar's Most Inspiring Film ❤️Radhika Apte, Sonam Kapoor\n2000s Ki Filmein\n1.7M views\n•\n4 days ago\nNew\n36:42\nAutoCAD Live Training Session | Practical Drawing & Design Tutorial |\nSTUDENT'S CAD HUB\n12 views\n•\n17 hours ago\nNew\n14:53\nOur FIRST SEAPLANE ride in Canada 😍\nWanderers Live\n146K views\n•\n4 hours ago\nNew\n8:36\nSamay Raina, Ranveer Allahbadia & Sunil Pal In An EPIC News Debate 👀🤣 | TGIKS | Netflix India\nNetflix India\n623K views\n•\n1 day ago\nNew\n2:31\nCADD Centre Gurugram Sector 14 | Autodesk Authorised Training Centre | AutoCAD Training Institute\nCADD CENTRE GURUGRAM\n27 views\n•\n11 days ago\n17:57\nThree Indians killed by the US; how long will the Prime Minister remain silent?\nRavish Kumar Official\n853K views\n•\n22 hours ago\nNew\n15:28\nFlat Vs Plot: The Better Real Estate Investment!\nZero1 by Zerodha\n50K views\n•\n5 hours ago\nNew\n30:55\nTier 3 to Off Campus Google & Microsoft | How did this student crack both Internships?\nApna College\n904K views\n•\n2 years ago\n6:25\nNew RVM CAD Launched! Biggest Skill Development Centre with 100% Job Assistance 😁\nRVM CAD\n12K views\n•\n2 years ago\n23:29\n80,000 People VANISHED in One Night | Mystery of Kuldhara | Dhruv Rathee\nDhruv Rathee\n8.7M views\n•\n5 days ago\nNew\n8:55\nWatch Finland FM's Reaction As S Jaishankar Exposes America's Doublespeak\nNDTV Profit\n152K views\n•\n19 hours ago\nNew\n8:56\nहजारों नौकरियां खत्म! IT Sector में Jobs पर किसका कहर? TCS Chairman ने किया बड़ा खुलासा|Kharcha Paani\nThe Lallantop\n170K views\n•\n2 days ago\nNew\n2:48:18\nNO ENTRY Full Movie 4K | Salman Khan | Anil Kapoor | Fardeen Khan | Comedy Film | Comedy Blockbuster\n2000s Ki Filmein\n450K views\n•\n1 day ago\nNew\n48:11\nShekhar Tonite Ep-5 | Ft. Manoj Bajpayee | Shekhar Suman | Full Episode\nShekhar Suman\n421K views\n•\n20 hours ago\nNew\n10:01\nVirtual Reality (VR) Public Speaking Practice Stage: Audience of 16\nVirtual Reality Public Speaking\n223K views\n•\n2 years ago\n360°\n97 lessons\nAll CNC Programming Videos With Practical | A to Z In Hindi by GOPAL SIR\nCNC & PLC TRAINING BY KRISHNA AUTOMATION\n•\nCourse\nView full course\n11:12\nFTC AIRPORT AUTHORITY OF INDIA FULL EMERGENCY DRILL || FIRE TRAINING CENTRE DELHI 2021\nAbhi Ke Vlogs\n8.1K views\n•\n5 years ago\n \n \n \n ",
      "structured_data": {
        "brand": "Biggest",
        "specifications": {}
      },
      "price": "",
      "product_url": "https://www.youtube.com/watch?v=jl0l9FcTPbs",
      "snippet": "#CAD #Career #Mechanical #bangalore \n\nThis will help you understand the profile required to clear these jobs as well as prepare yourself to get the necessary skills. \n\nRVM CAD is the only Industrial and Skill Training Centre which provides a 100% Job Assistance and a Full scale research Lab.\nMechanical Courses:\nAutocad\nUG/NX Cad\nSolidworks\nCreo\nCNC/VMC Programming (Delcam, Mastercam, UG Cam)\nInterior Design Courses:\nAutocad\nRevit\n3DS Max\nLumion\nStaad Pro (Civil)\nWe Provide 100% Job Assistance, The only training institute in North India with Industry contacts, having placed over 16K Students so"
    },
    {
      "title": "CNC Machine Program Training Courses",
      "primary_price": "",
      "rating": "",
      "url": "http://www.startautomation.in/cnc-machine-program-training-bangalore.html",
      "source_page": "https://www.bing.com",
      "description": "",
      "content_excerpt": "INTERNSHIP\n \nOUR BRANCHES\n \nINTERNATIONAL CANDIDATE ZONE\nABOUT US\nOur Profile\n \nGALLERY\nState of art Lab\n \nCAREER\nPlacement\n \nTRAINING COURSES\nHands-on Training\n \nINTERNSHIP\nIn-plant Training\n \nCONTACT US\nGet Assistance\n         \nHome Courses CNC Machine Program Training Courses\nCNC Machine Program Training Courses\nINSTRUCTOR(S)\nCorporate Trainer\nBATCHES PER DAY\n4\nTIMINGS (NT)\n2 Hours (Normal Track)\nTIMINGS (FT)\n3 Hours (Fast Track)\nBATCH STARTS\nEvery Month\nMODE OF TRAINING\nReal Time Industrial Projects at Factory\nWHY CHOOSE TECHNOLOGICS ?\nHands-on Training at India's Best STATE OF ART LAB\nTraining Highlights & Benifits @ TECHNOLOGICS\nFind more About TECHNOLOGICS\nOur Training Specialization\nCOURSE#\tTRAINING COURSE\tLEVEL\nADCNC\t\nAdvance Training in CNC Machine Program\n\tBasic\nTRAINING OVERVIEW\nfrequently asked questions ( FAQ )\nCNC Machine Program Training Contents\nStudents Reviews\nTraining video Feedbacks\nCANDIDATES SATISFIED\n94%\nGraduated Students\nPLACEMENT TRACK\n78%\ngot JOB\nCOMPANIES VISITED\n362\nCompanies\nSTUDENTS TRAINED\n940\nin year 2017\nAPPLY FOR TRAINING\nJoin us whenever you feel it’s time!\nINTERNATIONAL CANDIDATE ZONE\nInternational Student's life at the glance.\nREQUEST FOR DEMO\nGet a real time Industrial Exposure\nCAMPUS RECRUITMENT\nStudents Successful Career\nREQUEST FOR INTERNSHIP\nStudent's life at the glance. Take a tour.\nWhat Candidates say About Us !!\n\nI joined PGDAC course in Technologics and along with getting real time training in from Basic Electronics, Electricals & Instrumentation to In-depth INDUSTRIAL PLC SCADA DCS Automation & Process Automation. I also got placed in core industry with the help of Placement team.\n\n  Nishanth\n\nGreat place to learn and explore in Industrial Automation field. I joined in Technologics and learnt a lot on plc programming, scada, dcs, MCC control panel that is useful for my career enhancement.\n\n  Rayapati Sai Kumar\n\nI got placed in one the best CORE industry company before finishing my training. Later I attended classes on weekend to finish my module. Excellent Technical & Placement staff with high quality LAB with advanced industrial automation and robotics training equipped with all PLC ,SCADA, DCS , HMI, VFD, Control panel wiring & designing etc.\n\n  Yathish\n\nThe experience of training in Technologics Global Pvt. Ltd was great. The training provided was ready for industry and it helped me a lot in the work in Doha Qatar in the field of IBMS. I would recommend Technologics for Engineering graduates & diploma students or any candidates who would like to work in Core industry like PLC, Scada, BMS and Industrial Automation etc.\n\n  Clevete D'souza\n\nI completed my internship in TECHNOLOGICS and the experience was very good. I got hands-on practical knowledge of embedded systems and Industrial Automation.\n\n  Nagananda Aithal\n\nI was searching for Job in Core Industry and i found Technologics Global Pvt Ltd and i choose to undergo the PG Diploma in Industrial Automation Training. I got Hands-on Training in PLC SCADA DCS VFD and control panel wiring and also helped in getting into small scale Automation company.\n\n  Sandeep\nand many MORE...\nUSEFUL LINKS\nPLC SCADA DCS TRAINING\nEMBEDDED SYSTEMS\nBUILDING AUTOMATION- IBMS\nETAP (ELECTRICAL SYSTEM)\nELECTRICAL CAD DESIGN\nARTIFICIAL INTELLIGENCE\nMACHINE LEARNING\nLABVIEW TECHNOLOGY\nINTERNET OF THINGS (IOT)\nFINAL YEAR ACADEMIC PROJECTS\nCAD CAM CAE TRAINING\nCONTACT US\nTECHNOLOGICS GLOBAL PVT LTD.\nHEAD OFFICE\nBeneka Complex\nSirur Park Road, Jai Bhima Nagar, Sheshadripuram\nMalleshwaram, Bangalore, Karnataka, IN\n560003 India\n100 METERS FROM - SAMPIGE METRO STATION\n40 METERS FROM - MANTRI MALL\nTEL: +91 8151888188\nMOB: +91 9738171920\nTECHNOLOGICS AFFILIATED PARTNER\nCONNECT US SOCIAL\n \n \n \n \n\n© 2014 TECHNOLOGICS GLOBAL PVT. LTD ALL RIGHTS RESERVED.   POWERED BY WWW.TECHNOLOGICS.IN",
      "structured_data": {
        "brand": "Cnc",
        "specifications": {}
      },
      "price": "",
      "product_url": "http://www.startautomation.in/cnc-machine-program-training-bangalore.html",
      "snippet": "# Useful links\n\n  + PLC SCADA DCS Training\n  + Embedded systems\n  + Building Automation- iBMS\n  + ETAP (Electrical System)\n  + Electrical CAD Design\n  + Artificial Intelligence\n  + Machine Learning\n  + LabVIEW Technology\n  + Internet of Things (IoT)\n  + Final Year Academic Projects\n  + CAD CAM CAE Training\n\n # Contact Us\n\n  ## TECHNOLOGICS GLOBAL PVT LTD.\n\n  Head Office \n\n  Beneka Complex  Sirur Park Road, Jai Bhima Nagar, Sheshadripuram  Malleshwaram, Bangalore, Karnataka, IN 560003 India 100 Meters from - SAMPIGE Metro station 40 Meters from - MANTRI MALL\n\n  Tel: +91 8151888188 Mob: +91 9738"
    }
  ],
  "fields": {
    "source": "Browser planner fallback",
    "goal": "Use visible browser automation to satisfy the user request: Compare 5 CNC/VMC training institutes in Bangalore.. Search, open relevant pages, and extract requested records with source URLs."
  },
  "browser_path": "deterministic",
  "browser_turns": 13,
  "action_count": 13,
  "notes": "Structured browser records were parsed directly from Browser output."
}
```

## Final Comparison Table
| title | url | product_url | snippet |
| --- | --- | --- | --- |
| CNC Programming Training in Bangalore | https://www.sulekha.com/cnc-programming-training/bangalore | https://www.sulekha.com/cnc-programming-training/bangalore | ### deltaT MEP Technical Academy Verified Business Business Locality Business ratings deltaT MEP Technical Academy in Jayanagar, Bangalore, focuses on Mechanical, Electrical, and Plumbing (MEP) training. Known for its practical-oriented curriculum and experienced faculty, deltaT offers students hands-on experience with real-world MEP systems. Their facilities are designed to simulate actual working conditions, providing an excellent learning experience. call to business Chat with WhatsApp Enquiries Sent Vion Infotech in Sivanchetti Gardens, Bangalore - 560042 ### Vion Infotech Verified Bu |
| Best CNC Machining Training in Bengaluru (2026): Costs, Free Programs & Online Options | https://www.machiningtutor.com/blog/cnc-machining-training-bengaluru | https://www.machiningtutor.com/blog/cnc-machining-training-bengaluru | Central Manufacturing Technology Institute, Bengaluru, offers advanced short-term training for people who already have some shop-floor familiarity and want more programming depth. Its current program listing shows “Part Programming of CNC Machines” as a 5-day non-residential training programme. The same listing states a fee of Rs. 19,500 plus GST per participant and says the course covers manual part programming for 2-axis lathe and 3-axis milling machines. Program: Part Programming of CNC Machines Duration: 5 days Fee: Rs. 19,500 plus GST Focus: Manual CNC programming, lathe, milling, an |
| Learn CNC VMC Programming in just 30 Days \| Skill 30 Batch by RVM Bangalore - 100% Job Assistance | https://www.youtube.com/watch?v=Q7JSnrK5GM0 | https://www.youtube.com/watch?v=Q7JSnrK5GM0 | RVM CAD is the only Industrial and Skill Training Centre which provides a 100% Job Assistance and a Full scale research Lab. Mechanical Courses: Autocad UG/NX Cad Solidworks Creo CNC/VMC Programming (Delcam, Mastercam, UG Cam) Interior Design Courses: Autocad Revit 3DS Max Lumion Staad Pro (Civil) We Provide 100% Job Assistance, The only training institute in North India with Industry contacts, having placed over 16K Students so far. Other Centre Locations: RVM CAD 5R/5 NIT 5 Neelam Chowk Faridabad (Above MRF Tyres) Phone numbers - 9818047027, 9654702637, 9999931777, 0129-4039027 Interior Des |
| Biggest CAD CAM Training Centre in Bengaluru \| RVM CAD Bangalore - Autocad, 3D CAD, CNC VMC Training | https://www.youtube.com/watch?v=jl0l9FcTPbs | https://www.youtube.com/watch?v=jl0l9FcTPbs | #CAD #Career #Mechanical #bangalore This will help you understand the profile required to clear these jobs as well as prepare yourself to get the necessary skills. RVM CAD is the only Industrial and Skill Training Centre which provides a 100% Job Assistance and a Full scale research Lab. Mechanical Courses: Autocad UG/NX Cad Solidworks Creo CNC/VMC Programming (Delcam, Mastercam, UG Cam) Interior Design Courses: Autocad Revit 3DS Max Lumion Staad Pro (Civil) We Provide 100% Job Assistance, The only training institute in North India with Industry contacts, having placed over 16K Students so |
| CNC Machine Program Training Courses | http://www.startautomation.in/cnc-machine-program-training-bangalore.html | http://www.startautomation.in/cnc-machine-program-training-bangalore.html | # Useful links + PLC SCADA DCS Training + Embedded systems + Building Automation- iBMS + ETAP (Electrical System) + Electrical CAD Design + Artificial Intelligence + Machine Learning + LabVIEW Technology + Internet of Things (IoT) + Final Year Academic Projects + CAD CAM CAE Training # Contact Us ## TECHNOLOGICS GLOBAL PVT LTD. Head Office Beneka Complex Sirur Park Road, Jai Bhima Nagar, Sheshadripuram Malleshwaram, Bangalore, Karnataka, IN 560003 India 100 Meters from - SAMPIGE Metro station 40 Meters from - MANTRI MALL Tel: +91 8151888188 Mob: +91 9738 |

Replay summary: path `deterministic`, 13 browser turns, 13 recorded actions.

Validation: pass — found 5 structured item(s).

## Turn Count And Cost Summary
- nodes_executed: 7
- browser_turns: 13
```json
{
  "planner": [
    {
      "agent": "planner",
      "provider": "cerebras",
      "calls": 1,
      "in_tok": 0,
      "out_tok": 0,
      "total_latency_ms": 380,
      "total_retries": 0,
      "ok": 0,
      "errors": 1,
      "dollars": 0.0
    },
    {
      "agent": "planner",
      "provider": "gemini",
      "calls": 1,
      "in_tok": 0,
      "out_tok": 0,
      "total_latency_ms": 438,
      "total_retries": 0,
      "ok": 0,
      "errors": 1,
      "dollars": 0.0
    },
    {
      "agent": "planner",
      "provider": "github",
      "calls": 1,
      "in_tok": 0,
      "out_tok": 0,
      "total_latency_ms": 1198,
      "total_retries": 0,
      "ok": 0,
      "errors": 1,
      "dollars": 0.0
    },
    {
      "agent": "planner",
      "provider": "nvidia",
      "calls": 1,
      "in_tok": 0,
      "out_tok": 0,
      "total_latency_ms": 180163,
      "total_retries": 0,
      "ok": 0,
      "errors": 1,
      "dollars": 0.0
    }
  ],
  "researcher": [
    {
      "agent": "researcher",
      "provider": "cerebras",
      "calls": 1,
      "in_tok": 0,
      "out_tok": 0,
      "total_latency_ms": 372,
      "total_retries": 0,
      "ok": 0,
      "errors": 1,
      "dollars": 0.0
    },
    {
      "agent": "researcher",
      "provider": "gemini",
      "calls": 1,
      "in_tok": 0,
      "out_tok": 0,
      "total_latency_ms": 404,
      "total_retries": 0,
      "ok": 0,
      "errors": 1,
      "dollars": 0.0
    },
    {
      "agent": "researcher",
      "provider": "github",
      "calls": 1,
      "in_tok": 0,
      "out_tok": 0,
      "total_latency_ms": 1234,
      "total_retries": 0,
      "ok": 0,
      "errors": 1,
      "dollars": 0.0
    }
  ]
}
```

## Architecture Note
The run uses `flow.Executor` to build a DAG at runtime: Planner routes the task, Browser chooses the cheapest working layer in its extract -> deterministic -> a11y -> vision cascade, Distiller normalizes product fields, Critic validates them, and Formatter renders the final comparison.