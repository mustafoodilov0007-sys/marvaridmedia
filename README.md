# 💎 Marvarid Media — premium kino bot

Tarjima kinolar, multfilmlar va musiqalar uchun to'liq tayyor Telegram bot: rangli (premium) tugmalar,
bot ichidagi **🌐 sayt** (Mini App), majburiy obuna, raqamli qidiruv, seriallar, premium emoji,
donat va Premium sotish tizimi.

Bot **faqat Python** bilan ishlaydi — hech qanday qo'shimcha kutubxona o'rnatish shart emas.

---

## 🚀 Ishga tushirish (3 qadam)

### 1-qadam. Botni kanalga admin qiling (majburiy!)
Telegram → **@tarjimakino_va_multfilimlar** kanali → ✏️ Tahrirlash → **Administratorlar** →
**Admin qo'shish** → botingizni qidiring → quyidagi huquqlarni yoqing:
- ✅ Xabarlarni joylash (kanalga e'lon qilish uchun)
- ✅ Havola orqali taklif qilish (zayavkali kanallar uchun)

> Bot kanalda admin bo'lmasa, majburiy obunani tekshira olmaydi. Bot buni o'zi aniqlab, admin panelda ogohlantiradi.

### 2-qadam. Python o'rnating (bir marta)
**Windows:** https://www.python.org/downloads/ → «Download Python 3» → o'rnatish oynasida
**«Add python.exe to PATH»** belgisini albatta qo'ying.

### 3-qadam. Botni ishga tushiring
- **Windows:** papkani oching va **`start.bat`** faylini ikki marta bosing.
  Qora oynada `✅ Bot ishga tushdi` yozuvi chiqsa — tayyor. **Oynani yopmang.**
- **Linux server:** `bash start.sh` (yoki `python3 bot.py`).

So'ng Telegram'da botga **/start** yozing — siz admin bo'lganingiz uchun menyuda
**👨‍💻 Admin panel** tugmasi bo'ladi (yoki **/admin** buyrug'i).

> ⚠️ Kompyuterda ishga tushirilsa, bot faqat kompyuter yoniq va oyna ochiq paytda ishlaydi.
> 24/7 ishlashi uchun serverga joylang (pastda yo'riqnoma bor).

Sozlamalar **`.env`** faylida (namuna: `.env.example`): token, adminlar (`ADMINS`), majburiy kanal va karta raqami.
`.env` GitHub'ga yuklanmaydi (`.gitignore`); Railway'da shu qiymatlar **Variables** bo'limiga yoziladi.
**`.env` faylini hech kimga bermang** — unda bot tokeni bor. Token begona qo'lga tushsa:
@BotFather → `/revoke` → yangi tokenni `.env` dagi `BOT_TOKEN` ga yozing.

---

## ✨ Foydalanuvchi imkoniyatlari

| | |
|---|---|
| 🌐 **Sayt** | Bot ichida ochiladigan sayt: 🎬 Kinolar, 🧸 Multfilmlar, 🎵 Musiqalar bo'limlari, qidiruv, Yangi/Top. Tanlansa — bot chatga yuboradi |
| 🔢 **Kod bo'yicha** | Kino kodini yuborsa — kino darhol keladi |
| 🎞 **Kino yilingiz** | `/yil` — shu yilda nechta kino ko'rgani, sevimli janrlari, 3 ta posteri va «unvoni» bilan Stories formatidagi kartochka. Do'stlarga ulashish tugmasi referal havola bilan keladi (do'sti kirsa, ikkalasiga Premium sovg'a) |
| 🔎 **Nom bo'yicha** | `1. 2. 3. …` ro'yxat chiqadi, pastda **raqamli tugmalar** — raqam bosilsa o'sha kino keladi |
| 🔤 Aqlli qidiruv | Lotin/kirill, `o'`/`oʻ`, katta-kichik harf farqi yo'q; xato yozilsa ham («avatr») topadi |
| 📺 Seriallar | Qismlar ro'yxati (poster bilan), kino ostida `⬅️ 1-qism · 📋 Qismlar · 3-qism ➡️` |
| 📱 Pastki menyu | 🔎 Qidirish · 🎲 Tasodifiy · 🎬 Kinolar · 📺 Seriallar · 🧸 Multfilmlar · ▶️ Davom etish · 🔖 Saqlanganlar · 🎯 Siz uchun |
| ▶️ Davom etish | `/davom` — yangi qismi chiqqan seriallar birinchi, keyin oxirgi ko'rilganlar («▶️ 5-qism» bilan) |
| 🎯 Siz uchun | `/sizuchun` — ko'rgan va yoqtirgan janrlarga mos, hali ko'rilmagan kinolar (tarix bo'lmasa — hozir ommabop) |
| 🔥 🆕 🎲 | Top, yangi va tasodifiy kinolar |
| 📤 Ulashish | Do'stiga havola yuboradi — havola bosilsa kino to'g'ridan-to'g'ri ochiladi |
| 🔗 Deep link | `t.me/BOTINGIZ?start=15` — obunadan o'tgach 15-kodli kino avtomatik keladi |
| 💝 Qo'llab-quvvatlash | Karta (bir bosishda nusxalanadi) + chek yuborish, yoki Telegram Stars |
| 💎 Premium | Tarif tanlash, karta yoki Stars orqali to'lov |
| ✍️ Murojaat | Adminlarga yozish, kino so'rash — admin bot orqali javob qaytaradi |

**Premium dizayn:** obuna oynasida qizil «➕ Obuna bo'lish» (obuna bo'lgan kanal — yashil «✅»)
va ko'k «🔄 Tekshirish» tugmalari, ro'yxatlarda ko'k raqamlar, yashil ⬅️ ➡️ va qizil ❌ —
Telegram'ning yangi rangli tugmalari. Eski Telegram versiyalarida tugmalar oddiy rangda ko'rinadi.

---

## 👨‍💻 Admin panel

### 🎬 Kino qo'shish
1. **Video** yoki **fayl** yuboring (kanaldan forward qilsangiz ham bo'ladi).
2. Bot so'raydi: **🎬 Kino** yoki **🧸 Multfilm** — tanlang (saytda va menyuda shu bo'limda chiqadi).
   Musiqa — alohida **🎵 Musiqa qo'shish** bo'limida (audio yuborilsa bot o'zi o'sha yerga o'tkazadi).
3. **Kod** yuboring (yoki «🆕 Avtomatik kod» tugmasi).
4. **Nomi** → 5. **Ma'lumot** (janr, yil, til; o'tkazib yuborsa bo'ladi) → 6. **Poster** (ixtiyoriy).
7. **✅ Saqlash** yoki **💎 Premium kino sifatida saqlash**.

Saqlangach: **📢 Kanalga e'lon qilish** — kanalga poster + ma'lumot + yashil «🎬 Tomosha qilish» tugmali post joylanadi.

💡 **Tezkor usul:** hech qanday bo'limga kirmasdan botga video yuboring (yoki forward qiling) — bot turini
(kino/multfilm) so'raydi. Audio yuborsangiz — avtomatik 🎵 Musiqa bo'lib qo'shiladi.

Eski kinolar yangilanishdan keyin avtomatik **🎬 Kino** turida qoladi. Turini o'zgartirish:
**🗑️ Kino o'chirish** → kod → **🏷 Turini o'zgartirish**.

### 📺 Serial qo'shish
1-qismni oddiy kino kabi qo'shing → **«➕ Keyingi qismni qo'shish»** → qolgan qismlarni ketma-ket
yuboring (birdaniga forward qilsa ham bo'ladi) — avtomatik 2-, 3-, 4-qism bo'lib saqlanadi → **🏁 Tugatish**.
Band kodni yuborsangiz ham bot o'sha kinoga qism qo'shishni taklif qiladi.

**Saytda serial sahifasi:** qismlar 10 tadan guruhlanadi (1–10, 11–20…), 12 tadan ko'p qismli serialda «Qismga o'tish» maydoni va «Davom etish» tugmasi chiqadi.
Sarlavha yonida «Davom etmoqda» / «Tugagan» belgisi ko'rinadi: kinoni sayt orqali tahrirlashda **«Serial holati»** ni tanlang
(«Avtomatik» — yil oralig'i yozilgan bo'lsa, masalan 2012–2015, «Tugagan» deb olinadi).

### 🎵 Musiqa qo'shish (birdaniga ko'p)
Admin paneldagi **🎵 Musiqa qo'shish** → 10, 20, 50 ta musiqani birdaniga tashlang (yoki kanaldan forward qiling)
→ **🏁 Tugatish**. Har biri avtomatik saqlanadi:
- **Nomi** — fayldagi ijrochi va qo'shiq nomi, bo'lmasa fayl nomi (`01_Shahzoda_-_Yoningdaman_(sayt.uz).mp3` → `Shahzoda - Yoningdaman`);
- qo'shiq ichida **muqova** bo'lsa — saytda rasm sifatida chiqadi;
- bazada bor qo'shiq qayta qo'shilmaydi.

**Musiqalar kodsiz** — kino/multfilm kodlari (1, 2, 3...) bilan aralashmaydi, nomi bo'yicha topiladi.
Ichki havola: `t.me/BOT?start=m5`. Turini o'zgartirish (🏷) da kino ↔ multfilm kodi saqlanadi.

### 🎞 Shorts (saytda)
**🗑️ Kino o'chirish** → kod → **🎞 Shorts qo'shish** → qisqa **video** (treyler, parcha) yoki **rasm** yuboring
(bir nechtasini ketma-ket ham bo'ladi) → **🏁 Tugatish**. Kino saqlangandan keyin chiqadigan tugma orqali ham qo'shsa bo'ladi.
Saytdagi **Shorts** bo'limida TikTok kabi tepaga surib ko'riladi, «▶ To'liq ko'rish» bosilsa bot kinoni yuboradi.
Video **20 MB** dan kichik bo'lsin (Telegram bot kattaroq faylni saytga bera olmaydi).

### ⚡️ Eski kinolarni tez ko'chirish (ommaviy qo'shish)
**🎬 Kino qo'shish → ⚡️ Ommaviy qo'shish** → kanal/guruhdan kinolarni birdaniga forward qiling.
Bot har bir post izohidan **kodni** (`Kod: 45`, `Kino kodi: 45`, `#45`) va **nomni** (birinchi qator)
o'zi oladi. Kanaldagi eski postlardagi kodlar saqlanib qoladi. Izohdagi kod band bo'lsa — o'sha kinoga
yangi qism qo'shiladi.

### 🗑️ Kino o'chirish (va tahrirlash)
Kod yoki nom yuboring → kino kartasi: butunlay o'chirish, bitta qismni o'chirish (qolganlari
qayta raqamlanadi), nom / ma'lumot / posterni o'zgartirish, Premium qilish, qism qo'shish, e'lon qilish.

### 🔗 Majburiy kanallar
Kanal **@useri**, havolasi yoki ID raqamini yuboring (yopiq kanal uchun — kanaldan postni forward qiling).
Bot kanalda admin ekanini tekshiradi, so'ng turini so'raydi:
- **Oddiy** — foydalanuvchi kanalga a'zo bo'lishi kerak;
- **📨 Zayavka** — kanalga qo'shilish so'rovini yuborishning o'zi yetarli (homiy kanallar uchun qulay);
- **🌍 Havola** (Instagram, YouTube…) — tugma sifatida ko'rinadi, obuna tekshirilmaydi.

### ✉️ Xabar yuborish
Istalgan xabarni yuboring (matn, rasm, video…) → ko'rinishini tekshiring →
**🔘 Tugma qo'shish** (`Matn - https://havola`, bir qatorda bir nechta: `A - link | B - link`) →
**🎯 Auditoriya** (hammaga / premiumsizlarga — reklama uchun / faqat premiumlarga) →
**📤 Usul** (nusxa yoki forward) → **✅ Yuborish**.

💎 **Premium emoji:** xabar matnida premium (animatsiyali) emoji ishlatsangiz, ular obunachilarga ham
shunday boradi. Tugma matni boshiga premium emoji qo'ysangiz — u tugma ikonkasiga aylanadi.
Shart: **bot egasi** (@BotFather'da botni yaratgan akkaunt) **Telegram Premium**'ga ega bo'lishi kerak.
Tekshirish uchun botga **/emoji** yozing va premium emoji yuboring — bot qaytargan emoji animatsiyali
bo'lsa, hammasi ishlayapti. Bu buyruq emoji ID raqamlarini ham ko'rsatadi. Jarayon jonli ko'rinadi, istalgan payt **⏹ To'xtatish** mumkin.
Botni bloklaganlar avtomatik belgilanadi.

### 👮 Adminlar
`.env` dagi bosh adminlar 👑 o'chirilmaydi. Yangi admin qo'shish: ID raqamini yuboring yoki
uning xabarini forward qiling (ID ni bilish uchun u botga **/id** yozsin).
Adminlarni faqat bosh adminlar qo'sha/o'chira oladi.

### ⚙️ Matnlar
Start xabari, obuna xabari, kino izohi (pastki qism), donat va premium matnlari, karta raqami,
karta egasi, e'lon kanali. Matnni yozganda qalin/kursiv/havola formatlash saqlanadi.
O'zgaruvchilar: `{name}` — foydalanuvchi ismi, `{brand}` — brend, `{bot}` — bot useri,
`{card}` — karta, `{holder}` — karta egasi. **♻️ Standart holatga qaytarish** tugmasi bor.

**🔒 Kontent himoyasi** (standart: yoqilgan) — oddiy foydalanuvchilar kinoni saqlay olmaydi va
forward qila olmaydi; Premium a'zolar va adminlar bundan mustasno. Shu yerda o'chirish mumkin.

### 💎 Premiumlar
- **📋 Tariflar** — standart: 1 oy 10 000 so'm / 50 ⭐, 3 oy 25 000 / 120 ⭐, 6 oy 45 000 / 220 ⭐,
  1 yil 80 000 / 400 ⭐. Yangi tarif: `kun narx stars`, masalan `30 10000 50`.
- **Karta orqali:** foydalanuvchi chek yuboradi → barcha adminlarga rasm bilan keladi →
  **✅ Tasdiqlash** → premium avtomatik yoqiladi (bir admin tasdiqlasa, boshqalarida ham belgilanadi).
- **⭐ Telegram Stars orqali:** to'lov avtomatik, admin aralashuvisiz yoqiladi. Qaytarish: `/refund TO'LOV_ID`.
- **🎁 Premium berish** (sovg'a) va **🚫 Premiumni olish**, **👥 Premiumlar** ro'yxati.
- Muddat tugashiga 1 kun qolganda eslatma, tugagach xabar avtomatik yuboriladi.
- Premium imtiyozlari: majburiy obunasiz kirish, 💎 premium kinolar, reklamasiz (auditoriya tanlovi),
  kinoni saqlash/ulashish.

> ℹ️ Telegram qoidalariga ko'ra bot ichida sotiladigan raqamli xizmatlar uchun rasmiy to'lov usuli —
> **Telegram Stars**. Karta orqali premium sotish bu qoidaga to'liq mos emas; xavotir bo'lsa,
> **💎 Premiumlar → 💳 Karta** tugmasi bilan o'chirib qo'yishingiz mumkin. Donat (ixtiyoriy yordam) bunga kirmaydi.

### 📊 Statistika
Foydalanuvchilar (faol, bloklagan, bugun/hafta/oy), kinolar, ko'rishlar, premium va donatlar,
top-5 kino va **❓ topilmagan so'rovlar** (qaysi kinoni qo'shish kerakligini ko'rsatadi).
**💾 Zaxira nusxa** — butun bazani fayl qilib yuboradi (haftada bir marta olib qo'ying).

---

### 🔐 Saytga kirish
Brauzerdagi mehmon **Telegram** yoki **Google** hisobi bilan kirishi mumkin («Men» sahifasi yoki izoh/baho bosilganda).
- **Telegram:** sayt bir martalik havola beradi → botda «✅ Ha, men» bosiladi → sayt o'zi kiradi. Parol yo'q, BotFather sozlamasi shart emas.
  Botdagi tasdiqlash xabarida kirish so'ralgan **IP, qurilma va vaqt** ko'rsatiladi — begona so'rovni «❌ Yo'q» bilan rad eting.
  Kirgan Telegram foydalanuvchisi kinoni to'g'ridan-to'g'ri o'z chatiga olishi, izoh yozishi va baho berishi mumkin; admin/Premium huquqlari saytda ham amal qiladi.
- **Google:** `GOOGLE_CLIENT_ID` o'rnatilsa tugma paydo bo'ladi. Google hisobi izoh yoza oladi va baho bera oladi; kinoni botga yuborish uchun Telegram havolasi ochiladi.
- Sessiya shu qurilmada 90 kun saqlanadi; «Men» → «Hisobdan chiqish».

### 🎯 «Nima ko'raman?» (saytda)
Bosh sahifadagi «🎯 Nima ko'raman?» tugmasi: kim bilan → kayfiyat → vaqt (3 bosish) → 6 ta mos kino, «Boshqa variantlar» bilan.
«Oila bilan» tanlansa qo'rqinchli/16+ kontent chiqmaydi. Kayfiyat va janr moslashi `app/picker.py` boshidagi ro'yxatlarda — shu yerda o'zgartirasiz.

### 💬 Saytdagi izohlar
Kino oynasida (Telegram orqali ochilganda) izoh qoldirish, javob berish, yoqtirish va shikoyat qilish mumkin. Brauzerdagi mehmonlar izohlarni o'qiydi.
Himoya: havola/@user taqiqlanadi (adminlarga mumkin), 20 soniyada 1 ta va soatiga 12 ta chegara, takror izoh rad etiladi, 3 ta shikoyatda izoh
avtomatik yashiriladi va bosh adminlarga xabar boradi. Moderatsiya: saytda (⋯ → o'chirish/cheklash) yoki botda «🧰 Qo'shimcha → 💬 Izohlar».

### 🖼 Poster kichik nusxalari
`requirements.txt` dagi **Pillow** o'rnatilsa (Dockerfile o'zi o'rnatadi), saytdagi posterlar 360/720 px nusxalarda beriladi — sekin internetda tez ochiladi.
O'rnatilmasa ham hamma narsa ishlaydi (asl rasm beriladi).

## 💎 Dizayn: Pearl Noir (pastki dok)

Pastki menyuda 7 bo'lim saqlangan, endi har biri o'z xarakteriga ega:
- **Suzuvchi shisha dok**, Shorts markazda (4-o'rin), ko'tarilgan medalyon ko'rinishida. Ro'yxatni pastga aylantirsangiz dok ixchamlashadi (faqat ikonkalar), tepaga aylantirsangiz qaytadi.
- **Bo'lim mikro-ranglari** (`tokens.css` → `--sec-*`): Bosh — oltin, Kino — malina, Serial — ko'k, Multik — to'q sariq, Shorts — marvarid-oq, Musiqa — binafsha, TV — qizil. Faol ikonka, indikator, bo'lim sarlavhasi shiori va sahifa tepasidagi nur shu rangda bo'ladi. `body[data-sec]` atributi `router.js` da o'rnatiladi.
- **Faol ikonkaning o'ziga xos harakati** (`motion/motion.css` → `dockIcon`), TV ustida jonli efir nuqtasi. «Harakatni kamaytirish» va Yengil rejimda o'chiriladi.
- **Kartochka:** poster ustida eng ko'pi 2 ta belgi (Premium > Yangi qism > Qismlar > Sifat > Til > Bepul), sig'magan sifat/til nom ostidagi qatorga tushadi.
- **Bosh sahifa (8 blokdan oshmaydi):** hero → 🎯 kayfiyat chiplari (bir bosishda «Nima ko'raman?» natijasi) → Davom ettiring + Kunning kinosi → Haftaning TOP'i (coverflow; 3 tadan kam bo'lsa banner + raqamli ro'yxat) → Yangi qism → bitta kontekstli banner (Premium yoki o'rnatish) → Kolleksiyalar → Siz uchun/Yangilar/Serial/Multfilm → Shorts → Musiqa + jonli TV. Maket `ui/pages-motion.js` dagi `renderHome()` da.
- **Hero (telefon):** chapga tekislangan katta sarlavha, fon poster rangidan yoritiladi (`--hc`). Katta ekran maketi o'zgarmagan.
- Yangi fayl: `app/web/css/themes/pearl-noir.css` (`_order.txt` oxirida). Yorliqlar: Bosh · Kino · Serial · Shorts · Multik · Musiqa · TV.

## 🚂 Railway'ga joylash (24/7)

Railway uchun `marvarid_kino_bot_railway` papkasidan foydalaning — unda `.env` yo'q (token GitHub'ga
chiqib ketmasligi uchun), `Dockerfile` esa bor.

1. **GitHub** → `+` → **New repository** → nomi `marvarid-kino-bot` → **Private** → **Create repository**.
2. Repozitoriy sahifasida **uploading an existing file** → papka ichidagi **hamma** fayl va `app` papkasini
   sudrab tashlang → **Commit changes**.
3. **Railway** → **New Project** → **GitHub Repository** → `marvarid-kino-bot` ni tanlang
   (birinchi marta GitHub'ga ruxsat berish so'raladi).
4. Servis → **Variables** → **Raw Editor** → quyidagini qo'ying → **Update Variables**:
   ```
   BOT_TOKEN=...
   ADMINS=111111111,222222222
   CHANNELS=https://t.me/tarjimakino_va_multfilimlar
   CARD_NUMBER=8600000000000000
   CARD_HOLDER=I.F.
   BRAND_NAME=Marvarid Media
   ```
5. **Volume (majburiy!):** loyiha maydonida bo'sh joyda o'ng tugma (yoki `Ctrl+K`) → **Volume** →
   servisni tanlang → Mount path: **`/app/data`**. Busiz har yangilanishda baza o'chib ketadi
   (bot bu holatda adminlarga ogohlantirish yuboradi).
6. Servis → **Settings** → **Restart Policy: Always**. **Serverless** o'chiq qolsin.
7. Yuqorida chiqqan **Deploy** tugmasini bosing → **Deployments → View Logs** da
   `✅ Bot ishga tushdi` chiqishi kerak.

⚠️ Bir token bilan faqat **bitta** nusxa ishlashi kerak — Railway'da ishga tushgach, kompyuterdagi
`start.bat` oynasini yoping. Kodni yangilash: GitHub'ga yangi fayllarni yuklang — Railway o'zi qayta joylaydi,
baza Volume'da saqlanib qoladi.

## 🌐 Saytni (Mini App) yoqish

Sayt bot bilan birga ishlaydi, alohida hosting kerak emas. Faqat bot **HTTPS manzilga** ega bo'lishi kerak:

- **Railway:** servis → **Settings → Networking → Generate Domain** (port so'ralsa: `8080`).
  Railway `PORT` va `RAILWAY_PUBLIC_DOMAIN` ni o'zi qo'yadi — boshqa hech narsa shart emas. Qayta Deploy.
- **VPS:** domen + HTTPS (masalan nginx/Caddy) orqali `PORT` ga yo'naltiring va `.env` ga yozing:
  `WEBAPP_URL=https://sayt.domen.uz` va `PORT=8080`.
- **Kompyuter (start.bat):** HTTPS manzil bo'lmagani uchun sayt o'chiq turadi, bot esa odatdagidek ishlaydi.

Yoqilgach logda `🌐 Sayt ishga tushdi` chiqadi, foydalanuvchi menyusida **🌐 Sayt** tugmasi va
**/sayt** buyrug'i paydo bo'ladi. Saytda majburiy obuna va Premium qoidalari botdagidek ishlaydi.

## 📱 Android ilova

`android/` papkasida — saytni ochadigan Android ilova (katalog, Shorts, qidiruv; «Ko'rish» bosilsa
Telegram'da bot ochiladi va kinoni yuboradi). Kod GitHub'ga yuklanganda **GitHub Actions** APK'ni o'zi yig'adi:
**GitHub → Releases → android-latest → MarvaridMedia.apk**.

- Imzo kaliti GitHub Secrets'da bo'lsa (`KEYSTORE_BASE64`, `KEYSTORE_PASSWORD`, `KEY_ALIAS`, `KEY_PASSWORD`) —
  imzolangan APK chiqadi (yangilanishlar ustidan o'rnatiladi). Bo'lmasa — sinov (debug) APK.
- Sayt manzili: `android/app/build.gradle.kts` dagi `siteUrl`.
- Ikonka (512px): `android/play/icon-512.png`.
- Sayt Telegram'dan tashqarida (ilova yoki brauzer) mehmon rejimida ishlaydi: `/pub/...` API.

## 🔄 Botni yangilash (yangi versiya kelganda)

Yangilanish arxivida `.env` bo'lmaydi — tokeningiz va bazangiz o'zgarmaydi.

- **Railway:** GitHub'dagi repozitoriy → **Add file → Upload files** → yangi papka ichidagi hamma narsani
  sudrab tashlang → **Commit changes**. Railway 1–2 daqiqada o'zi qayta joylaydi, kinolar Volume'da saqlanib qoladi.
- **Kompyuter:** `start.bat` oynasini yoping → yangi fayllarni eski papkaga nusxalang («Almashtirish») →
  `start.bat` ni qayta ishga tushiring.

So'ng Telegram'da **/start** (adminlar **/admin**) bosing — yangi menyu chiqadi.

## 🖥 Boshqa serverga joylash (VPS)

Istalgan Linux VPS'da (Python 3.8+ bor):

```bash
# fayllarni serverga yuklang, masalan /root/marvarid_kino_bot
cd /root/marvarid_kino_bot
python3 bot.py        # sinab ko'rish (Ctrl+C — to'xtatish)
```

Doimiy ishlashi uchun `/etc/systemd/system/marvarid.service` fayli:

```ini
[Unit]
Description=Marvarid Media kino bot
After=network-online.target

[Service]
WorkingDirectory=/root/marvarid_kino_bot
ExecStart=/usr/bin/python3 bot.py
Restart=always
RestartSec=10
RestartPreventExitStatus=2

[Install]
WantedBy=multi-user.target
```

```bash
systemctl daemon-reload && systemctl enable --now marvarid
journalctl -u marvarid -f     # loglarni ko'rish
```

---

## ❓ Muammolar

| Belgi | Yechim |
|---|---|
| `BOT_TOKEN noto'g'ri` | `.env` dagi tokenni @BotFather'dan qayta nusxalang |
| `Bot boshqa joyda ham ishga tushirilgan` | Shu token bilan ishlayotgan boshqa dastur/eski botni to'xtating |
| Obuna tekshirilmayapti | Bot kanalda admin emas — 1-qadamni bajaring |
| `Python topilmadi` | Python'ni «Add python.exe to PATH» belgisi bilan qayta o'rnating |
| Telegram'ga ulanib bo'lmayapti | Internetni tekshiring; kerak bo'lsa `.env` ga `PROXY=http://...` yozing |

Loglar: `data/bot.log`. Baza: `data/bot.db`.

## 📁 Fayllar
```
bot.py            — ishga tushirish
.env              — sozlamalar (token, adminlar, kanal, karta)
start.bat         — Windows uchun ishga tushirish
start.sh          — Linux uchun ishga tushirish
Dockerfile        — Railway / Docker uchun
app/              — bot kodi (handlers/ — bo'limlar, webapp.py — sayt serveri)
app/web/          — sayt sahifasi (index.html)
data/             — baza va loglar (avtomatik yaratiladi)
```


## 🔌 Ixtiyoriy ulanishlar (Railway → Variables)

| O'zgaruvchi | Nima uchun |
|---|---|
| `GOOGLE_CLIENT_ID` | Saytda «Google orqali kirish» tugmasi uchun (ixtiyoriy; «Telegram orqali kirish» bunsiz ham ishlaydi). Olish: console.cloud.google.com → APIs & Services → OAuth consent screen (External) → Credentials → Create credentials → OAuth client ID → *Web application* → **Authorized JavaScript origins** ga sayt manzilini yozing (`https://marvaridmedia-production.up.railway.app`, domen ulasangiz — uni ham) → chiqqan Client ID ni shu o'zgaruvchiga qo'ying. |
| `TMDB_API_KEY` | Kino ma'lumotini (yil, janr, davlat, davomiylik, yosh, izoh) avtomatik to'ldirish. Bepul kalit: themoviedb.org → Settings → API. Ishlatish: admin → kino → «🏷 Janr...» → «🌐 TMDB dan avtomatik to'ldirish» yoki saytdagi «✏️ Tahrirlash» → «🌐 TMDB dan to'ldirish». |
| `OMDB_API_KEY` | *(ixtiyoriy)* IMDb reytingini ham olish. Bepul kalit: omdbapi.com |
| `TMDB_LANG` | *(ixtiyoriy)* izoh tili zanjiri, vergul bilan; standart `uz-UZ,en-US` (o'zbekcha yo'q bo'lsa inglizcha). Ruscha uchun: `ru-RU,en-US` |
| `PROVIDER_TOKEN_CLICK`, `PROVIDER_TOKEN_PAYME` | Click va Payme orqali **avtomatik** Premium to'lovi (alohida tugmalar). @BotFather → `/mybots` → bot → **Payments** → har birining «provider token»i. Chatga yozmang, faqat shu yerga. Bittasi bo'lsa — `PROVIDER_TOKEN`. |

**SEO:** sayt `/sitemap.xml` va `/robots.txt` beradi, har bir kino `/kino/<kod>-<nom>` manzilida. Google Search Console'ga saytni qo'shib, `/sitemap.xml` ni yuboring.

**Testlar:** `python -m unittest discover -s tests -t .` (GitHub har yuborilganda o'zi ishga tushiradi: bot, sayt, JavaScript sintaksisi
va — Playwright bilan — skrinshot/kontrast/gorizontal siljish testlari).

**Zaxira:** baza har 24 soatda butunlik tekshiruvidan (`integrity_check`) o'tib, (1) adminlarga Telegram orqali, (2) serverdagi
`data/backups/` ga (oxirgi 7 ta) yuboriladi. **Tashqi ombor** uchun `.env` ga `BACKUP_UPLOAD_URL` (va kerak bo'lsa `BACKUP_UPLOAD_AUTH`)
yozing — zaxira shu manzilga ham `PUT` qilinadi; xato bo'lsa bosh adminlarga xabar boradi. Volume buzilsa ham nusxa saqlanadi.
**Xavfsizlik:** HTTPS ortida sayt `Strict-Transport-Security` sarlavhasini beradi.

## Sayt tili (uz / ru / en)
Profil → «Interfeys tili» (yoki kirish sahifasi) orqali O'zbek / Русский / English tanlanadi; tanlov `localStorage.lang` da saqlanadi.
Telegram ichida standart til — o'zbekcha; oddiy brauzerda brauzer tili rus/ingliz bo'lsa shu til avtomatik tanlanadi.
Tarjima lug'ati `app/web/index.html` ichidagi i18n blokida (`var D`). Kino nomlari va izohlar tarjima qilinmaydi. Bot interfeysi faqat o'zbekcha.
Google tugmasi chiqishi uchun Railway'da `GOOGLE_CLIENT_ID` o'rnatilgan bo'lishi shart.

## Botning ochilish animatsiyasi (/animatsiya)
Admin `/animatsiya` yozsa, bot bazadagi eng ko'p ko'rilgan **haqiqiy posterlardan** kollajli 8 soniyalik MP4 (640×360) yasab yuboradi.
Uni @BotFather → Edit Bot → **Edit Description Picture** orqali o'rnating. Pillow va ffmpeg kerak (Dockerfile'da ffmpeg o'rnatiladi).

## Sayt fayllari tuzilmasi
`app/web/index.html` — faqat sahifa skeleti. Stil va skriptlar bo'laklarga ajratilgan:
- `app/web/css/NN-*.css` — stillar (tartib raqam bo'yicha; keyingisi oldingisini bekor qiladi);
- `app/web/js/app/NN-*.js` — asosiy ilova (bitta IIFE ning ketma-ket bo'laklari: core, icons, theme-storage, cards-hero, pages-motion, router, pages-misc, login, shorts, music, request-detail, comments, admin-edit, boot);
- `app/web/js/i18n.js` — ruscha/inglizcha tarjima lug'ati va dvigateli.
Server ularni `/assets/app.css`, `/assets/app.js`, `/assets/i18n.js` sifatida birlashtirib beradi (`?v=` — mazmun xeshi, bir yil keshlanadi, o'zgarsa avtomatik yangilanadi). Yangi bo'lak qo'shish: shunchaki yangi `NN-nom.js` fayl yarating (bo'laklar bitta IIFE ichida birlashtirilgani uchun faylning o'zi alohida ishga tushmaydi).

## Kuzatish va zaxira
- `/kuzatish` — foydalanuvchi janrlarni tanlaydi; shu janrda kino qo'shilsa bot xabar beradi (kuniga ko'pi bilan 3 ta). «📬 Haftalik tavsiya» yoqilsa, har dushanba 10:00 (Toshkent) ko'rgan janrlariga mos 3 ta kino keladi. O'chirish: `follow_notify` sozlamasi `0`.
- Zaxira: har 24 soatda baza **siqilgan (`.db.gz`)** holda bosh adminlarga yuboriladi va serverda `data/backups/` ichida oxirgi 7 nusxa saqlanadi. Tiklash: admin panel → Zaxira → tiklash, `.gz` faylni o'zini yuboring.
- To'lovlar: Telegram to'lov raqami (`charge_id`) bazada **UNIQUE** — takroriy yetkazilgan to'lov Premiumni ikki marta bermaydi. Eski bazadagi takrorlar o'chirilmaydi, ularning raqamiga `#dup` qo'shiladi.
- Kutilmagan xato bo'lsa, bosh adminlarga qisqa ogohlantirish keladi (15 daqiqada bir marta).

## Frontend tuzilmasi va dizayn qoidalari
- **CSS/JS bo'laklari** `app/web/css/` va `app/web/js/app/` da mazmun bo'yicha papkalarda (`base/`, `components/`, `pages/`, `responsive/`, `themes/`, `motion/`; JS: `core/`, `ui/`, `pages/`, `features/`). Yig'ish tartibi **faqat `_order.txt`** da (fayl nomidagi raqamlarga tayanilmaydi). Yangi fayl qo'shsangiz — shu ro'yxatga ham yozing (`tests/test_assets.py` tekshiradi).
- **Yig'ish** `app/static.py`: bo'laklar birlashtiriladi, CSS yengil siqiladi (~220 KB → ~165 KB), versiya = mazmun xeshi (`?v=`).
- **Rang va shrift** faqat `css/base/tokens.css` da: bitta oltin (`--gold-fill`, matn uchun `--gold`), bitta qizil (`--danger`, matn uchun `--danger-ink`). Boshqa fayllarda `#hex` yozilmaydi. Shrift: Inter; Cinzel faqat logo (`--font-logo`).
- **Harakat** faqat `css/motion/motion.css` da. Qoldirilgan: sahifa/kino oynasi o'tishi (JS), karta bosilishi/hover, yuklanish (skelet, spinner, kirish animatsiyasi), karusel progressi, ekvalayzer. Yangi `@keyframes` qo'shishdan oldin `tests/test_assets.py` dagi ro'yxatni ko'ring.
- **Skrinshot va dizayn testlari:** `python -m tests.shots papka` (qorong'i/yorug' × telefon/kompyuter), `python -m tests.shots_diff eski yangi` (o'zgargan piksellar), `python -m tests.contrast light` (WCAG kontrast), `pytest tests/test_visual.py` (Playwright: JS xatosi, siljish, shrift, kontrast, animatsiya, tugma nomlari; Chromium yo'q bo'lsa o'tkazib yuboriladi).
