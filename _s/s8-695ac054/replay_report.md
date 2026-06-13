# Replay Report: s8-695ac054

## Original User Goal
Compare 3 laptops under 80000 INR using https://www.reliancedigital.in/. Use real browser automation: search, apply a filter or sort, open at least three detail pages, extract title, price, rating, specs, and URL, then create a structured comparison table plus replay summary.

## Planner DAG
Nodes:
- n:1: planner
- n:2: browser [browse]
- n:3: distiller [distilled]
- n:4: critic [validated]
- n:5: formatter [out]
- n:6: critic

Edges:
- n:1 -> n:2
- n:2 -> n:3
- n:3 -> n:4
- n:3 -> n:6
- n:4 -> n:5
- n:6 -> n:5

## Browser Path Chosen
- path: deterministic
- turn_count: 6

## Browser Actions Taken
- turn 1: [{"type": "navigate", "url": "https://www.reliancedigital.in/"}]
- outcome 1: https://www.reliancedigital.in/
- turn 2: [{"type": "type", "selector": "input.search-input, input[type='search'], input[placeholder*='Search'], textarea[role='combobox'], textarea[name='q']", "value": "laptops"}, {"type": "key", "value": "Enter"}]
- outcome 2: https://www.reliancedigital.in/products?q=laptops&page_no=1&page_size=12&page_type=number
- turn 3: [{"type": "click", "selector": "div[role=\"checkbox\"]:has-text(\"Entry Level Laptops\")"}]
- outcome 3: https://www.reliancedigital.in/products?q=laptops&page_no=1&page_size=12&page_type=number
- turn 4: [{"type": "open_detail_page", "url": "https://www.reliancedigital.in/product/hp-15-15-fd0221tu-standard-laptop-intel-core-i5-1334u16-gb512-gb-ssdintel-iris-xe-graphicswindows-11-homemicrosoft-officefull-hd-3962-cm-156-inch-natural-silver-m36y83-8706608"}]
- outcome 4: https://www.reliancedigital.in/product/hp-15-15-fd0221tu-standard-laptop-intel-core-i5-1334u16-gb512-gb-ssdintel-iris-xe-graphicswindows-11-homemicrosoft-officefull-hd-3962-cm-156-inch-natural-silver-m36y83-8706608
- turn 5: [{"type": "open_detail_page", "url": "https://www.reliancedigital.in/product/dell-inspiron-15-3520-notebook-laptop-intel-core-i5-1235u8-gb512-gb-ssdintegrated-graphicswindows-11msofhd-3962-cm-156-inch-lyelnx-7891418"}]
- outcome 5: https://www.reliancedigital.in/product/dell-inspiron-15-3520-notebook-laptop-intel-core-i5-1235u8-gb512-gb-ssdintegrated-graphicswindows-11msofhd-3962-cm-156-inch-lyelnx-7891418
- turn 6: [{"type": "open_detail_page", "url": "https://www.reliancedigital.in/product/asus-nk331w-vivobook-go-laptop-amd-ryzen-3-7320u8gb1tb-ssdamd-radeon-graphicswindows-11-homefhd-3556-cm-140-inch-ln1unv-7534171"}]
- outcome 6: https://www.reliancedigital.in/product/asus-nk331w-vivobook-go-laptop-amd-ryzen-3-7320u8gb1tb-ssdamd-radeon-graphicswindows-11-homefhd-3556-cm-140-inch-ln1unv-7534171

## Screenshots Or Page-State Logs
- final_url: https://www.reliancedigital.in/product/asus-nk331w-vivobook-go-laptop-amd-ryzen-3-7320u8gb1tb-ssdamd-radeon-graphicswindows-11-homefhd-3556-cm-140-inch-ln1unv-7534171
- browser/browser_1781344737/deterministic/turn_02_search_results.png
- browser/browser_1781344737/deterministic/turn_02_state.txt
- browser/browser_1781344737/deterministic/turn_03_entry_level_filter.png
- browser/browser_1781344737/deterministic/turn_03_state.txt
- browser/browser_1781344737/deterministic/turn_04_detail.png
- browser/browser_1781344737/deterministic/turn_04_state.txt
- browser/browser_1781344737/deterministic/turn_05_detail.png
- browser/browser_1781344737/deterministic/turn_05_state.txt
- browser/browser_1781344737/deterministic/turn_06_detail.png
- browser/browser_1781344737/deterministic/turn_06_state.txt

## Extracted Data
```json
{
  "reasoning_type": "browser_trace_extraction",
  "self_check": "Items are copied from upstream browser evidence without invented values.",
  "items": [
    {
      "title": "HP 15 15-fd0221TU Standard Laptop (Intel Core i5-1334U/16 GB/512 GB SSD/Intel Iris Xe Graphics/Windows 11 Home/Microsoft Office/Full HD), 39.62 cm - 15.6 inch, Natural Silver",
      "primary_price": "₹73,919.00",
      "rating": "0",
      "url": "https://www.reliancedigital.in/product/hp-15-15-fd0221tu-standard-laptop-intel-core-i5-1334u16-gb512-gb-ssdintel-iris-xe-graphicswindows-11-homemicrosoft-officefull-hd-3962-cm-156-inch-natural-silver-m36y83-8706608",
      "source_page": "https://www.reliancedigital.in/products?q=laptops&page_no=1&page_size=12&page_type=number",
      "description": "",
      "content_excerpt": "Orders\nContact us\nResource Center\nFind a store\n400001 - Mumbai\nCart\nWishlist\nLogin\nAir Conditioners\nLaptops\nMobiles\nTelevisions\nAudio\nTablets\nWashing Machines\nAir Coolers\nSmart Wearables\nSmall Appliances\nRefrigerators\nAll Categories\nProduct Categories\nSmartphones\nLaptops\nDSLR Cameras\nTelevisions\nAir Conditioners\nRefrigerator\nKitchen Appliances\nAccessories\nPersonal Care & Grooming\nSite Info\nAbout Reliance Digital\nresQ Services\nSite Map\nGift Cards\nCorporate Enquiries\nContact Us\nResource Center\nBuying Guides\nManuals\nHow To's\nCompare Products\nNearest Store\nPolicies\nTerms of Use\nFAQs\nCancellation and Returns Policy\nPricing & Payments Policy\nPrivacy Policy\nE-waste Recycling Policy\nEMI and Additional Cashback T&C\nRelianceOne Loyalty Program T&C\nCaution Notice\nExperience Reliance digital app on mobile\nFollow us\nDisclaimer\nProduct prices, offers and availability are subject to change from time to time. All prices are inclusive of taxes. Product colours & images are only for illustration and they may not exactly match with the actual product. Product specs are subject to change & may vary from actual product. While every care is taken to avoid inaccuracies in content, these are provided as is, without warranty of any kind.\nCopyright © 2023 Reliance Digital. All rights reserved.",
      "structured_data": {
        "brand": "Hp",
        "specifications": {}
      },
      "price": "₹73,919.00",
      "product_url": "https://www.reliancedigital.in/product/hp-15-15-fd0221tu-standard-laptop-intel-core-i5-1334u16-gb512-gb-ssdintel-iris-xe-graphicswindows-11-homemicrosoft-officefull-hd-3962-cm-156-inch-natural-silver-m36y83-8706608"
    },
    {
      "title": "Dell Inspiron 15 3520 Notebook Laptop (Intel Core-i5 1235U/8 GB/512 GB SSD/Integrated Graphics/Windows 11/MSO/FHD), 39.62 cm (15.6 inch)",
      "primary_price": "₹65,867.00",
      "rating": "5",
      "url": "https://www.reliancedigital.in/product/dell-inspiron-15-3520-notebook-laptop-intel-core-i5-1235u8-gb512-gb-ssdintegrated-graphicswindows-11msofhd-3962-cm-156-inch-lyelnx-7891418",
      "source_page": "https://www.reliancedigital.in/products?q=laptops&page_no=1&page_size=12&page_type=number",
      "description": "Dell Inspiron 15 3520 Notebook Laptop Intel Core-i5 1235U, 8 GB, 512 GB SSD, Integrated Graphics, Windows 11, MSO, FHD, 39.62 cm 15.6 inch",
      "content_excerpt": "Orders\nContact us\nResource Center\nFind a store\n400001 - Mumbai\nCart\nWishlist\nLogin\nAir Conditioners\nLaptops\nMobiles\nTelevisions\nAudio\nTablets\nWashing Machines\nAir Coolers\nSmart Wearables\nSmall Appliances\nRefrigerators\nAll Categories\nDell Inspiron 15 3520 Notebook Laptop (Intel Core-i5 1235U/8 GB/512 GB SSD/Integrated Graphics/Windows 11/MSO/FHD), 39.62 cm (15.6 inch)\n₹51,091.00\nAdd to Cart\nBuy Now\nProduct Info\nDelivery Related\nKey Features\nDescription\nSpecifications\nCustomer Reviews\nHome Page\nMid-End Laptops\nDell Inspiron 15 3520 Notebook Laptop (Intel Core-...\nRead Return Policy\nManufacturer Warranty 1 Year\nFree Shipping\nClearance Sale Limited Stock\nCompare\nDell Inspiron 15 3520 Notebook Laptop (Intel Core-i5 1235U/8 GB/512 GB SSD/Integrated Graphics/Windows 11/MSO/FHD), 39.62 cm (15.6 inch)\n5\n(1 Ratings)\nDeal Price\n₹51,091.00\nOffer Price\n₹55,495.00\nMRP ₹65,867.00 (Inclusive of all taxes)22% OFF\n₹46,091.00\nwith all applicable\nOffers\nPayment Offers\nEMI Offers\nView All\n\n₹3,211.38/18m\n\nAXIS BANK CREDIT CARD - Standard EMI\n\nEffective Price:\n₹48,091.00\n\n₹3,211.38/18m\n\nYES BANK CREDIT CARD - Standard EMI\n\nEffective Price:\n₹48,091.00\n\n₹4,635.52/12m\n\nHDFC BANK CREDIT CARD - Standard EMI\n\nEffective Price:\n₹48,091.00\n\n₹3,211.15/18m\n\nICICI BANK CREDIT CARD - Standard EMI\n\nEffective Price:\n₹48,536.45\n\n₹3,211.38/18m\n\nIDFC BANK CREDIT CARD - Standard EMI\n\nAt selling price:\n₹51,091.00\nBank Offers\nView All\n\n10% Instant Discount with Punjab National Bank Credit Card\n\nEffective Price:\n₹46,091.00\n\n7.5% Instant discount up to Rs 7,500 with IDFC Credit Card EMI\n\nEffective Price:\n₹47,259.18\n\n7.5% Instant Discount with Axis Bank Credit Card EMI\n\nEffective Price:\n₹48,091.00\n\n7.5% Instant Discount with Yes Credit Card EMI\n\nEffective Price:\n₹48,091.00\n\n7.5% Discount Upto 3000 with HDFC Credit Card EMI\n\nEffective Price:\n₹48,091.00\nDelivery Related\n\nChange\n\nFREE Delivery by 18th Jun\nCOD Not Available\nAdd to Cart\nBuy Now\nExtended Warranty\nProtect your purchase beyond manufacture warranty\n1 Year - resQ Care Plan (RCP) Extended Warranty - Laptop from Rs.50000 to Rs.65000\n\nExtend Warranty\n\nRCP (resQ Care Plans) presently can only be availed for purchases made at Reliance Retail network; either Online or from our Stores - subject to T & C Extended Warranty will activate only after expiry of Brand/manufacturer Warranty. Covers Screen failure, PCB, camera, hard disk crash, failure due to power supply & more Zero Service Cost 365 days support\n\n₹4,149.00\n\nMRP\n\n(Inclusive of all taxes)\n\nAdd\n\nRead more about benefits\n\n2 Year - resQ Care Plan (RCP) Extended Warranty - Laptop from Rs.50000 to Rs.65000\n\nExtend Warranty\n\nRCP (resQ Care Plans) presently can only be availed for purchases made at Reliance Retail network; either Online or from our Stores - subject to T & C Extended Warranty will activate only after expiry of Brand/manufacturer Warranty. Covers Screen failure, PCB, camera, hard disk crash, failure due to power supply & more Zero Service Cost 365 days support\n\n₹6,699.00\n\n9% OFF\n\nMRP\n\n₹7,443.00\n\n(Inclusive of all taxes)\n\nAdd\n\nRead more about benefits\n\n3 Year - resQ Care Plan (RCP) Extended Warranty - Laptop from Rs.50000 to Rs.65000\n\nExtend Warranty\n\nRCP (resQ Care Plans) presently can only be availed for purchases made at Reliance Retail network; either Online or from our Stores - subject to T & C Extended Warranty will activate only after expiry of Brand/manufacturer Warranty. Covers Screen failure, PCB, camera, hard disk crash, failure due to power supply & more Zero Service Cost 365 days support\n\n₹10,999.00\n\n19% OFF\n\nMRP\n\n₹13,748.00\n\n(Inclusive of all taxes)\n\nAdd\n\nRead more about benefits\n\n4 Year - resQ Care Plan (RCP) Extended Warranty - Laptop from Rs.50000 to Rs.65000\n\nExtend Warranty\n\nRCP (resQ Care Plans) presently can only be availed for purchases made at Reliance Retail network; either Online or from our Stores - subject to T & C Extended Warranty will activate only after expiry of Brand/manufacturer Warranty. Covers Screen failure, PCB, camera, hard disk crash, failure due to power supply & more Zero Service Cost 365 days support\n\n₹13,499.00\n\n29% OFF\n\nMRP\n\n₹19,284.00\n\n(Inclusive of all taxes)\n\nAdd\n\nRead more about benefits\n\n1 Year - resQ Care Plan (RCP) Extended Warranty - Laptop from Rs.50000 to Rs.65000, with Battery & Adapter coverage\n\nExtend Warranty\n\nRCP (resQ Care Plans) presently can only be availed for purchases made at Reliance Retail network; either Online or from our Stores - subject to T & C Extended Warranty will activate only after expiry of Brand/manufacturer Warranty. Covers Screen failure, PCB, camera, hard disk crash, failure due to power supply & more Zero Service Cost 365 days support\n\n₹5,669.00\n\nMRP\n\n(Inclusive of all taxes)\n\nAdd\n\nRead more about benefits\n\nKey Features\nProcessor: Intel Core-i5 1235U\nRAM: 8 GB\nInternal Storage: 512 GB\nStorage Type: SSD\nSee More\nNotice any issues? Report here\nDescription\n \n\n\n\n\n\n\n\n\n\n*This Dell Inspiron 15 Laptop images is for illustration purpose only. Actual image may vary.\n",
      "structured_data": {
        "brand": "Dell",
        "specifications": {
          "Item Code": "494421868",
          "Brand": "Dell",
          "Series": "Inspiron 15",
          "Model": "3520",
          "Colour": "Carbon Black",
          "Laptop Type": "Windows Laptop",
          "Aspect Ratio": "16:09",
          "Display Type": "Full HD",
          "Screen Size (Diagonal)": "39.62 cm - 15.6 inch",
          "Expandable Memory": "32 GB",
          "Graphic Card Memory": "Shared",
          "Graphics Card - Brand": "Intel",
          "Memory (RAM)": "8 GB",
          "Memory Details": "DDR4",
          "Processor": "Intel Core-i5 1235U",
          "Storage Type": "SSD",
          "Storage Capacity": "512 GB",
          "Core Type": "Core i5",
          "Processor Brand": "Intel",
          "Processor Model Number": "i5-1235U",
          "Processor Speed": "3.30 Ghz",
          "Processor Family": "Intel Core i5",
          "Graphics Card Model": "Integrated",
          "Graphics Card Series": "Integrated",
          "Audio Jack": "Yes",
          "Bluetooth": "Yes",
          "Bluetooth Version": "v5.0",
          "HDMI": "Yes",
          "Microphone (Input)": "Yes",
          "No. Of USB Ports": "3",
          "Operating System": "Windows 11",
          "Operating System Type": "Windows",
          "Speaker Type": "Tuned",
          "Battery Cell": "3 Cell",
          "Battery Run Time": "Upto 4 Hrs",
          "Battery Type": "Lithium Ion (Li-Ion)",
          "Included Software": "Office H&S 2021",
          "Warranty": "1 Year",
          "In The Box": "Adaptor",
          "Customer Care Address": "Reliance Digital, Reliance Retail Limited, 3rd Floor, Court House, Lokmanya Tilak Marg, Dhobi Talao, See More",
          "Customer Care Phone": "1800-889-1055",
          "Country Of Origin": "China",
          "Customer Care Email": "reliancedigital@ril.com",
          "Name And Address Of Packer": "NA",
          "Name And Address Of Importer": "Dell International Services India Pvt Ltd, Divyasree Greens, Kormangala Inner Ring Road, Domlur Post See More",
          "Net Weight": "2.87 kg",
          "Commodity Name": "Laptop",
          "Item Length": "23.5 cm",
          "Item Width": "35.8 cm",
          "Item Height": "1.9 cm",
          "Net Quantity": "1 N",
          "Month And Year Of Commodity First Manufactured/Imported/Packed": "June'2024",
          "Name Of Seller": "Reliance Retail Ltd.",
          "Name And Address Of Manufacturer": "NA",
          "Name And Address Of Marketed By": "Dell International Services India Pvt Ltd, Divyasree Greens, Kormangala Inner Ring Road, Domlur Post See More"
        }
      },
      "price": "₹65,867.00",
      "product_url": "https://www.reliancedigital.in/product/dell-inspiron-15-3520-notebook-laptop-intel-core-i5-1235u8-gb512-gb-ssdintegrated-graphicswindows-11msofhd-3962-cm-156-inch-lyelnx-7891418"
    },
    {
      "title": "Asus NK331W Vivobook Go Laptop (AMD Ryzen 3 7320U/8GB/1TB SSD/AMD Radeon Graphics/Windows 11 Home/FHD), 35.56 cm (14.0 inch)",
      "primary_price": "₹51,990.00",
      "rating": "4.2",
      "url": "https://www.reliancedigital.in/product/asus-nk331w-vivobook-go-laptop-amd-ryzen-3-7320u8gb1tb-ssdamd-radeon-graphicswindows-11-homefhd-3556-cm-140-inch-ln1unv-7534171",
      "source_page": "https://www.reliancedigital.in/products?q=laptops&page_no=1&page_size=12&page_type=number",
      "description": "Asus NK331W Vivobook Go Laptop (AMD Ryzen 3 7320U&#x2F;8GB&#x2F;1TB SSD&#x2F;AMD Radeon Graphics&#x2F;Windows 11 Home&#x2F;FHD), 35.56 cm (14.0 inch)",
      "content_excerpt": "Orders\nContact us\nResource Center\nFind a store\n400001 - Mumbai\nCart\nWishlist\nLogin\nAir Conditioners\nLaptops\nMobiles\nTelevisions\nAudio\nTablets\nWashing Machines\nAir Coolers\nSmart Wearables\nSmall Appliances\nRefrigerators\nAll Categories\nAsus NK331W Vivobook Go Laptop (AMD Ryzen 3 7320U/8GB/1TB SSD/AMD Radeon Graphics/Windows 11 Home/FHD), 35.56 cm (14.0 inch)\n₹30,591.00\nSimilar Products\nNotify Me\nProduct Info\nDelivery Related\nKey Features\nDescription\nSpecifications\nCustomer Reviews\nHome Page\nHigh End Laptops\nAsus NK331W Vivobook Go Laptop (AMD Ryzen 3 7320U/...\nRead Return Policy\nManufacturer Warranty 1 Year\nFree Shipping\n\nCurrently unavailable online. Visit nearest store.\nStore Locator\n\nLIMITED_TIME_OFFER\nCompare\nAsus NK331W Vivobook Go Laptop (AMD Ryzen 3 7320U/8GB/1TB SSD/AMD Radeon Graphics/Windows 11 Home/FHD), 35.56 cm (14.0 inch)\n4.2\n(31 Ratings & 3 Reviews)\nDeal Price\n₹30,591.00\nOffer Price\n₹42,990.00\nMRP ₹51,990.00 (Inclusive of all taxes)41% OFF\n₹27,532.00\nwith all applicable\nOffers\nPayment Offers\nEMI Offers\nView All\n\n₹1,922.83/18m\n\nAXIS BANK CREDIT CARD - Standard EMI\n\nEffective Price:\n₹28,296.67\n\n₹1,922.83/18m\n\nYES BANK CREDIT CARD - Standard EMI\n\nEffective Price:\n₹28,296.67\n\n₹2,775.54/12m\n\nHDFC BANK CREDIT CARD - Standard EMI\n\nEffective Price:\n₹28,296.67\n\n₹1,922.69/18m\n\nICICI BANK CREDIT CARD - Standard EMI\n\nEffective Price:\n₹29,061.45\n\n₹1,922.83/18m\n\nIDFC BANK CREDIT CARD - Standard EMI\n\nAt selling price:\n₹30,591.00\nBank Offers\nView All\n\n10% Instant Discount with Punjab National Bank Credit Card\n\nEffective Price:\n₹27,531.90\n\n7.5% Instant Discount with Axis Bank Credit Card EMI\n\nEffective Price:\n₹28,296.67\n\n7.5% Instant Discount with Yes Credit Card EMI\n\nEffective Price:\n₹28,296.67\n\n7.5% Instant discount up to Rs 7,500 with IDFC Credit Card EMI\n\nEffective Price:\n₹28,296.67\n\n7.5% Discount Upto 3000 with HDFC Credit Card EMI\n\nEffective Price:\n₹28,296.67\nDelivery Related\n\nChange\n\nSimilar Products\nNotify Me\nExtended Warranty\nProtect your purchase beyond manufacture warranty\n1 Year - resQ Care Plan (RCP) Extended Warranty - Laptop from Rs.40000 to Rs.50000\n\nExtend Warranty\n\nRCP (resQ Care Plans) presently can only be availed for purchases made at Reliance Retail network; either Online or from our Stores - subject to T & C Extended Warranty will activate only after expiry of Brand/manufacturer Warranty. Covers Screen failure, PCB, camera, hard disk crash, failure due to power supply & more Zero Service Cost 365 days support\n\n₹3,249.00\n\nMRP\n\n(Inclusive of all taxes)\n\nAdd\n\nRead more about benefits\n\n2 Year - resQ Care Plan (RCP) Extended Warranty - Laptop from Rs.40000 to Rs.50000\n\nExtend Warranty\n\nRCP (resQ Care Plans) presently can only be availed for purchases made at Reliance Retail network; either Online or from our Stores - subject to T & C Extended Warranty will activate only after expiry of Brand/manufacturer Warranty. Covers Screen failure, PCB, camera, hard disk crash, failure due to power supply & more Zero Service Cost 365 days support\n\n₹5,399.00\n\n9% OFF\n\nMRP\n\n₹5,998.00\n\n(Inclusive of all taxes)\n\nAdd\n\nRead more about benefits\n\n3 Year - resQ Care Plan (RCP) Extended Warranty - Laptop from Rs.40000 to Rs.50000\n\nExtend Warranty\n\nRCP (resQ Care Plans) presently can only be availed for purchases made at Reliance Retail network; either Online or from our Stores - subject to T & C Extended Warranty will activate only after expiry of Brand/manufacturer Warranty. Covers Screen failure, PCB, camera, hard disk crash, failure due to power supply & more Zero Service Cost 365 days support\n\n₹8,599.00\n\n19% OFF\n\nMRP\n\n₹10,748.00\n\n(Inclusive of all taxes)\n\nAdd\n\nRead more about benefits\n\n4 Year - resQ Care Plan (RCP) Extended Warranty - Laptop from Rs.40000 to Rs.50000\n\nExtend Warranty\n\nRCP (resQ Care Plans) presently can only be availed for purchases made at Reliance Retail network; either Online or from our Stores - subject to T & C Extended Warranty will activate only after expiry of Brand/manufacturer Warranty. Covers Screen failure, PCB, camera, hard disk crash, failure due to power supply & more Zero Service Cost 365 days support\n\n₹10,549.00\n\n30% OFF\n\nMRP\n\n₹15,070.00\n\n(Inclusive of all taxes)\n\nAdd\n\nRead more about benefits\n\n1 Year - resQ Care Plan (RCP) Extended Warranty - Laptop from Rs.40000 to Rs.50000, with Battery & Adapter coverage\n\nExtend Warranty\n\nRCP (resQ Care Plans) presently can only be availed for purchases made at Reliance Retail network; either Online or from our Stores - subject to T & C Extended Warranty will activate only after expiry of Brand/manufacturer Warranty. Covers Screen failure, PCB, camera, hard disk crash, failure due to power supply & more Zero Service Cost 365 days support\n\n₹4,499.00\n\nMRP\n\n(Inclusive of all taxes)\n\nAdd\n\nRead more about benefits\n\nKey Features\nProcessor: AMD Ryzen 3 7320U\nRAM: 8GB\nInternal Storage: 1TB SSD\nStorage Type: SSD\nSee More\nNotice any issues? Report here\nDescription\nAsus NK331W Vivobook Go Laptop (AMD Ryzen 3 7320U/8GB/1TB SSD/AMD Radeon Graphics/Windows",
      "structured_data": {
        "brand": "Asus",
        "specifications": {
          "Item Code": "494267920",
          "Brand": "Asus",
          "Series": "Vivobook Go",
          "Model": "E1404FA-NK331W",
          "Colour": "Cool Silver",
          "Laptop Type": "Windows Laptop",
          "Aspect Ratio": "16:9",
          "Display Type": "Full HD",
          "Screen Resolution": "1920 x 1080 - FHD",
          "Screen Size (Diagonal)": "35.56 cm - 14.0 inch",
          "Cache Memory": "4MB",
          "Graphics Card - Brand": "AMD",
          "Graphics Card - Sub-Brand": "Radeon",
          "Memory (RAM)": "8 GB",
          "Memory Details": "8GB LPDDR5",
          "Processor": "Turbo Frequency : Up to 4.1 GHz",
          "Storage Type": "SSD",
          "Storage Capacity": "1 TB",
          "Processor Brand": "AMD",
          "Processor Core": "Quad-core",
          "Processor Model Number": "R3-7320U",
          "Processor Speed": "Turbo Frequency : Up to 4.1 GHz",
          "Processor Family": "AMD Ryzen 3",
          "Graphics Card Series": "Integrated",
          "Audio Jack": "3.5 mm",
          "Bluetooth": "Yes",
          "Bluetooth Version": "v5.3",
          "HDMI": "Yes",
          "No. Of USB Ports": "4",
          "Operating System": "Windows 11",
          "Operating System Type": "Windows",
          "Web Camera": "720 P",
          "Battery Cell": "3 Cell",
          "Warranty": "1 Year",
          "Customer Care Address": "Reliance Digital, Reliance Retail Limited, 3rd Floor, Court House, Lokmanya Tilak Marg, Dhobi Talao, See More",
          "Customer Care Phone": "1800-889-1055",
          "Country Of Origin": "China",
          "Customer Care Email": "reliancedigital@ril.com",
          "Name And Address Of Packer": "NA",
          "Name And Address Of Importer": "ASUS INDIA PRIVATE LIMITED, 402, Supreme chambers, 17/18, Shah Industrial Estate, Veer Desai Road, A See More",
          "Net Weight": "3.5 kg",
          "Commodity Name": "Laptop",
          "Item Length": "21.3 cm",
          "Item Width": "32.4 cm",
          "Item Height": "1.79 cm",
          "Net Quantity": "1 N",
          "Month And Year Of Commodity First Manufactured/Imported/Packed": "June' 2023",
          "Name Of Seller": "Reliance Retail Ltd.",
          "Name And Address Of Manufacturer": "NA",
          "Name And Address Of Marketed By": "ASUS INDIA PRIVATE LIMITED, 402, Supreme chambers, 17/18, Shah Industrial Estate, Veer Desai Road, A See More"
        }
      },
      "price": "₹51,990.00",
      "product_url": "https://www.reliancedigital.in/product/asus-nk331w-vivobook-go-laptop-amd-ryzen-3-7320u8gb1tb-ssdamd-radeon-graphicswindows-11-homefhd-3556-cm-140-inch-ln1unv-7534171"
    }
  ],
  "fields": {
    "source": "Browser planner fallback",
    "goal": "Use visible browser automation to satisfy the user request: Compare 3 laptops under 80000 INR using https://www.reliancedigital.in/. Use real browser automation: search, apply a filter or sort, open at least three detail pages, extract title, price, rating, specs, and URL, then create a structured comparison table plus replay summary.. Search, open relevant pages, and extract requested records with source URLs."
  },
  "browser_path": "deterministic",
  "browser_turns": 6,
  "action_count": 6,
  "notes": "Structured browser records were parsed directly from Browser output."
}
```

## Final Comparison Table
| title | primary_price | price | rating | url | product_url |
| --- | --- | --- | --- | --- | --- |
| HP 15 15-fd0221TU Standard Laptop (Intel Core i5-1334U/16 GB/512 GB SSD/Intel Iris Xe Graphics/Windows 11 Home/Microsoft Office/Full HD), 39.62 cm - 15.6 inch, Natural Silver | ₹73,919.00 | ₹73,919.00 | 0 | https://www.reliancedigital.in/product/hp-15-15-fd0221tu-standard-laptop-intel-core-i5-1334u16-gb512-gb-ssdintel-iris-xe-graphicswindows-11-homemicrosoft-officefull-hd-3962-cm-156-inch-natural-silver-m36y83-8706608 | https://www.reliancedigital.in/product/hp-15-15-fd0221tu-standard-laptop-intel-core-i5-1334u16-gb512-gb-ssdintel-iris-xe-graphicswindows-11-homemicrosoft-officefull-hd-3962-cm-156-inch-natural-silver-m36y83-8706608 |
| Dell Inspiron 15 3520 Notebook Laptop (Intel Core-i5 1235U/8 GB/512 GB SSD/Integrated Graphics/Windows 11/MSO/FHD), 39.62 cm (15.6 inch) | ₹65,867.00 | ₹65,867.00 | 5 | https://www.reliancedigital.in/product/dell-inspiron-15-3520-notebook-laptop-intel-core-i5-1235u8-gb512-gb-ssdintegrated-graphicswindows-11msofhd-3962-cm-156-inch-lyelnx-7891418 | https://www.reliancedigital.in/product/dell-inspiron-15-3520-notebook-laptop-intel-core-i5-1235u8-gb512-gb-ssdintegrated-graphicswindows-11msofhd-3962-cm-156-inch-lyelnx-7891418 |
| Asus NK331W Vivobook Go Laptop (AMD Ryzen 3 7320U/8GB/1TB SSD/AMD Radeon Graphics/Windows 11 Home/FHD), 35.56 cm (14.0 inch) | ₹51,990.00 | ₹51,990.00 | 4.2 | https://www.reliancedigital.in/product/asus-nk331w-vivobook-go-laptop-amd-ryzen-3-7320u8gb1tb-ssdamd-radeon-graphicswindows-11-homefhd-3556-cm-140-inch-ln1unv-7534171 | https://www.reliancedigital.in/product/asus-nk331w-vivobook-go-laptop-amd-ryzen-3-7320u8gb1tb-ssdamd-radeon-graphicswindows-11-homefhd-3556-cm-140-inch-ln1unv-7534171 |

Replay summary: path `deterministic`, 6 browser turns, 6 recorded actions.

Validation: pass — found 3 structured item(s), all parsed prices are ≤80000.

## Turn Count And Cost Summary
- nodes_executed: 6
- browser_turns: 6
```json
{
  "planner": [
    {
      "agent": "planner",
      "provider": "cerebras",
      "calls": 1,
      "in_tok": 0,
      "out_tok": 0,
      "total_latency_ms": 581,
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
      "total_latency_ms": 426,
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
      "total_latency_ms": 1273,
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