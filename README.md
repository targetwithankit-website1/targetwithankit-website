# Target with Ankit — वेबसाइट (targetwithankit.com)

## यह कैसे काम करती है
- वेबसाइट की सारी सामग्री `data/` फ़ोल्डर में है:
  - `data/ca/` — करंट अफेयर्स (हर ख़बर की अलग फ़ाइल)
  - `data/vacancies/` — सरकारी नौकरी / भर्ती सूचनाएँ
  - `data/courses.json`, `data/tests.json` — होम पेज के बैच व टेस्ट सीरीज़
  - `data/quiz.json`, `data/pyq.json` — क्विज़ और PYQ
- `data/` में कुछ भी बदलते ही GitHub Actions (`.github/workflows/deploy.yml`) वेबसाइट दोबारा बनाकर 2–3 मिनट में लाइव कर देता है।
- डिज़ाइन व पेज बनाने का कोड: `src/` और `tools/build.py`।

## एडमिन पैनल
1. https://app.pagescms.org खोलें और GitHub से लॉगिन करें।
2. इस रिपॉज़िटरी को चुनें (पहली बार Pages CMS ऐप को इस रिपॉज़िटरी की अनुमति दें)।
3. बाईं ओर से विषय चुनें, बदलाव करें और Save दबाएँ।

वेबसाइट पर गाइड: https://targetwithankit.com/admin.html

## पहली बार सेटअप (एक बार)
1. रिपॉज़िटरी → Settings → Pages → Source: **GitHub Actions**।
2. Custom domain: `targetwithankit.com` लिखें, फिर "Enforce HTTPS" चालू करें।
3. GoDaddy → DNS में:
   - `A` रिकॉर्ड, नाम `@`, मान: `185.199.108.153`, `185.199.109.153`, `185.199.110.153`, `185.199.111.153` (चारों)
   - `CNAME` रिकॉर्ड, नाम `www`, मान: `<आपका-github-username>.github.io`
   - `app` वाला रिकॉर्ड (Appx) **न छेड़ें**।

## कंप्यूटर पर बनाकर देखना (वैकल्पिक)
```
python3 tools/build.py   # site/ फ़ोल्डर में पूरी वेबसाइट बन जाएगी
```
