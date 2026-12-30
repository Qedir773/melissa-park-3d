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
- Mebel modelləri və teksturalar: Poly Haven (CC0).

## Fərziyyələr
≈30 m² studiya, mənzillərin mərtəbədə düzülüşü, foye, həyətin detalları və mebel müəllif fərziyyəsidir.
