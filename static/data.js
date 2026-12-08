window.ONCO_DATA = {
  "cancer_types": [
    {
      "id": "lung",
      "name": "Lung Cancer (NSCLC & SCLC)",
      "category": "Carcinoma",
      "system": "Respiratory",
      "icon": "lungs",
      "prevalence_rank": 1,
      "summary": "Uncontrolled growth of abnormal cells in the bronchial epithelium or lung parenchyma, divided broadly into Non-Small Cell (85%) and Small Cell (15%) lung cancer.",
      "how_it_comes": [
        {
          "step": "1. Carcinogen Exposure & Chronic Irritation",
          "detail": "Inhaled carcinogens\u2014primarily tobacco smoke (70+ carcinogens like benzopyrene and nitrosamines), radon gas, asbestos, or fine PM2.5 pollution\u2014damage airway epithelial cells."
        },
        {
          "step": "2. DNA Adducts & Driver Mutations",
          "detail": "Repeated DNA damage outpaces repair mechanisms, causing mutations in tumor suppressors (TP53, RB1) and oncogenes (KRAS, EGFR, ALK rearrangements)."
        },
        {
          "step": "3. Dysplasia to Carcinoma In Situ",
          "detail": "Normal ciliated bronchial lining undergoes squamous metaplasia and progressive dysplasia before breaking through the basement membrane."
        },
        {
          "step": "4. Angiogenesis & Invasion",
          "detail": "Malignant clones stimulate new blood vessel growth (VEGF) and invade lymphatics or bloodstream, metastasizing to brain, bone, liver, or adrenal glands."
        }
      ],
      "common_causes": [
        "Cigarette smoking & secondhand smoke (accounts for ~80-85% of cases)",
        "Indoor radon gas accumulation (leading cause in non-smokers)",
        "Occupational exposures: asbestos, arsenic, chromium, nickel, diesel exhaust",
        "Long-term ambient air pollution (PM2.5) and prior chest radiation",
        "Inherited susceptibility & EGFR germline variants in non-smokers"
      ],
      "symptoms": [
        "Persistent or worsening cough (>3 weeks)",
        "Coughing up blood (hemoptysis) or rust-colored sputum",
        "Shortness of breath, wheezing, or recurrent pneumonia/bronchitis",
        "Unexplained weight loss, chest pain, or hoarseness"
      ],
      "screening": "Annual Low-Dose CT (LDCT) for adults aged 50-80 with a >=20 pack-year smoking history who currently smoke or quit within 15 years.",
      "biomarkers": [
        "EGFR",
        "ALK",
        "ROS1",
        "KRAS G12C",
        "BRAF V600E",
        "PD-L1 expression"
      ],
      "treatments": {
        "localized": [
          "Surgical resection (Lobectomy, segmentectomy, or wedge resection via VATS/robotic surgery)",
          "Stereotactic Body Radiation Therapy (SBRT) for medically inoperable early-stage tumors",
          "Adjuvant chemotherapy or targeted therapy (e.g., Osimertinib for EGFR+)"
        ],
        "locally_advanced": [
          "Concurrent chemoradiation followed by consolidation immunotherapy (Durvalumab)",
          "Neoadjuvant chemo-immunotherapy prior to surgical resection"
        ],
        "metastatic": [
          "Targeted oral tyrosine kinase inhibitors (TKIs) if actionable driver mutation (EGFR, ALK, ROS1, RET) is found",
          "Immune checkpoint inhibitors (Pembrolizumab, Nivolumab) alone or with platinum-doublet chemotherapy",
          "Palliative radiation for bone/brain metastases and pulmonary symptom relief"
        ]
      }
    },
    {
      "id": "breast",
      "name": "Breast Cancer",
      "category": "Carcinoma",
      "system": "Reproductive / Endocrine",
      "icon": "ribbon",
      "prevalence_rank": 2,
      "summary": "Malignancy originating predominantly in the milk ducts (invasive ductal carcinoma, ~75-80%) or milk-producing lobules (invasive lobular carcinoma, ~10-15%).",
      "how_it_comes": [
        {
          "step": "1. Hormonal & Proliferative Stimulation",
          "detail": "Cumulative lifetime exposure to endogenous estrogen and progesterone drives repeated epithelial cell division in terminal ductal lobular units."
        },
        {
          "step": "2. Genetic & Repair Defects",
          "detail": "Somatic mutations (PIK3CA, TP53) or inherited DNA repair defects (BRCA1, BRCA2, PALB2) impair homologous recombination repair of double-strand DNA breaks."
        },
        {
          "step": "3. Atypical Hyperplasia to DCIS/LCIS",
          "detail": "Cells proliferate abnormally within ducts (Ductal Carcinoma In Situ) without yet breaching the myoepithelial basement membrane."
        },
        {
          "step": "4. Stromal Invasion & Nodal Spread",
          "detail": "Invasive cells cross into breast stroma and drain via axillary lymph nodes, stratified clinically by ER, PR, and HER2 receptor status."
        }
      ],
      "common_causes": [
        "Age & cumulative estrogen exposure (early menarche, late menopause, nulliparity)",
        "Inherited mutations in BRCA1, BRCA2, PALB2, CHEK2, or ATM (~5-10% of cases)",
        "Post-menopausal obesity (adipose tissue converts androgens to estrogen via aromatase)",
        "Alcohol consumption and physical inactivity",
        "Dense breast tissue and prior thoracic radiation therapy"
      ],
      "symptoms": [
        "New, firm, often painless lump in the breast or underarm (axilla)",
        "Skin dimpling ('peau d'orange'), redness, or thickening",
        "Nipple inversion, scaling, or unilateral bloody/clear discharge",
        "Noticeable change in breast size, contour, or asymmetry"
      ],
      "screening": "Biennial (or annual) screening mammography starting at age 40 (earlier with MRI for high-risk BRCA/family history carriers).",
      "biomarkers": [
        "Estrogen Receptor (ER)",
        "Progesterone Receptor (PR)",
        "HER2/neu",
        "BRCA1/2",
        "Ki-67",
        "Oncotype DX"
      ],
      "treatments": {
        "localized": [
          "Breast-conserving surgery (Lumpectomy) + whole-breast radiation OR Mastectomy",
          "Sentinel lymph node biopsy for axillary staging",
          "Adjuvant Endocrine Therapy (Tamoxifen or Aromatase Inhibitors) for 5-10 years if ER/PR+"
        ],
        "locally_advanced": [
          "Neoadjuvant chemotherapy +/- HER2-targeted therapy (Trastuzumab + Pertuzumab) or immunotherapy (for TNBC) to shrink tumor before surgery",
          "Post-mastectomy or regional nodal radiation therapy",
          "CDK4/6 inhibitors (Abemaciclib/Ribociclib) or PARP inhibitors (Olaparib for BRCA+) in high-risk adjuvant settings"
        ],
        "metastatic": [
          "ER+/HER2-: Endocrine therapy + CDK4/6 inhibitor; PIK3CA/AKT inhibitors upon progression",
          "HER2+: Antibody-drug conjugates (Trastuzumab deruxtecan / T-DXd) and dual HER2 blockade",
          "Triple-Negative (TNBC): Immunotherapy (Pembrolizumab if PD-L1+) or Sacituzumab govitecan"
        ]
      }
    },
    {
      "id": "colorectal",
      "name": "Colorectal Cancer",
      "category": "Carcinoma",
      "system": "Gastrointestinal",
      "icon": "colon",
      "prevalence_rank": 3,
      "summary": "Adenocarcinoma arising from the glandular epithelial lining of the colon or rectum, typically developing slowly over 10-15 years from precancerous polyps.",
      "how_it_comes": [
        {
          "step": "1. Adenoma-Carcinoma Sequence",
          "detail": "Most cases begin with loss of the APC tumor suppressor gene in colonic crypt stem cells, creating small benign adenomatous polyps."
        },
        {
          "step": "2. Stepwise Oncogenic Hits",
          "detail": "Polyps enlarge as activating KRAS mutations and loss of SMAD4/18q occur; alternatively, DNA mismatch repair defects (Lynch syndrome / MLH1 hypermethylation) cause microsatellite instability (MSI-H)."
        },
        {
          "step": "3. TP53 Loss & High-Grade Dysplasia",
          "detail": "Inactivation of TP53 allows malignant cells to evade apoptosis and invade through the muscularis mucosae into the submucosa."
        },
        {
          "step": "4. Portal & Lymphatic Spread",
          "detail": "Tumors bleed occultly into stool, may obstruct the bowel lumen, and spread to mesenteric lymph nodes and the liver via portal circulation."
        }
      ],
      "common_causes": [
        "Diets high in red and processed meats (heme iron, nitrosamines) and low in dietary fiber",
        "Obesity, sedentary lifestyle, insulin resistance, and type 2 diabetes",
        "Heavy alcohol use and long-term smoking",
        "Chronic inflammatory bowel disease (Ulcerative Colitis, Crohn's colitis)",
        "Hereditary syndromes: Lynch syndrome (HNPCC) and Familial Adenomatous Polyposis (FAP)"
      ],
      "symptoms": [
        "Persistent change in bowel habits (diarrhea, constipation, narrow stools)",
        "Bright red rectal bleeding or dark/tarry stools",
        "Unexplained iron-deficiency anemia and chronic fatigue",
        "Persistent abdominal cramping, bloating, or feeling of incomplete evacuation"
      ],
      "screening": "Average-risk adults aged 45-75: Colonoscopy every 10 years, annual FIT stool test, or multi-target stool DNA every 3 years.",
      "biomarkers": [
        "MSI-H / dMMR",
        "KRAS / NRAS",
        "BRAF V600E",
        "HER2",
        "CEA (monitoring)",
        "ctDNA"
      ],
      "treatments": {
        "localized": [
          "Endoscopic polypectomy / mucosal resection for very early T1 polyps",
          "Colectomy or low anterior resection with regional lymphadenectomy",
          "Adjuvant FOLFOX/CAPEOX chemotherapy for Stage III or high-risk Stage II disease"
        ],
        "locally_advanced": [
          "Rectal cancer: Total Neoadjuvant Therapy (chemoradiation + systemic chemo) before surgery; immunotherapy alone if dMMR/MSI-H",
          "Colon cancer: Surgical resection + adjuvant oxaliplatin-based doublet chemotherapy"
        ],
        "metastatic": [
          "Systemic chemotherapy (FOLFOX, FOLFIRI, FOLFOXIRI) paired with anti-VEGF (Bevacizumab) or anti-EGFR (Cetuximab if RAS/BRAF wild-type)",
          "Immune checkpoint inhibitors (Pembrolizumab/Nivolumab) as first-line for MSI-H/dMMR tumors",
          "Surgical metastasectomy or ablation for oligometastatic liver/lung lesions"
        ]
      }
    },
    {
      "id": "prostate",
      "name": "Prostate Cancer",
      "category": "Carcinoma",
      "system": "Genitourinary",
      "icon": "shield",
      "prevalence_rank": 4,
      "summary": "Adenocarcinoma of the prostate gland's peripheral zone, heavily driven by androgen receptor signaling and strongly correlated with advancing age.",
      "how_it_comes": [
        {
          "step": "1. Chronic Inflammation & Atrophy",
          "detail": "Age-related hormonal shifts, oxidative stress, and proliferative inflammatory atrophy damage prostatic luminal epithelium."
        },
        {
          "step": "2. PIN & Androgen-Driven Growth",
          "detail": "Prostatic Intraepithelial Neoplasia (PIN) develops, often with TMPRSS2-ERG gene fusions activated by testosterone and dihydrotestosterone (DHT)."
        },
        {
          "step": "3. Loss of PTEN & Basal Layer",
          "detail": "Malignant glands lose their outer basal cell layer and frequently lose PTEN, accelerating proliferation along a spectrum from indolent (Gleason 6) to aggressive (Gleason 8-10)."
        },
        {
          "step": "4. Capsular & Bone Tropism",
          "detail": "Advanced clones breach the prostatic capsule into seminal vesicles and preferentially metastasize to the axial skeleton (spine, pelvis)."
        }
      ],
      "common_causes": [
        "Advancing age (rare before 45; sharp rise after age 55-60)",
        "Family history & inherited DNA repair genes (BRCA2, HOXB13, ATM, Lynch genes)",
        "Ancestry (higher incidence and mortality in men of African ancestry)",
        "Metabolic syndrome, obesity, and high saturated-fat diets"
      ],
      "symptoms": [
        "Often asymptomatic in early curable stages (detected via PSA/MRI)",
        "Weak urinary stream, hesitancy, frequency, or nocturia",
        "Blood in urine (hematuria) or semen",
        "New-onset deep bone pain (lower back, hips, ribs) in advanced disease"
      ],
      "screening": "Shared decision-making on PSA blood testing starting at age 50 (age 40-45 for high-risk family history or African ancestry), followed by multiparametric MRI before biopsy.",
      "biomarkers": [
        "PSA",
        "Gleason / Grade Group",
        "BRCA1/2 & HRR genes",
        "PSMA PET",
        "PTEN"
      ],
      "treatments": {
        "localized": [
          "Active Surveillance (PSA, MRI, repeat biopsy) for low-risk indolent tumors",
          "Radical prostatectomy (robot-assisted nerve-sparing) for intermediate/high-risk localized disease",
          "External Beam Radiation Therapy (EBRT/SBRT) or Brachytherapy (+/- short-term hormone therapy)"
        ],
        "locally_advanced": [
          "Combined Radiation Therapy + long-term Androgen Deprivation Therapy (ADT) + Abiraterone",
          "Multimodal surgery with extended pelvic lymph node dissection followed by salvage radiation if PSA rises"
        ],
        "metastatic": [
          "Androgen Deprivation Therapy (GnRH agonist/antagonist) combined with AR pathway inhibitors (Abiraterone, Enzalutamide, Darolutamide) +/- Docetaxel",
          "PARP inhibitors (Olaparib, Niraparib) for BRCA/HRR-mutated castration-resistant disease",
          "PSMA-targeted radioligand therapy (177Lu-PSMA-617) or Radium-223 for bone metastases"
        ]
      }
    },
    {
      "id": "melanoma",
      "name": "Skin Cancer (Melanoma & Non-Melanoma)",
      "category": "Melanoma / Carcinoma",
      "system": "Integumentary",
      "icon": "sun",
      "prevalence_rank": 5,
      "summary": "Cancers of the epidermis\u2014including common Basal/Squamous Cell Carcinomas and aggressive Melanoma arising from pigment-producing melanocytes.",
      "how_it_comes": [
        {
          "step": "1. UV Radiation DNA Photodamage",
          "detail": "Ultraviolet-B (UVB) creates cyclobutane pyrimidine dimers in DNA, while UVA generates reactive oxygen species; sunburns overwhelm nucleotide excision repair."
        },
        {
          "step": "2. MAPK Pathway Activation",
          "detail": "Classic UV-signature C->T mutations activate BRAF (V600E in ~50% of melanomas) or NRAS, triggering unchecked melanocyte proliferation (dysplastic nevi)."
        },
        {
          "step": "3. Radial to Vertical Growth",
          "detail": "Loss of CDKN2A (p16) allows melanoma cells to expand horizontally in the epidermis before shifting to vertical invasion into the dermis."
        },
        {
          "step": "4. Early Lymphatic & Distant Spread",
          "detail": "Once vertical depth (Breslow thickness) increases, melanoma cells enter dermal lymphatics and blood vessels, capable of spreading to lymph nodes, lungs, liver, and brain."
        }
      ],
      "common_causes": [
        "Intermittent intense sun exposure and blistering sunburns (especially in childhood)",
        "Indoor UV tanning bed usage",
        "Fair skin, light hair/eyes, freckling, and >50 moles or atypical nevi",
        "Immunosuppression (organ transplant recipients) and family history of melanoma (CDKN2A)"
      ],
      "symptoms": [
        "ABCDE rule for moles: Asymmetry, irregular Borders, multiple Colors, Diameter >6mm, Evolving size/shape/bleeding",
        "'Ugly duckling' lesion that looks different from all surrounding moles",
        "Non-healing pearly bump (basal cell) or scaly crusted nodule (squamous cell)"
      ],
      "screening": "Regular self-skin exams using ABCDE criteria and annual full-body dermatologic exams for high-risk individuals.",
      "biomarkers": [
        "BRAF V600E/K",
        "NRAS",
        "KIT",
        "PD-L1",
        "Breslow Depth",
        "LDH"
      ],
      "treatments": {
        "localized": [
          "Wide local surgical excision with clear margins (Mohs micrographic surgery for high-risk BCC/SCC)",
          "Sentinel lymph node biopsy for melanomas >=0.8 mm thickness or ulcerated"
        ],
        "locally_advanced": [
          "Neoadjuvant or adjuvant Immunotherapy (Pembrolizumab or Nivolumab) for Stage IIB-III melanoma",
          "Adjuvant BRAF + MEK targeted therapy (Dabrafenib + Trametinib) if BRAF V600-mutated"
        ],
        "metastatic": [
          "Dual checkpoint immunotherapy (Nivolumab + Ipilimumab or Nivolumab + Relatlimab) achieving durable long-term remissions",
          "BRAF/MEK inhibitors for rapid tumor shrinkage in BRAF-mutant disease",
          "Tumor-infiltrating lymphocyte (TIL) therapy (Lifileucel) for refractory metastatic melanoma"
        ]
      }
    },
    {
      "id": "cervical",
      "name": "Cervical Cancer",
      "category": "Carcinoma",
      "system": "Reproductive",
      "icon": "microscope",
      "prevalence_rank": 6,
      "summary": "Cancer of the uterine cervix transformation zone, uniquely driven in >95% of cases by persistent infection with high-risk Human Papillomavirus (HPV).",
      "how_it_comes": [
        {
          "step": "1. Persistent High-Risk HPV Infection",
          "detail": "High-risk strains (especially HPV-16 and HPV-18) infect basal epithelial cells at the squamocolumnar junction of the cervix."
        },
        {
          "step": "2. Viral Oncoprotein Action (E6 & E7)",
          "detail": "HPV DNA integrates into host chromosomes; viral E6 degrades tumor suppressor p53 while E7 inactivates Rb, forcing continuous cell cycle entry."
        },
        {
          "step": "3. CIN Progression (CIN1 -> CIN3)",
          "detail": "Over 5-15 years, untreated persistent infection progresses from mild Cervical Intraepithelial Neoplasia (CIN1) to severe high-grade dysplasia (CIN3)."
        },
        {
          "step": "4. Invasive Carcinoma",
          "detail": "Cells breach the basement membrane to form invasive squamous cell carcinoma (~75%) or adenocarcinoma (~20%), spreading locally to parametria and pelvic nodes."
        }
      ],
      "common_causes": [
        "Persistent high-risk HPV infection (HPV 16, 18, 31, 33, 45)",
        "Lack of routine Pap smear / HPV screening or lack of HPV vaccination",
        "Smoking (concentrates tobacco carcinogens in cervical mucus)",
        "Immunocompromised states (e.g., untreated HIV, immunosuppressive therapy)"
      ],
      "symptoms": [
        "Early precancers and Stage I are typically completely asymptomatic",
        "Abnormal vaginal bleeding (post-coital, intermenstrual, or post-menopausal)",
        "Unusual watery, blood-tinged, or foul-smelling vaginal discharge",
        "Pelvic pain or pain during intercourse in advancing stages"
      ],
      "screening": "Primary HPV testing every 5 years (or Pap + HPV co-testing every 5 years, or Pap cytology every 3 years) starting at age 21-25 through 65.",
      "biomarkers": [
        "High-Risk HPV DNA",
        "p16/Ki-67",
        "PD-L1 (CPS)",
        "HER2"
      ],
      "treatments": {
        "localized": [
          "Precancer (CIN2/3): LEEP (Loop Electrosurgical Excision Procedure) or cold-knife conization",
          "Early invasive: Radical hysterectomy + pelvic lymphadenectomy, or fertility-sparing trachelectomy"
        ],
        "locally_advanced": [
          "Definitive Pelvic Chemoradiation (Cisplatin + External Beam Radiation) followed by intracavitary Brachytherapy",
          "Addition of Pembrolizumab to chemoradiation for high-risk locally advanced disease"
        ],
        "metastatic": [
          "Platinum-paclitaxel chemotherapy + Bevacizumab + Pembrolizumab (if PD-L1 CPS >=1)",
          "Antibody-drug conjugates (Tisotumab vedotin or Trastuzumab deruxtecan if HER2+)"
        ]
      }
    },
    {
      "id": "liver",
      "name": "Liver Cancer (Hepatocellular Carcinoma)",
      "category": "Carcinoma",
      "system": "Hepatobiliary",
      "icon": "activity",
      "prevalence_rank": 7,
      "summary": "Primary malignancy of hepatocytes (HCC), almost always emerging against a backdrop of chronic liver inflammation, fibrosis, and cirrhosis.",
      "how_it_comes": [
        {
          "step": "1. Chronic Hepatocyte Injury & Necrosis",
          "detail": "Viral hepatitis (HBV/HCV), alcohol toxins, or metabolic fatty liver (MASLD) trigger decades of hepatocyte death and compensatory regeneration."
        },
        {
          "step": "2. Fibrosis & Cirrhotic Nodules",
          "detail": "Hepatic stellate cells deposit scar tissue, transforming normal liver architecture into regenerative cirrhotic nodules rich in oxidative DNA damage."
        },
        {
          "step": "3. Viral Integration & Telomerase Reactivation",
          "detail": "HBV DNA can directly integrate near TERT/CCNE1 promoters; TERT promoter, CTNNB1 (beta-catenin), and TP53 mutations drive malignant transformation."
        },
        {
          "step": "4. Arterial Hypervascularity & Vascular Invasion",
          "detail": "Dysplastic nodules gain neo-arterial blood supply and invade portal vein branches, spreading intrahepatically or to lungs and bone."
        }
      ],
      "common_causes": [
        "Chronic Hepatitis B (HBV) or Hepatitis C (HCV) infection",
        "Metabolic Dysfunction-Associated Steatotic Liver Disease (MASLD / Fatty Liver) from obesity & diabetes",
        "Chronic heavy alcohol consumption causing alcoholic cirrhosis",
        "Dietary aflatoxin B1 exposure (mold-contaminated grains/peanuts in humid regions)"
      ],
      "symptoms": [
        "Often silent until advanced cirrhosis or large tumor burden",
        "Right upper abdominal pain, fullness, or palpable mass",
        "Jaundice (yellowing of skin/eyes), ascites (abdominal fluid), and unexplained weight loss",
        "Sudden decompensation of stable cirrhosis"
      ],
      "screening": "Abdominal ultrasound (+/- AFP blood test) every 6 months for all patients with cirrhosis or high-risk chronic Hepatitis B.",
      "biomarkers": [
        "AFP (Alpha-fetoprotein)",
        "Child-Pugh Liver Score",
        "TERT / CTNNB1",
        "VEGF"
      ],
      "treatments": {
        "localized": [
          "Surgical hepatectomy (partial liver resection) if liver reserve is adequate",
          "Liver Transplantation (within Milan criteria) \u2014 treats both tumor and underlying cirrhosis",
          "Thermal ablation (Radiofrequency / Microwave ablation) for tumors <3 cm"
        ],
        "locally_advanced": [
          "Locoregional liver-directed therapies: Transarterial Chemoembolization (TACE) or Y-90 Radioembolization (TARE)",
          "Stereotactic Body Radiation Therapy (SBRT)"
        ],
        "metastatic": [
          "First-line Immunotherapy combinations: Atezolizumab + Bevacizumab OR Durvalumab + Tremelimumab",
          "Oral multikinase inhibitors (Lenvatinib, Sorafenib, Cabozantinib) in second-line or if immunotherapy is contraindicated"
        ]
      }
    },
    {
      "id": "stomach",
      "name": "Stomach (Gastric) Cancer",
      "category": "Carcinoma",
      "system": "Gastrointestinal",
      "icon": "stomach",
      "prevalence_rank": 8,
      "summary": "Adenocarcinoma of the gastric mucosa (intestinal or diffuse types), heavily linked to chronic Helicobacter pylori gastritis and dietary nitrosamines.",
      "how_it_comes": [
        {
          "step": "1. Chronic Active Gastritis",
          "detail": "H. pylori bacteria colonize the gastric mucosa, inducing persistent neutrophilic inflammation and reactive nitrogen/oxygen species."
        },
        {
          "step": "2. Correa Cascade: Atrophy & Metaplasia",
          "detail": "Decades of inflammation cause loss of acid-producing parietal cells (atrophic gastritis) and replacement with intestinal-type epithelium (intestinal metaplasia)."
        },
        {
          "step": "3. Dietary Co-Carcinogens & Dysplasia",
          "detail": "Low stomach acid allows bacterial conversion of dietary nitrates (smoked/salted/cured foods) into carcinogenic N-nitroso compounds, causing TP53/CDH1 loss."
        },
        {
          "step": "4. Submucosal Invasion & Peritoneal Spread",
          "detail": "Tumors invade the gastric wall, regional lymph nodes, liver, or shed cells into the peritoneal cavity."
        }
      ],
      "common_causes": [
        "Chronic Helicobacter pylori infection (WHO Class I carcinogen)",
        "High intake of salt-preserved, smoked, and pickled foods; low fresh produce/vitamin C",
        "Tobacco smoking and Epstein-Barr Virus (EBV) in ~9% of cases",
        "Hereditary Diffuse Gastric Cancer (CDH1 germline mutation) and pernicious anemia"
      ],
      "symptoms": [
        "Early satiety (feeling full after small meals) and persistent indigestion/heartburn",
        "Epigastric pain, nausea, or difficulty swallowing (cardia tumors)",
        "Black tarry stools (melena), anemia, and unexplained weight loss"
      ],
      "screening": "H. pylori testing & eradication in high-risk individuals; upper endoscopy (EGD) surveillance in high-incidence regions or hereditary CDH1/Lynch families.",
      "biomarkers": [
        "HER2",
        "PD-L1 (CPS)",
        "MSI-H / dMMR",
        "Claudin 18.2 (CLDN18.2)",
        "EBV"
      ],
      "treatments": {
        "localized": [
          "Endoscopic Submucosal Dissection (ESD) for ultra-early mucosal tumors",
          "Subtotal or total gastrectomy with D2 lymph node dissection"
        ],
        "locally_advanced": [
          "Perioperative FLOT chemotherapy (before and after gastrectomy)",
          "Chemoradiation if positive margins or inadequate nodal dissection"
        ],
        "metastatic": [
          "Fluoropyrimidine + platinum chemotherapy combined with Nivolumab/Pembrolizumab (if PD-L1 CPS >=5 or MSI-H)",
          "Trastuzumab added if HER2-positive; Zolbetuximab if Claudin 18.2-positive"
        ]
      }
    },
    {
      "id": "pancreatic",
      "name": "Pancreatic Cancer (PDAC)",
      "category": "Carcinoma",
      "system": "Hepatobiliary / Digestive",
      "icon": "layers",
      "prevalence_rank": 9,
      "summary": "Pancreatic Ductal Adenocarcinoma (PDAC) arising from exocrine ductal cells, known for dense desmoplastic stroma and late clinical presentation.",
      "how_it_comes": [
        {
          "step": "1. KRAS Initiation in Ductal Cells",
          "detail": "Over 90% of PDAC begins with an activating KRAS mutation (e.g., G12D, G12V) transforming normal ductal epithelium into low-grade PanIN-1 lesions."
        },
        {
          "step": "2. Tumor Suppressor Inactivation",
          "detail": "Sequential loss of CDKN2A (p16), TP53, and SMAD4 drives progression through PanIN-2/3 (high-grade dysplasia)."
        },
        {
          "step": "3. Desmoplastic Stroma Formation",
          "detail": "Cancer-associated fibroblasts build a dense, collagen-rich, hypoxic barrier around tumor cells that blocks immune T-cells and impedes drug delivery."
        },
        {
          "step": "4. Perineural & Vascular Invasion",
          "detail": "Cells rapidly invade nearby mesenteric vessels, perineural sheaths (causing back pain), and metastasize early to liver and peritoneum."
        }
      ],
      "common_causes": [
        "Tobacco smoking (doubles risk; accounts for ~20-25% of cases)",
        "Long-standing Type 2 diabetes, obesity, and chronic pancreatitis",
        "Advancing age (>60) and heavy alcohol-induced pancreatic injury",
        "Inherited mutations: BRCA1/2, PALB2, ATM, CDKN2A, STK11 (Peutz-Jeghers), Lynch syndrome"
      ],
      "symptoms": [
        "Painless obstructive jaundice (yellow eyes/skin, dark urine, pale stools) for pancreatic head tumors",
        "Mid-epigastric pain radiating straight through to the mid-back",
        "New-onset diabetes in an older adult (>50) accompanied by unexplained weight loss",
        "Floating greasy stools (steatorrhea) due to blocked pancreatic enzymes"
      ],
      "screening": "Not recommended for general population; annual MRI/Endoscopic Ultrasound (EUS) recommended for high-risk individuals with BRCA2/PALB2/CDKN2A or >=2 affected first-degree relatives.",
      "biomarkers": [
        "CA 19-9",
        "KRAS (G12C/G12D)",
        "BRCA1/2 / PALB2",
        "MSI-H",
        "NTRK"
      ],
      "treatments": {
        "localized": [
          "Whipple procedure (pancreaticoduodenectomy) for head tumors or distal pancreatectomy for body/tail",
          "Adjuvant modified FOLFIRINOX chemotherapy for 6 months post-surgery"
        ],
        "locally_advanced": [
          "Neoadjuvant FOLFIRINOX or Gemcitabine + nab-Paclitaxel +/- SBRT radiation to downstage vascular involvement and assess surgical resectability"
        ],
        "metastatic": [
          "Systemic FOLFIRINOX / NALIRIFOX or Gemcitabine + nab-Paclitaxel",
          "Maintenance PARP inhibitor (Olaparib) if germline BRCA1/2 mutated; Pembrolizumab if rare MSI-H",
          "Celiac plexus block, biliary stenting, and pancreatic enzyme replacement therapy (PERT)"
        ]
      }
    },
    {
      "id": "leukemia",
      "name": "Leukemia (AML, CML, ALL, CLL)",
      "category": "Hematologic",
      "system": "Blood & Bone Marrow",
      "icon": "droplet",
      "prevalence_rank": 10,
      "summary": "Clonal malignancy of blood-forming hematopoietic stem/progenitor cells in the bone marrow, crowding out normal red cells, platelets, and infection-fighting leukocytes.",
      "how_it_comes": [
        {
          "step": "1. Hematopoietic Stem Cell Mutation",
          "detail": "Spontaneous replication errors, benzene exposure, or prior chemotherapy/radiation trigger chromosomal translocations (e.g., t(9;22) BCR-ABL in CML) or point mutations (FLT3, NPM1, DNMT3A)."
        },
        {
          "step": "2. Maturation Arrest & Clonal Expansion",
          "detail": "Abnormal myeloid or lymphoid blasts fail to mature into functional blood cells yet divide continuously, gaining survival advantages."
        },
        {
          "step": "3. Bone Marrow Crowding (Cytopenias)",
          "detail": "Leukemic blasts replace normal marrow, causing anemia (low RBCs), thrombocytopenia (low platelets), and neutropenia (dysfunctional WBCs)."
        },
        {
          "step": "4. Peripheral Blood & Organ Infiltration",
          "detail": "Blasts spill into circulating blood and infiltrate the spleen, liver, lymph nodes, gums, or central nervous system."
        }
      ],
      "common_causes": [
        "Often sporadic age-related clonal hematopoiesis (CHIP)",
        "Industrial chemical exposure (benzene) and tobacco smoke",
        "Prior alkylating chemotherapy or ionizing radiation exposure",
        "Genetic conditions such as Down syndrome (Trisomy 21)"
      ],
      "symptoms": [
        "Severe fatigue, pallor, and shortness of breath (from anemia)",
        "Easy bruising, petechiae (pinpoint red spots), or nose/gum bleeding (low platelets)",
        "Frequent, persistent fevers and severe infections (non-functional WBCs)",
        "Bone/joint tenderness, drenching night sweats, and enlarged spleen/nodes"
      ],
      "screening": "No routine population screening; diagnosed via Complete Blood Count (CBC) with peripheral smear, flow cytometry, and bone marrow cytogenetics/NGS.",
      "biomarkers": [
        "BCR-ABL1 (Philadelphia chromosome)",
        "FLT3 / IDH1 / IDH2",
        "NPM1",
        "TP53",
        "IGHV / del(17p)"
      ],
      "treatments": {
        "localized": [
          "CLL (early asymptomatic): 'Watch and wait' active monitoring until progression criteria are met",
          "CML (chronic phase): Daily oral BCR-ABL Tyrosine Kinase Inhibitors (Imatinib, Dasatinib, Nilotinib, Asciminib)"
        ],
        "locally_advanced": [
          "AML: Intensive induction chemotherapy (7+3) or Venetoclax + Azacitidine for older adults, followed by targeted FLT3/IDH inhibitors",
          "ALL: Multi-agent pediatric-inspired chemotherapy regimens + CNS prophylaxis"
        ],
        "metastatic": [
          "Allogeneic Hematopoietic Stem Cell Transplantation (Bone Marrow Transplant) for high-risk or relapsed acute leukemias",
          "CAR-T cell therapy (Tisagenlecleucel, Brexucabtagene) and bispecific T-cell engagers (Blinatumomab) for relapsed B-ALL",
          "BTK inhibitors (Zanubrutinib/Acalabrutinib) + Venetoclax for CLL"
        ]
      }
    },
    {
      "id": "lymphoma",
      "name": "Lymphoma (Hodgkin & Non-Hodgkin)",
      "category": "Hematologic",
      "system": "Lymphatic & Immune",
      "icon": "network",
      "prevalence_rank": 11,
      "summary": "Cancers of mature B-lymphocytes, T-lymphocytes, or NK cells within lymph nodes and lymphoid tissues, ranging from indolent follicular lymphoma to aggressive DLBCL and curable Hodgkin lymphoma.",
      "how_it_comes": [
        {
          "step": "1. Germinal Center Hypermutation Error",
          "detail": "During normal immune responses, B-cells rapidly rearrange antibody genes (somatic hypermutation); errors accidentally place oncogenes (MYC, BCL2, BCL6) next to active immunoglobulin enhancers."
        },
        {
          "step": "2. Chronic Antigenic Stimulation or Viral Trigger",
          "detail": "Epstein-Barr Virus (EBV), HIV, HTLV-1, H. pylori (MALT lymphoma), or autoimmune diseases (Sj\u00f6gren's, celiac) drive prolonged lymphocyte proliferation."
        },
        {
          "step": "3. Apoptosis Evasion",
          "detail": "Overexpression of BCL2 blocks programmed cell death, or Reed-Sternberg cells in Hodgkin lymphoma hijack NF-kB and PD-L1 pathways to evade T-cell attack."
        },
        {
          "step": "4. Nodal & Extranodal Spread",
          "detail": "Abnormal lymphocytes accumulate in lymph node chains, spleen, bone marrow, or GI tract/skin."
        }
      ],
      "common_causes": [
        "Immune dysregulation (HIV, post-transplant immunosuppression, autoimmune conditions)",
        "Oncogenic infections: EBV, Hepatitis C, H. pylori (gastric MALT)",
        "Occupational exposure to certain herbicides/solvents and prior chemo/radiation",
        "Advancing age (NHL) or bimodal young-adult/older-adult peaks (Hodgkin)"
      ],
      "symptoms": [
        "Painless, rubbery swollen lymph nodes in neck, armpit, or groin",
        "Classic 'B Symptoms': unexplained fever (>38\u00b0C), drenching night sweats, >10% unintentional weight loss",
        "Persistent itching (pruritus) or alcohol-induced lymph node pain (Hodgkin)"
      ],
      "screening": "No general population screening; excisional lymph node biopsy (not fine-needle alone) plus PET-CT staging is diagnostic standard.",
      "biomarkers": [
        "CD20",
        "CD30",
        "BCL2 / BCL6 / MYC",
        "Ki-67",
        "EBV-EBER"
      ],
      "treatments": {
        "localized": [
          "Early-stage Hodgkin: Abbreviated ABVD chemotherapy +/- involved-site radiation (ISRT)",
          "Gastric MALT lymphoma: H. pylori antibiotic eradication alone often induces complete remission"
        ],
        "locally_advanced": [
          "DLBCL (Non-Hodgkin): R-CHOP or Pola-R-CHP chemo-immunotherapy (Rituximab targets CD20)",
          "Hodgkin (Advanced): BrECADD or Nivolumab + AVD achieving >85-90% cure rates"
        ],
        "metastatic": [
          "CAR-T cell therapy (Axi-cel, Liso-cel) or Bispecific antibodies (Glofitamab, Epcoritamab) for relapsed/refractory DLBCL",
          "Brentuximab vedotin (anti-CD30 ADC) and PD-1 inhibitors (Nivolumab/Pembrolizumab) for relapsed Hodgkin lymphoma"
        ]
      }
    },
    {
      "id": "oral",
      "name": "Oral & Oropharyngeal Cancer",
      "category": "Carcinoma",
      "system": "Head & Neck",
      "icon": "mouth",
      "prevalence_rank": 12,
      "summary": "Squamous cell carcinomas of the oral cavity (tongue, floor of mouth, gums) and oropharynx (tonsils, base of tongue), with two distinct biological pathways: tobacco/alcohol vs. HPV.",
      "how_it_comes": [
        {
          "step": "1. Field Cancerization or HPV Entry",
          "detail": "Chronic exposure to tobacco/areca nut/alcohol bathes the entire oral mucosa in carcinogens ('field cancerization'), OR HPV-16 infects deep tonsillar crypt epithelium."
        },
        {
          "step": "2. Precancerous Mucosal Lesions",
          "detail": "Tobacco-driven injury causes visible white/red patches (leukoplakia/erythroplakia) with TP53 mutations and CDKN2A loss."
        },
        {
          "step": "3. Invasive Squamous Growth",
          "detail": "Abnormal squamous nests invade underlying tongue muscle or jawbone; HPV+ tumors retain wild-type p53 silenced by E6/E7 and carry a markedly better prognosis."
        },
        {
          "step": "4. Cervical Lymph Node Metastasis",
          "detail": "Rich lymphatic drainage carries malignant cells early to neck lymph nodes, sometimes presenting as a painless neck lump before throat symptoms."
        }
      ],
      "common_causes": [
        "Smoked and smokeless tobacco (chewing tobacco, betel quid / areca nut)",
        "Heavy alcohol consumption (acts synergistically with tobacco \u2014 multiplying risk >15x)",
        "High-risk HPV-16 infection (now the leading cause of oropharyngeal/tonsil cancer)",
        "UV exposure to the lower lip and chronic poor oral hygiene/dentition"
      ],
      "symptoms": [
        "Mouth or tongue ulcer/sore that fails to heal within 2-3 weeks",
        "Persistent white (leukoplakia) or red (erythroplakia) patches in the mouth",
        "Painless persistent lump in the side of the neck",
        "Difficulty chewing, swallowing (dysphagia), ear pain, or voice changes"
      ],
      "screening": "Routine oral visual and palpation exams during dental/medical checkups; HPV vaccination prevents >90% of HPV-driven oropharyngeal cancers.",
      "biomarkers": [
        "p16 / HPV status",
        "PD-L1 (CPS)",
        "EGFR",
        "TP53"
      ],
      "treatments": {
        "localized": [
          "Surgical excision (or Transoral Robotic Surgery / TORS for accessible oropharyngeal tumors) with neck dissection",
          "Definitive radiation therapy for early laryngeal/oropharyngeal preservation"
        ],
        "locally_advanced": [
          "Surgery followed by adjuvant radiation or Cisplatin-based chemoradiation",
          "Definitive concurrent chemoradiation (organ-preserving protocol)"
        ],
        "metastatic": [
          "Immunotherapy (Pembrolizumab) alone or combined with platinum + 5-FU chemotherapy",
          "Cetuximab (anti-EGFR monoclonal antibody) + chemotherapy and palliative symptom support"
        ]
      }
    }
  ],
  "prevention": {
    "primary": [
      {
        "id": "tobacco",
        "title": "Complete Tobacco Cessation & Smoke-Free Air",
        "impact": "Eliminates ~30% of all cancer deaths",
        "mechanism": "Stops continuous exposure to 70+ DNA-damaging carcinogens (PAHs, NNK) and halts chronic airway/mucosal inflammation. Within 10 years of quitting, lung cancer risk drops by ~50% compared to continuing smokers.",
        "actions": [
          "Use evidence-based combination NRT (patch + gum/lozenge) or Varenicline with behavioral counseling.",
          "Eliminate smokeless tobacco, betel quid/areca nut, and indoor secondhand smoke exposure."
        ]
      },
      {
        "id": "metabolic",
        "title": "Healthy Weight, Metabolic Health & Physical Activity",
        "impact": "Reduces risk of 13+ obesity-linked cancers by 15-30%",
        "mechanism": "Lowers circulating insulin, IGF-1, leptin, and adipose-derived estrogen (aromatase) while reducing systemic NF-kB inflammation and accelerating colonic transit.",
        "actions": [
          "Target 150-300 minutes/week of moderate aerobic exercise plus 2 days/week resistance training.",
          "Maintain BMI in healthy range (18.5-24.9 kg/m\u00b2, or 18.5-22.9 for Asian ancestry metabolic thresholds) and limit visceral adiposity."
        ]
      },
      {
        "id": "nutrition",
        "title": "Anti-Inflammatory, High-Fiber Diet & Alcohol Limits",
        "impact": "Lowers Colorectal, Gastric, Breast & Liver cancer risk",
        "mechanism": "Dietary fiber ferments into butyrate (protective short-chain fatty acid for colonocytes); limiting processed meat avoids heme-iron nitrosation; avoiding alcohol prevents acetaldehyde DNA crosslinks.",
        "actions": [
          "Eat >=30g fiber daily from whole grains, legumes, cruciferous vegetables, berries, and nuts.",
          "Minimize processed meats (bacon, sausages), limit red meat (<350-500g/wk), and avoid heavily salted/charred foods.",
          "Alcohol: Zero is optimal for cancer prevention; if consumed, strictly limit to <=1 drink/day."
        ]
      },
      {
        "id": "vaccines",
        "title": "Cancer-Preventing Vaccines & Infection Eradication",
        "impact": "Prevents ~90% of Cervical & major Liver/Gastric cancers",
        "mechanism": "Blocks viral integration and chronic oncogenic inflammation before dysplasia can begin.",
        "actions": [
          "HPV 9-valent vaccination (recommended ages 9-26, catch-up up to 45 via clinical discussion) prevents cervical, anal, and oropharyngeal cancers.",
          "Hepatitis B vaccination for all unimmunized adults; Hepatitis C curative DAA antiviral therapy if positive.",
          "Test and eradicate Helicobacter pylori if symptomatic gastritis or high gastric cancer risk."
        ]
      },
      {
        "id": "uv_env",
        "title": "UV Photoprotection & Environmental Carcinogen Control",
        "impact": "Prevents >85% of Melanoma & Radon-related Lung cancers",
        "mechanism": "Blocks UVB pyrimidine dimer formation and minimizes inhaled alpha-particle radiation or industrial chemical exposure.",
        "actions": [
          "Broad-spectrum SPF 30+ water-resistant sunscreen daily, UPF 50+ clothing, wide-brim hats, and zero indoor tanning beds.",
          "Test home basements/ground floors for Radon gas (mitigate if >=4 pCi/L or 148 Bq/m\u00b3).",
          "Strictly use respirators/PPE when working around asbestos, benzene, silica, diesel exhaust, or agricultural pesticides."
        ]
      }
    ],
    "screening_schedule": [
      {
        "cancer": "Cervical Cancer",
        "who": "Individuals with a cervix, ages 21-65",
        "test": "Primary HPV test every 5 yrs (or Pap every 3 yrs)",
        "note": "Start at 21 (Pap) or 25 (primary HPV)"
      },
      {
        "cancer": "Breast Cancer",
        "who": "Women & AFAB individuals, ages 40-74",
        "test": "Screening Mammogram every 1-2 yrs",
        "note": "Earlier + MRI if BRCA1/2 or strong family history"
      },
      {
        "cancer": "Colorectal Cancer",
        "who": "All average-risk adults, ages 45-75",
        "test": "Colonoscopy every 10 yrs OR annual FIT stool test",
        "note": "Start at age 40 (or 10 yrs before youngest relative) if family history"
      },
      {
        "cancer": "Lung Cancer",
        "who": "Adults 50-80 with >=20 pack-yr smoking history",
        "test": "Annual Low-Dose Chest CT (LDCT)",
        "note": "Current smokers or quit within past 15 years"
      },
      {
        "cancer": "Prostate Cancer",
        "who": "Men 50+ (40-45+ if Black or family history)",
        "test": "PSA Blood Test (shared decision-making)",
        "note": "Follow elevated PSA with MRI before biopsy"
      },
      {
        "cancer": "Liver Cancer (HCC)",
        "who": "Patients with Cirrhosis or high-risk Chronic HBV",
        "test": "Liver Ultrasound +/- AFP every 6 months",
        "note": "Targeted high-risk surveillance"
      },
      {
        "cancer": "Skin / Melanoma",
        "who": "High UV history, fair skin, >50 moles, or family history",
        "test": "Monthly ABCDE self-exam + annual Derm exam",
        "note": "Immediate evaluation for changing/bleeding lesions"
      }
    ]
  },
  "treatment_modalities": [
    {
      "id": "surgery",
      "name": "Oncologic Surgery",
      "role": "Curative primary removal (early/localized) or debulking/palliative relief",
      "examples": "Minimally invasive robotic/laparoscopic resection, Lumpectomy, Lobectomy, Colectomy, Whipple, Mohs surgery",
      "when_used": "Stage 0, I, II, and selected Stage III solid tumors; oligometastatic resection in colorectal/melanoma."
    },
    {
      "id": "radiation",
      "name": "Precision Radiation Therapy",
      "role": "High-energy DNA double-strand break induction localized to tumor margins",
      "examples": "IMRT (Intensity-Modulated), SBRT/CyberKnife (ablative high-dose), Proton therapy, Brachytherapy",
      "when_used": "Curative primary (prostate, cervical, head & neck), post-op adjuvant (breast), or palliative bone/brain control."
    },
    {
      "id": "chemotherapy",
      "name": "Systemic Chemotherapy",
      "role": "Cytotoxic agents targeting rapidly dividing cancer cells throughout the body",
      "examples": "Platinum doublets, Taxanes (Paclitaxel/Docetaxel), FOLFOX/FOLFIRINOX, Anthracyclines",
      "when_used": "Neoadjuvant (shrink tumor pre-op), Adjuvant (eliminate micrometastases), or systemic metastatic control."
    },
    {
      "id": "immunotherapy",
      "name": "Immunotherapy & Cell Therapy",
      "role": "Releases immune brakes or engineers T-cells to recognize and destroy cancer cells",
      "examples": "PD-1/PD-L1 inhibitors (Pembrolizumab, Nivolumab), CTLA-4 (Ipilimumab), CAR-T cells, Bispecific antibodies",
      "when_used": "Melanoma, NSCLC, MSI-H/dMMR tumors, Triple-negative breast, Hodgkin lymphoma, HCC, leukemias."
    },
    {
      "id": "targeted",
      "name": "Targeted Precision Medicine",
      "role": "Blocks specific mutated driver proteins or delivers toxins via Antibody-Drug Conjugates (ADCs)",
      "examples": "Osimertinib (EGFR), Trastuzumab deruxtecan (HER2 ADC), Olaparib (PARP/BRCA), Imatinib (BCR-ABL), BRAF/MEK inhibitors",
      "when_used": "Guided by Next-Generation Sequencing (NGS) biomarker testing of tumor tissue or liquid biopsy (ctDNA)."
    },
    {
      "id": "endocrine",
      "name": "Hormone (Endocrine) Therapy",
      "role": "Deprives hormone-sensitive tumors of estrogen or androgen growth signals",
      "examples": "Tamoxifen, Letrozole/Anastrozole (Aromatase Inhibitors), Leuprolide + Abiraterone/Enzalutamide",
      "when_used": "ER/PR+ Breast cancer (5-10 yrs adjuvant or metastatic) and Prostate cancer across stages."
    }
  ],
  "presets": {
    "low": {
      "age": 34,
      "sex": "female",
      "height_cm": 165,
      "weight_kg": 60,
      "smoking_status": "never",
      "pack_years": 0,
      "alcohol_units_week": 0,
      "exercise_minutes_week": 210,
      "diet_quality": "high_fiber",
      "processed_meat_freq": "rare",
      "sun_exposure": "low",
      "sunburns_history": 0,
      "fair_skin": false,
      "occupational_hazards": [],
      "family_history": [],
      "genetic_mutations": [],
      "infections": [],
      "vaccinations": [
        "hpv_vaccine",
        "hbv_vaccine"
      ],
      "symptoms": [],
      "up_to_date_screenings": [
        "hpv_pap"
      ],
      "biomarkers": {}
    },
    "smoker_radon": {
      "age": 58,
      "sex": "male",
      "height_cm": 176,
      "weight_kg": 88,
      "smoking_status": "current",
      "pack_years": 35,
      "alcohol_units_week": 16,
      "exercise_minutes_week": 30,
      "diet_quality": "poor",
      "processed_meat_freq": "daily",
      "sun_exposure": "moderate",
      "sunburns_history": 2,
      "fair_skin": false,
      "occupational_hazards": [
        "radon",
        "asbestos"
      ],
      "family_history": [
        "lung"
      ],
      "genetic_mutations": [],
      "infections": [],
      "vaccinations": [],
      "symptoms": [],
      "up_to_date_screenings": [],
      "biomarkers": {}
    },
    "brca": {
      "age": 41,
      "sex": "female",
      "height_cm": 164,
      "weight_kg": 64,
      "smoking_status": "never",
      "pack_years": 0,
      "alcohol_units_week": 4,
      "exercise_minutes_week": 150,
      "diet_quality": "high_fiber",
      "processed_meat_freq": "occasional",
      "sun_exposure": "moderate",
      "sunburns_history": 1,
      "fair_skin": false,
      "occupational_hazards": [],
      "family_history": [
        "breast",
        "pancreatic"
      ],
      "genetic_mutations": [
        "brca"
      ],
      "infections": [],
      "vaccinations": [
        "hpv_vaccine"
      ],
      "symptoms": [],
      "up_to_date_screenings": [
        "mammogram"
      ],
      "biomarkers": {}
    },
    "triage": {
      "age": 62,
      "sex": "male",
      "height_cm": 174,
      "weight_kg": 92,
      "smoking_status": "former",
      "pack_years": 28,
      "alcohol_units_week": 10,
      "exercise_minutes_week": 40,
      "diet_quality": "moderate",
      "processed_meat_freq": "daily",
      "sun_exposure": "high",
      "sunburns_history": 5,
      "fair_skin": true,
      "occupational_hazards": [],
      "family_history": [
        "colorectal"
      ],
      "genetic_mutations": [],
      "infections": [],
      "vaccinations": [],
      "symptoms": [
        "rectal_bleeding",
        "weight_loss"
      ],
      "up_to_date_screenings": [],
      "biomarkers": {
        "psa": 6.8,
        "cea": 7.4
      }
    }
  }
};
