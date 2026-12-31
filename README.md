# Melissa Park 3D gəzinti (nümunə)
Bakı, Yasamaldakı Melissa Park üçün brauzerdə işləyən 3D gəzinti: 8 blok, həyət, küçələr, F blokda foye, lift, dəhliz və içində gəzilən mənzillər.

Bu simulyasiya **Qədir Vahidov** tərəfindən hazırlanıb. Rəsmi sayt deyil, şirkətə təklif üçün nümunədir.

**Canlı sayt:** https://qedir773.github.io/melissa-park-3d/

**Mündəricat:** [Açmaq](#açmaq) · [Necə gəzmək](#necə-gəzmək) · [Tez-tez dəyişən yerlər](#tez-tez-dəyişən-yerlər) · [Kodu dəyişmək](#kodu-dəyişmək) · [Hostinqə yükləmək](#hostinqə-yükləmək) · [Qovluqlar](#qovluqlar) · [Modeli və işığı yenidən hesablamaq](#modeli-və-işığı-yenidən-hesablamaq) · [Bilinən məhdudiyyətlər](#bilinən-məhdudiyyətlər) · [Mənbələr](#mənbələr)

## Açmaq
Quraşdırma lazım deyil, hazır sayt `web/public` qovluğundadır.

```bash
git clone https://github.com/Qedir773/melissa-park-3d
cd melissa-park-3d/web/public
python -m http.server 8080
```
Brauzerdə `http://localhost:8080` açın. `npx serve` də olar.

`index.html` faylına iki klik etmək işləmir: brauzer 3D faylları yalnız serverdən yükləyir.

## Avtomatik tur
Baş ekrandakı və ya mənzil panelindəki "Avtomatik tur" düyməsi ilə başlayır. Kamera özü gedir: həyət → foye → lift → dəhliz → mənzilin otaqları → eyvan. 1,5–3 dəqiqə çəkir. Mənzil seçilməyibsə, 3A-F1, 9-cu mərtəbə göstərilir.

| Düymə | Nə edir |
|---|---|
| Dayandır / Davam et (`Space`) | turu saxlayır, eyni yerdən davam etdirir |
| Növbəti | cari mərhələni keçir |
| Turu bitir (`Esc`) | turu bağlayır, olduğunuz yerdən özünüz gəzirsiniz |

Tur zamanı gəzməyə başlasanız və ya ekrana toxunsanız, tur dayanır.

## Necə gəzmək
| Kompüter | Telefon | Nə edir |
|---|---|---|
| W A S D, yuxarı/aşağı ox | sol dairə | gəzmək |
| siçan, sol/sağ ox | ekranı sürüşdürmək | baxmaq |
| Shift | – | sürətli getmək |
| E və ya Enter | ekrandakı düymə | qapı, lift, kondisioner, televizor, işıq, kran, duş, çaydan, plitə, paltaryuyan |
| T (gəzintidə) | saat düyməsi | günün saatını dəyişmək |
| paneldəki ox | paneli aşağı/yuxarı sürüşdürmək | mənzil siyahısını yığmaq, açmaq |
| Esc | geri düyməsi | siçanı buraxmaq, geri qayıtmaq |

Ünvan sətrində işləyən parametrlər:

| Parametr | Nümunə | Nə edir |
|---|---|---|
| `u` | `?u=3A-F2` | mənzili birbaşa açır: tip və giriş (`F1`, `F2`, `F3`) |
| `n` | `?u=3A-F2&n=12` | mərtəbə, 2–20 |
| `tur` | `?u=3A-F2&n=12&tur=1` | avtomatik turu dərhal başladır |
| `lang` | `?lang=ru` | dil: `az`, `ru`, `en` |
| `t` | `?t=14.5` | başlanğıc saatı (14:30), verilməsə 21:30 |
| `q` | `?q=low` | keyfiyyət: `low` və ya `high`, verilməsə cihaza görə seçilir |
| `nofx` | `?nofx` | parıltı effektini söndürür |
| `shot` | `?shot` | sınaq rejimi: kadrlar özü yenilənmir, `window.__mp` ilə idarə olunur |

Birlikdə: `?lang=en&t=10&q=high`.

## Tez-tez dəyişən yerlər
"Yığmaq" sütununda "bəli" yazılıbsa, dəyişiklikdən sonra [`bash build.sh`](#kodu-dəyişmək) lazımdır.

| Nə | Harada | Yığmaq |
|---|---|---|
| WhatsApp nömrəsi | `web/public/index.html`, `window.MP`, `phone`. Məs. `"994501234567"` | yox |
| "Paylaş" düyməsinin göndərdiyi ünvan | `web/public/index.html`, `window.MP`, `url` | yox |
| Link göndəriləndə görünən şəkil və mətn | `web/public/img/link.jpg` (1200×630); `web/public/index.html`, `og:` sətirləri | yox |
| Turun yolu, baxış müddətləri | `web/src/tour.js` | bəli |
| Bütün yazılar, 3 dildə | `web/src/i18n.js` | bəli |
| Qiymət yazısı ("Sorğu ilə") | `web/src/i18n.js`, `ask` | bəli |
| Müəllif adı | `web/src/i18n.js`, `credit` (3 dildə); televizorda `web/src/alive.js`, `tvDraw`; yükləmə ekranında `web/public/index.html` | bəli |
| Televizordakı şəkillər | `web/public/tv/1.webp` … `6.webp`, 640×360 | yox |
| Mağaza lövhələri | `web/src/world.js`, `shopSigns` | bəli |
| Material rəngi, parlaqlığı | `web/public/materials.json` (`color`, `rough`, `metal`, `ns` qabarıqlıq) | yox |
| Tekstura şəkilləri | `web/public/tex/*.webp` (`_n` relyef, `_r` parlaqlıq) | yox |
| Mənzil tipləri və sahələri | `web/src/interior.js`, `TYPES` və `UNITS` | bəli |
| Blokların mərtəbə sayı, konturu | `data/blocks.json`, sonra `.venv/bin/python blender/world.py` | bəli |
| Ağacların və dayanacaqdakı maşınların yeri | `data/site.json`, sonra `.venv/bin/python blender/world.py` | bəli |
| İnsanların və maşınların marşrutu | `web/src/life.js`, `PATHS` və `RT` | bəli |

`window.MP` nömrəsi boş qalanda WhatsApp düyməsi alıcısız mesaj pəncərəsi açır.

### Mənzil tipləri
| Kod | Otaq | Sahə | Plan |
|---|---|---|---|
| 3A | 3 | 96,6 m² | layihə planından |
| 2B | 2 | 77,8 m² | layihə planından |
| 2C, 2D, 2E | 2 | 49,7 m² | layihə planından |
| 1S | 1 | ≈30 m² | təxmini, plan tapılmayıb |

## Kodu dəyişmək
Lazımdır: Node.js (22 ilə yoxlanıb).

```bash
cd web
npm ci            # yalnız ilk dəfə
bash build.sh     # src -> public/app.js, data -> public/m, toqquşma xəritəsi
```

Bu faylları əllə dəyişməyin, yığma zamanı üstündən yazılır:
- `web/public/app.js` – `web/src`-dən yığılır.
- `web/public/city.json` və `web/public/m/` içində A, B, C, S, E, F, X, SEC, END, GND, GEND, ROOF, SITE `.json` – `web/data`-dan yaranır.
- `web/public/world.json` – `blender/world.py` yazır.
- `web/public/tex/solid_mask.png` – `web/solid.mjs` yaradır: həyətdə ağac, skamya, köşk, hasar və dayanan maşınların içindən keçməmək üçün xəritə.

`m/CARS.json` və `m/PEOPLE.json` istisnadır: onları `web/cars.mjs` və `web/people.mjs` birbaşa yazır.

Dəyişikliyi GitHub-a göndərmək:
```bash
git add -A && git commit -m "Nə dəyişdi" && git push
```
Parol, API açarı və şəxsi məlumatı repoya yazmayın.

## Hostinqə yükləmək
Saytın ünvanı dəyişsə, `web/public/index.html` içində `window.MP` `url`-ini, `canonical` və `og:` sətirlərini də dəyişin.

Canlı sayt GitHub Pages-dədir və `gh-pages` budağından verilir. `main`-ə göndərmək saytı özü yeniləmir. Dəyişikliyi commit edəndən sonra layihənin əsas qovluğunda bu əmri işlədin:
```bash
git push origin $(git subtree split -q --prefix web/public):refs/heads/gh-pages
```
1–2 dəqiqəyə yenilənir. `gh-pages` budağını əllə dəyişməyin. Repo bağlı (private) edilsə, pulsuz hesabda canlı sayt sönür.

**Başqa hostinq.** Sayt tam statikdir: server kodu, baza və açar yoxdur. `web/public` qovluğunun içindəkiləri (təxminən 50 MB) istənilən statik hostinqə yükləyin.
- Hostinq qovluq soruşsa: `web/public`. Yığma əmri lazım deyil.
- Server `.webp`, `.woff2` və `.json` fayllarını verə bilməlidir, `.json` üçün gzip/brotli sıxılma yükləməni xeyli azaldır.

## Qovluqlar
```
web/public     hazır sayt
web/src        proqram kodu (Three.js)
  main.js        ekranlar, düymələr, saat, kadr dövrü
  core.js        keyfiyyət, material, səma, günəş, paketlərin yüklənməsi
  world.js       bloklar, yer, yollar, şəhər fonu
  facade.js      pəncərə, çöl kondisioneri, boru detalları
  flora.js       ağac, kol, ot
  cars.js        maşın materialı və dayanacaqdakı maşınlar
  life.js        insanlar, hərəkətdə olan maşınlar, quşlar
  interior.js    mənzillərin yüklənməsi, güzgü, əks olunmalar
  alive.js       işləyən əşyalar
  nav.js         gəzinti, toqquşma, qapı, lift
  tour.js        avtomatik tur
  audio.js       səslər (kodla yaranır, səs faylı yoxdur)
  i18n.js        yazılar: AZ, RU, EN
web/data       sıxılmış 3D paketlər (.mpk), build.sh onları public/m-ə çevirir
blender        bina, mebel və işıq skriptləri (Python + Blender)
data           blok konturları, ətraf xəritə, həyət yerləşməsi
```

Səhnə kodları: `A`=3A, `B`=2B, `C`=2C, `S`=1S mənzilləri, `E`=mərtəbə dəhlizi, `F`=foye, `X`=lift, `SEC`=fasad mərtəbəsi, `END`/`GEND`=yan divarlar, `GND`=birinci mərtəbə, `ROOF`=dam, `SITE`=həyət və küçələr.

## Modeli və işığı yenidən hesablamaq
Yalnız divar, mebel və ya həyət modeli dəyişəndə lazımdır. Rəng, yazı və davranış üçün lazım deyil.

İşıq əvvəlcədən Blender Cycles ilə hesablanır. Ona görə `blender/*.py` dəyişəndə həmin səhnə yenidən hesablanmalıdır.

**1. Python mühiti** (Python 3.13 və Blender 5.3.1 modulu ilə yoxlanıb):
```bash
python3.13 -m venv .venv
.venv/bin/pip install bpy==5.3.1 numpy pillow scipy shapely trimesh embreex mapbox_earcut pyoidn
```

**2. Xam materiallar.** Həcminə görə repoda yoxdur (təxminən 0,7 GB). Poly Haven-dən (CC0) yenidən yüklənir:
```bash
REPO=$PWD; mkdir -p ~/melissa-xam/ph && cd ~/melissa-xam/ph
python3 $REPO/blender/get_ph.py mod ceramic_vase_01,ceramic_vase_02,ceramic_vase_03,ceramic_vase_04,coffee_table_round_01,desk_lamp_arm_01,exterior_aircon_unit,fir_tree_01,fire_hydrant,flower_gazania,food_apple_01,island_tree_01,mid_century_lounge_chair,outdoor_table_chair_set_01,pachira_aquatica_01,periwinkle_plant,pot_enamel_01,potted_plant_02,potted_plant_04,security_camera_01,tree_small_02,utility_box_01,wicker_basket_01,wooden_bowl_01,wooden_cutting_board
cd $REPO
```
Teksturalar artıq hazırdır (`web/public/tex`). Yalnız onları sıfırdan yaratmaq istəsəniz `get_ph.py tex <adlar>`, `get_ph.py tex <adlar> 2k` və `get_ph.py hdr <ad> 2k` işlədin, adlar `make_*.py` və `sky.py` skriptlərindədir.

**3. Hesablama və yığma** (nümunə: 3A mənzili):
```bash
export PH=~/melissa-xam/ph; X=~/melissa-xam; mkdir -p $X/hq $X/raw $X/kohne
cp web/public/ph.json $X/kohne/ph_0.json          # digər səhnələrin materialları itməsin
bash blender/bakeall.sh $X/hq 1 A                 # 1 = son keyfiyyət, 4 = sürətli baxış
.venv/bin/python blender/pack.py $X/hq $X/raw web/public/m A
cd web
node pack.mjs $X/raw data/m A
node phmerge.mjs $X/kohne $X/raw
bash build.sh
```
- Bir neçə səhnə üçün kodları ardıcıl yazın: `A B C`.
- `TH=3` əvvələ yazılsa, 3 nüvə işləyir. `PV=1` yalnız xırda əşyaları hesablayır, xeyli tezdir.
- `SITE` hesablananda `data/site.json` üstündən yazılır (yerləşmə `blender/site_.py` içindədir), sonra `.venv/bin/python blender/world.py` işlədin.
- 4 nüvəli kompüterdə son keyfiyyət: A təxminən 26 dəqiqə, B 21, C və SITE 15, S 7, SEC 4, ROOF 1.

**Maşın və insanlar.** Mənbə modellər aşağıdakı siyahıdadır, onları özünüz yükləməlisiniz:
- Maşın: hər `.glb` faylını Sketchfab nömrəsinin ilk 8 işarəsi ilə adlandırın (məs. `9b211d52.glb`). `.venv/bin/python blender/cars.py <glb qovluğu> <xam>`, sonra `web` qovluğunda `node cars.mjs <xam> public/m/CARS.json X5M M8 ECL GLB GCL UNIZ SONG`.
- İnsan: `.venv/bin/python blender/people.py <Microsoft-Rocketbox qovluğu> <xam>`, sonra `web` qovluğunda `node people.mjs <xam>`.

## Bilinən məhdudiyyətlər
- Sınaqlar proqram rejimində (SwiftShader) aparılıb, real telefon və videokartda yoxlanmayıb. Ləng işləsə, ayarlardan "Yüngül" keyfiyyəti seçin.
- İçəri yalnız F blokda girmək olur, digər bloklar çöldən göstərilir.
- Qiymətlər və satış statusları verilməyib, "Sorğu ilə" yazılır.
- Layihənin öz kodu üçün lisenziya seçilməyib. "Melissa Park" adı sahibinə məxsusdur, kommersiya istifadəsindən əvvəl şirkətdən razılıq alın.
- Maşın modelləri CC BY 4.0 ilədir: müəlliflərin adını (ayarlar pəncərəsində və aşağıda) silməyin.
- Blokların sayı və ya forması dəyişsə, ekrandakı rəqəmlər (`8`, `16–20`) də dəyişməlidir: `web/public/index.html`, `hero` bölməsi.

## Mənbələr
- Mənzil planları və otaq sahələri: korter.az, ipoteka.az.
- Ətraf xəritə: © OpenStreetMap iştirakçıları, Overture Maps.
- Mebel, ağac, gül modelləri və teksturalar: Poly Haven (CC0). Ağac skeleti: ez-tree (MIT).
- Torpaq və çöl otu teksturaları: Poly Haven (CC0), `blender/make_ground.py`.
- İnsan fiqurları və animasiyalar: Microsoft Rocketbox (MIT), `blender/people.py` və `web/people.mjs`. Lisenziya mətni: `web/public/licenses.txt`.
- Avtomobil gövdələri: Sketchfab, CC BY 4.0. Rəng, nişan və nömrələr dəyişdirilib, poliqonlar azaldılıb.
  - BMW X5 M 2020: David_Holiday (sketchfab.com/3d-models/9b211d525797457e988c903f67d0b753)
  - BMW M8 2018: SergioRafaelH (e59dfecc00b349a0a4c55f448fc1164c)
  - Mercedes-Benz E W212: Peter_D (119c5e10733142b197aa53b86f6aeb04)
  - Mercedes-AMG GLB: RADMATTER12 (8e5418418908427b997e429e02dfafc4)
  - Mercedes-Benz G: Lexyc16 (1a2a52b16cad4e618af347461817895c)
  - Hyundai Tucson 2015: razor24 (7674a3bd168a451daf73fc0a33d39589), Changan UNI-Z üçün gövdə əsası
  - Audi e-tron 2020: lplp32 (4602d4d118b24577881e21c63eaa5340), BYD Song Plus üçün gövdə əsası

## Fərziyyələr
Changan UNI-Z və BYD Song Plus üçün açıq lisenziyalı hazır 3D model tapılmadı: gövdə real ölçülərə uyğunlaşdırılıb, ön və arxa hissə yenidən çəkilib, zavod modeli deyil. Nömrə nişanları uydurmadır.
≈30 m² studiya, mənzillərin mərtəbədə düzülüşü, foye, həyətin detalları və mebel müəllif fərziyyəsidir.
