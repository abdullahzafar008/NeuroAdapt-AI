# NeuroAdapt AI chalane aur train karne ka tareeqa

## 1. Windows par app kholna

1. [GitHub Release v0.2.0](https://github.com/abdullahzafar008/NeuroAdapt-AI/releases/tag/v0.2.0) kholein. Private repository ke liye pehle apne GitHub account mein sign in karein.
2. **Assets** mein **NeuroAdapt-AI-Portable.exe** download karein. Is file ko chalane ke liye Python ya terminal ki zaroorat nahin. Source code ZIP mein EXE shamil nahin hoti.
3. Download mukammal hone par file double-click karein. Pehli baar files khulne mein kuch waqt lag sakta hai. Yeh unsigned preview hai. Agar Windows file block kare to source aur SHA256.txt verify karwayen. Security settings band na karein.
4. Agar Start menu shortcut chahiye to **NeuroAdapt-AI-Setup.exe** doosra option hai. Dono download karna zaroori nahin. Interactive installation ko clean Windows machine par abhi verify karna baqi hai.

## 2. Pehli training bina personal data ke

1. **Explore demonstration mode** dabayen. Upar **DEMONSTRATION MODE — SYNTHETIC DATA** nazar aana chahiye. Is mode mein aapka keyboard ya mouse monitor nahin hota.
2. **Open model training** ya sidebar se **Model Training** kholein. Agar research pages chhupe hain to **Settings** mein simplified mode band karke **Save preferences** dabayen.
3. Study ka naam likhein, misal ke taur par *Demo 01*. Seed **42** aur paanchon features selected rehne dein.
4. **Run comparison** ek baar dabayen. Upar chalne wale model ka naam aayega. App pehli 96 demo sessions se seekhegi aur aakhri 24 par check karegi.
5. **Model Comparison** mein dropdown se **Forest** ya **Logistic** chunain. **Macro F1** har class ko barabar ahmiyat deta hai. Confusion matrix mein row asal rating aur column model ka andaza hai.
6. **Explain latest session** dabayen. App latest session ka andaza aur har feature ko training median se badalne ka asar dikhati hai. **Set active version** se pasandeeda model yaad rahega. Is se live monitoring shuru nahin hoti.
7. **Export metrics** se JSON save karein. **Reports → Save session and evaluation PDF** se demonstration report banayen. Yeh sirf software test hai, insani workload ki accuracy ka saboot nahin.

![Demo model comparison](Screenshots/Results.png)

## 3. Apna personal model banana

1. **Profiles → Create a local profile** mein chhota alias dein. Demo ke records is profile mein nahin aayenge.
2. **Privacy** mein sirf woh sensors tick karein jin ki aap ijazat dena chahte hain. Exclusions ke liye executable names likhein, jaise *notepad.exe, chrome.exe*. Consent parh kar **Save consent and choose activity** dabayen. Sab sensors band hon to sirf timer chalta hai.
3. **Overview** mein activity chun kar **Start session** dabayen. Collection doosri applications mein bhi chal sakti hai. Password ya private kaam se pehle **Pause session** dabayen.
4. Kam az kam 60 seconds ka unpaused kaam karein. **End & rate** par 1 se 5 tak sachchi rating dein. Rating dena optional hai. Training ke liye rated rows chahiye.
5. Alag alag asal sessions jama karein. **Sessions** mein duration, rating aur Use dekhain. **Details** se missing measures check karein.
6. Kam az kam **30 usable sessions** chahiye. Rating 1–2 Low, 3 Moderate, 4–5 High hai. Pehli 80% rows mein har class ki kam az kam 4 misaalein aur aakhri 20% mein har class ki kam az kam 1 misaal honi chahiye. Sirf 30 rows hona kaafi nahin.
7. **Model Training** mein wohi features select karein jo data mein mojood hain. Agar sirf mouse enable kiya tha to keyboard aur window features hata dein. Reading mein key press na ho to Backspaces/key missing ho sakta hai.
8. **Run comparison** dabayen. Agar data kam ho to aur asli sessions jama karein. Training chalane ke liye jhooti ratings mat banayen.
9. **Model Comparison** se results samjhein. Har naya run manually shuru hota hai. Purani rating ya inclusion badalne aur record delete karne se saved models clear ho sakte hain. Zaroori results pehle save kar lein.
10. **Settings → Create private backup** se backup lein. Personal CSV, notes, backups aur reports GitHub par upload na karein. Restore ke baad sensor consent dobara dena hoga.

## 4. Agar source code se chalana ho

Windows x64 par Python 3.12 aur Python launcher install karein. ZIP extract karke **SETUP.bat** double-click karein. Dependencies ke liye pehli baar internet chahiye. Setup complete hone par **START.bat** kholein. **RUN_TESTS.bat** se temporary test profiles par tests chalte hain. Results **Test-Reports/tests.log** mein milte hain.

[English instructions](START-HERE.md) · [Research protocol](Research/Protocol.md) · [Known limitations](KNOWN_LIMITATIONS.md)
