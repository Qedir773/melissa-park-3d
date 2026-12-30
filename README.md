# Melissa Park 3D gəzinti (nümunə)
Bu simulyasiya Qədir Vahidov tərəfindən hazırlanıb. Rəsmi sayt deyil.

## Kompüterdə açmaq
1. Arxivi açın, `web/public` qovluğunda terminal açın.
2. `python -m http.server 8080` (və ya `npx serve`) yazın.
3. Brauzerdə `http://localhost:8080` ünvanını açın.
`index.html` faylını birbaşa iki kliklə açmaq işləmir: brauzer 3D faylları yalnız serverdən yükləyir.

## WhatsApp nömrəsi
`web/public/index.html` içində `window.MP={phone:""}` sətrində nömrəni yazın, məs. `"994501234567"`.

## Qovluqlar
- `web/public` hazır sayt, istənilən hostinqə yükləmək olar.
- `web/src` proqram kodu, `web/build.sh` yenidən yığır.
- `blender` bina, mebel və işıq hesablaması skriptləri.
- `web/data` sıxılmış 3D modellər; `web/tojson.mjs` onları `web/public/m` qovluğuna çevirir.
- `data` ətraf binalar, yollar və blokların konturu.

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
Changan UNI-Z və BYD Song Plus üçün açıq lisenziyalı hazır 3D model tapılmadı: gövdə real ölçülərə uyğunlaşdırılıb, ön və arxa hissə yenidən çəkilib, zavod modeli deyil. Nömrə nişanları uydurmadır. Sınaqlar proqram rejimində (SwiftShader) aparılıb, real telefon və videokartda yoxlanmayıb.
≈30 m² studiya, mənzillərin mərtəbədə düzülüşü, foye, həyətin detalları və mebel müəllif fərziyyəsidir.
