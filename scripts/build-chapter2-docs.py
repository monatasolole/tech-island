"""Generate bilingual Chapter 2 guides and a line-numbered source snapshot.
Run with Python 3; application dependencies are not required.
"""
from pathlib import Path
import hashlib
import json
import re

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / 'docs'
DOCS.mkdir(exist_ok=True)

# Each section is maintained in Indonesian and English together.
sections = [
('1. Ringkasan perubahan', '1. Change summary', '''Chapter 1 menyediakan scene, jaringan jalan acak, Boby, Duckey, pause/resume, pose, dan auto-rotate. Chapter 2 menambahkan eksplorasi gedung dan kamera interaktif tanpa mengganti map atau karakter.

- Menu All, Campus, Public Service, Store dengan icon SVG dan indikator bounce.
- Sembilan popover gedung berdasarkan konfigurasi nama, kategori, anchor dunia dan roofMesh.
- Klik popover: fokus gedung, zoom dekat, sudut dengan halangan lebih sedikit, deskripsi dummy dan pencahayaan fokus.
- Klik pertama karakter: fokus kamera depan tanpa mengubah motion. Klik ulang karakter yang difokuskan: Walking/Static; perjalanan tetap berlangsung.
- Follow karakter memakai perspective camera, transisi masuk/keluar dan tombol switch POV depan/belakang.
- Saat fokus, popover karakter hanya menampilkan tombol switch. Nama/motion tetap ada pada label overview dan panel status bawah saat follow.

Dokumen ini snapshot Chapter 2, 13 Desember 2026, bukan pembaruan dokumentasi gallery/Monster Rift. Chapter 1 tetap disimpan sebagai sejarah. Tidak ada API/backend, akun pengguna, database, atau persistensi state pada fitur Chapter 2.''', '''Chapter 1 established the scene, random road network, Boby, Duckey, pause/resume, poses and auto-rotation. Chapter 2 adds building exploration and interactive cameras while retaining the map and characters.

- All, Campus, Public Service and Store menu with SVG icons and a bouncing selection indicator.
- Nine building popovers configured by name, category, world anchor and roofMesh.
- Click a building popover for close focus, an angle with fewer obstructions, sample description and focus lighting.
- First character click enters front follow without changing motion. Clicking that focused character toggles Walking/Static while road movement continues.
- Character follow uses a perspective camera, entry/exit transitions and a front/back POV switch.
- In focus, the character popover contains only the switch button. Overview labels retain names/motion; the bottom follow panel retains status.

This is the Chapter 2 source snapshot dated 13 December 2026, not a gallery/Monster Rift update. Chapter 1 remains historical documentation. Chapter 2 adds no backend/API, accounts, database or state persistence.'''),
('2. Menjalankan dan library', '2. Setup and libraries', '''Jalankan dari folder tech-island. Gunakan Node 22 dan Yarn 1.22.22; yarn.lock adalah lockfile aplikasi.

```sh
yarn install
yarn dev --port 3002
yarn lint
yarn typecheck
yarn build
yarn check:roads
node --experimental-strip-types scripts/check-building-views.mjs
```

Buka http://localhost:3002. Tidak ada dependency frontend tambahan untuk Chapter 2. Versi pada package.json ditampilkan di tabel snapshot setelah bagian ini; versi dengan tanda ^ adalah rentang, bukan jaminan versi yang terpasang.

| Library | Peran Chapter 2 |
| --- | --- |
| Next.js / React | App Router, client component, lifecycle dan overlay DOM |
| Three.js | Kamera, Vector3, Box3, Ray, transform dunia dan proyeksi |
| React Three Fiber | Canvas, useThree dan useFrame dengan urutan callback |
| Drei / three-stdlib | OrbitControls, useCursor dan loader/model dari fondasi |
| GSAP | Menu bounce, perpindahan fokus, transisi masuk/keluar, sudut POV |
| Zustand | Kategori, gedung terpilih, karakter diikuti, POV, motion dan pause |
| Tailwind CSS | Seluruh styling overlay, responsive layout dan focus keyboard |
| TypeScript | Kontrak kategori, konfigurasi gedung dan state |

Transform kamera dan material 3D tetap properti Three.js, bukan class Tailwind. Nilai posisi DOM label berubah setiap frame melalui style.setProperty, agar tidak memicu render React setiap frame.''', '''Run from tech-island with Node 22 and Yarn 1.22.22; yarn.lock is the application lockfile.

```sh
yarn install
yarn dev --port 3002
yarn lint
yarn typecheck
yarn build
yarn check:roads
node --experimental-strip-types scripts/check-building-views.mjs
```

Open http://localhost:3002. Chapter 2 needs no additional frontend dependencies. The package.json snapshot follows this section; a ^ version is a range, not a claim about the installed resolution.

| Library | Chapter 2 responsibility |
| --- | --- |
| Next.js / React | App Router, client components, lifecycle and DOM overlays |
| Three.js | Cameras, Vector3, Box3, Ray, world transforms and projection |
| React Three Fiber | Canvas, useThree and ordered useFrame callbacks |
| Drei / three-stdlib | OrbitControls, useCursor and foundation model loading |
| GSAP | Menu bounce, focus changes, entry/exit transitions, POV angle |
| Zustand | Category, selected building, followed character, POV, pose and pause |
| Tailwind CSS | Overlay styling, responsive layout and keyboard focus |
| TypeScript | Category, building configuration and state contracts |

Camera transforms and 3D materials remain Three.js properties, rather than Tailwind classes. Label screen coordinates use style.setProperty each frame to avoid per-frame React renders.'''),
('3. Arsitektur dan alur', '3. Architecture and flow', '''![Arsitektur Chapter 2](assets/chapter2-architecture.png)

IslandExperience memilih overlay berdasarkan state. IslandScene mempertahankan scene map dan karakter yang sama. Store menyimpan ID/mode, sedangkan referensi objek Three.js dan posisi frame disimpan di ref atau characterTracking.

![Alur mode kamera](assets/chapter2-flow.png)

Overview -> fokus gedung atau follow karakter adalah dua mode yang saling eksklusif. focusBuilding membersihkan followedCharacterId; followCharacter membersihkan focusedBuildingId. Back/Escape mengosongkan ID aktif dan mengembalikan snapshot posisi sebelum fokus, bukan selalu cameraConfig default. Reset view pada overview memakai cameraConfig. Kategori tetap tersimpan setelah kembali.''', '''![Chapter 2 architecture](assets/chapter2-architecture.png)

IslandExperience selects overlays from state. IslandScene retains the same map and character scene. The store keeps IDs/modes; Three.js objects and frame positions stay in refs or characterTracking.

![Camera mode flow](assets/chapter2-flow.png)

Overview can enter building focus or character follow; these are mutually exclusive. focusBuilding clears followedCharacterId, while followCharacter clears focusedBuildingId. Back/Escape clears the active ID and restores the pre-focus snapshot, rather than always using cameraConfig defaults. Overview Reset view uses cameraConfig. The selected category survives returning to the island.'''),
('4. Pemetaan gedung dan filter', '4. Building mapping and filters', '''Pemetaan bersifat konfigurasi manual berdasarkan hasil inspeksi GLB, bukan deteksi otomatis tipe gedung. roofMesh menunjuk mesh atap sumber pengukuran; position adalah anchor [X,Y,Z] dalam world space, setelah scale/position map. Tidak ada object gedung lengkap yang dipisah otomatis dari GLB.

```ts
{ id: "electronic-store", name: "Electronic Store",
  category: "store", position: [-3, 0.95, -4.34],
  roofMesh: "Part5890_Part205Mtl_0" }
```

All merupakan filter, bukan kategori gedung. BuildingPopovers hanya memasang DOM sesuai kategori; callback BuildingLabelAnchors melewati ref yang null, sehingga label yang difilter tidak muncul lagi pada frame berikutnya. Filter tidak menghilangkan mesh gedung maupun karakter.

BuildingLabelAnchors memanggil Vector3.project(camera). Koordinat NDC diubah ke pixel: x=(ndc.x+1)*width/2; y=(1-ndc.y)*height/2. Label disembunyikan bila salah satu koordinat NDC berada di luar [-1,1]. Tidak ada penghindaran overlap atau occlusion pada label.

Menu memakai useLayoutEffect untuk mengukur offsetLeft/offsetWidth tombol aktif. GSAP menggeser/mengubah lebar indikator selama 0,55 detik, easing back.out(1.25). ResizeObserver menyesuaikan ukuran tanpa bounce saat resize. prefers-reduced-motion menonaktifkan animasinya. Icon Campus adalah graduation cap, Public Service bangunan institusi, Store storefront; All tanpa icon.''', '''Mapping is manual configuration informed by GLB inspection, not automatic building-type detection. roofMesh identifies the measured roof mesh; position is a world-space [X,Y,Z] anchor after the map scale/position transform. Complete building objects are not automatically extracted from the GLB.

```ts
{ id: "electronic-store", name: "Electronic Store",
  category: "store", position: [-3, 0.95, -4.34],
  roofMesh: "Part5890_Part205Mtl_0" }
```

All is a filter, not a building category. BuildingPopovers mounts only matching DOM labels; BuildingLabelAnchors skips null refs so a filtered label cannot reappear on the next frame. Filtering does not hide building meshes or characters.

BuildingLabelAnchors calls Vector3.project(camera). NDC converts to pixels with x=(ndc.x+1)*width/2 and y=(1-ndc.y)*height/2. A label is hidden if any NDC coordinate lies outside [-1,1]. Labels do not resolve overlap or occlusion.

The menu uses useLayoutEffect to measure the active button's offsetLeft/offsetWidth. GSAP moves/resizes the indicator over 0.55 seconds with back.out(1.25). ResizeObserver updates geometry without a resize bounce. prefers-reduced-motion disables this animation. Campus uses a graduation cap, Public Service an institutional building, Store a storefront; All has no icon.'''),
('5. Fokus gedung, zoom dan pencahayaan', '5. Building focus, zoom and lighting', '''Urutan implementasi saat popover diklik:

1. BuildingPopovers memanggil focusBuilding(id).
2. IslandExperience menyembunyikan label, menu kategori dan intro, lalu memasang BuildingFocusPanel.
3. IslandCamera menyimpan snapshot position/target/zoom jika belum ada, menghitung tinggi gedung, zoom dan sudut pandang.
4. GSAP menginterpolasi posisi, target dan zoom selama 1,25 detik dengan power3.inOut. Orbit, pan, zoom manual dan auto-rotate berhenti selama fokus/transisi.
5. Pada desktop gedung digeser ke kiri, panel di kanan. Pada lebar <=800px panel di bawah dan gedung dikomposisikan lebih tinggi.
6. Back to island atau Escape kembali ke snapshot. Karakter terus berjalan kecuali Pause walk aktif.

Zoom menggunakan perkiraan tinggi anchor: height=max(0.6, anchorY-0.25). Batasnya 30..360; komposisi memakai tinggi viewport dan batas lebar 2,6 world unit. Ini heuristik map saat ini, bukan fitting otomatis seluruh mesh. Ukuran panel/zoom perlu dituning untuk gedung/map baru.

SceneLighting meredupkan ambient 1.4 -> 0.6 dan directional 2.5 -> 1.2. Spotlight hangat #fff5e6 naik 0 -> 65 ke gedung. Interpolasi intensitas memakai 1-exp(-4*delta). BuildingFocusPanel juga menambahkan gradient gelap pada kedua sisi layar; efek fokus bukan seluruhnya berasal dari lampu 3D. Lampu fokus ini hanya merespons focusedBuildingId, bukan mode karakter.

buildingDetails.ts menyimpan deskripsi dummy per ID. Teks UI berbahasa Inggris; nama kantor tetap sesuai konfigurasi pengguna.''', '''The building click sequence is:

1. BuildingPopovers calls focusBuilding(id).
2. IslandExperience hides labels, category menu and intro, then mounts BuildingFocusPanel.
3. IslandCamera saves position/target/zoom if no snapshot exists, then computes height, zoom and view angle.
4. GSAP interpolates position, target and zoom over 1.25 seconds with power3.inOut. Manual orbit, pan, zoom and auto-rotation stop during focus/transitions.
5. Desktop composition puts the building to the left and details to the right. At <=800px the panel moves below and the building is framed higher.
6. Back to island or Escape restores the snapshot. Characters keep moving unless Pause walk is active.

Zoom estimates height from the anchor: height=max(0.6, anchorY-0.25). Limits are 30..360; composition uses viewport height and a 2.6-world-unit width bound. This is a heuristic for this map, not automatic fitting of an entire mesh. New buildings/maps need framing adjustments.

SceneLighting fades ambient 1.4 -> 0.6 and directional 2.5 -> 1.2. A warm #fff5e6 spotlight increases 0 -> 65 toward the building. Intensity interpolation uses 1-exp(-4*delta). BuildingFocusPanel adds dark screen-edge gradients too; focus is not produced solely by 3D lights. This lighting responds only to focusedBuildingId, not character follow.

buildingDetails.ts stores sample descriptions by ID. UI text is English; office names retain the user's configured names.'''),
('6. Memilih sudut tanpa halangan', '6. Choosing a clearer view', '''getVisibilityIndex(root) menelusuri hanya root map, memperbarui world matrix, menghitung bounding box geometri dan menerapkannya ke matrixWorld. WeakMap menyimpan index berdasarkan root dan matrix root. Mesh transparan hampir tak terlihat dilewati; hanya box dengan maxY>0.12 menjadi blocker. Karakter tidak masuk index.

chooseBuildingView membuat 27 titik uji (3x3x3) pada volume perkiraan gedung. Box di footprint sendiri dikecualikan. Ray dari posisi kandidat ke tiap titik menghitung fraksi sampel tertutup. Jika arah awal bebas, arah dipertahankan. Jika terhalang, 16 sudut horizontal pada dua elevasi diuji. Cost = blocked*100 + turn*0.1 + elevationChange*0.2.

Sudut dengan cost terkecil dipilih. Vector right/up komposisi dihitung ulang setelah memilih sudut, agar gedung tetap berada di kiri panel. scripts/check-building-views.mjs menguji obstacle sintetis dan 9 gedung x 4 arah awal pada geometri map nyata, tanpa memuat tekstur.

Batasan: box bersifat konservatif dan bukan bentuk mesh presisi. Index tidak otomatis diperbarui bila hanya child geometry/transform berubah dan matrix root tetap. Tidak ada jaminan semua pixel gedung terlihat; transisi kamera juga belum collision-safe di seluruh lintasannya. Map dinamis memerlukan invalidasi cache atau index baru.''', '''getVisibilityIndex(root) traverses only the map root, updates world matrices, computes geometry bounding boxes and applies matrixWorld. A WeakMap caches the index by root and root matrix. Nearly invisible transparent meshes are skipped; only boxes with maxY>0.12 act as blockers. Characters are excluded.

chooseBuildingView generates 27 samples (3x3x3) over an estimated building volume. Boxes inside its own footprint are excluded. Rays from each candidate camera position to the samples measure blocked fraction. An unobstructed preferred view is retained. Otherwise, 16 horizontal angles at two elevations are tested. Cost = blocked*100 + turn*0.1 + elevationChange*0.2.

The lowest-cost angle wins. Composition right/up vectors are recalculated afterward to keep the building left of the panel. scripts/check-building-views.mjs tests a synthetic obstacle and 9 buildings x 4 starting directions using real map geometry without textures.

Limits: boxes are conservative rather than exact meshes. Cache invalidation does not track child-only geometry/transform edits when the root matrix stays unchanged. Visibility is not guaranteed for every building pixel; transition paths are not collision-safe throughout. Dynamic maps need explicit cache invalidation or a new index.'''),
('7. Klik karakter dan urutan frame', '7. Character clicks and frame ordering', '''PathCharacter menghentikan propagation klik dan mengabaikan drag dengan event.delta>4. Jika ID yang diklik sama dengan followedCharacterId, togglePose(id) dijalankan. Jika berbeda, followCharacter(id) dijalankan tanpa mengubah pose.

```ts
if (useIslandStore.getState().followedCharacterId === id)
  togglePose(id);
else followCharacter(id);
```

Static berarti action animasi dihentikan dan pose asli model dipulihkan, bukan menghentikan perpindahan pada road graph. Pause walk tetap kontrol terpisah. Boby memakai Walking.004, Duckey walk. facingOffset mengoreksi orientasi asset sebelum menghitung arah kamera.

characterTracking adalah Map di luar Zustand: key ID -> Group + facingOffset. PathCharacter mendaftarkan root pada mount dan menghapus referensi yang sama saat unmount. Posisi berubah langsung pada objek, bukan state React setiap frame.

| Prioritas | Tugas |
| --- | --- |
| -2 | Flag OrbitControls dan auto-rotate |
| -1 | Update internal OrbitControls dari Drei |
| -0.75 | PathCharacter bergerak pada road graph |
| -0.5 | Kamera mengikuti posisi terbaru |
| 0 | Proyeksi label dan update frame lain |

Posisi karakter di-update sebelum kamera; label diproyeksikan sesudah kamera. Ini mengurangi lag satu frame. Movement tetap delta-based; time scale animasi asset tidak diganti oleh fokus.''', '''PathCharacter stops click propagation and ignores drags with event.delta>4. If the clicked ID already equals followedCharacterId, it calls togglePose(id). Otherwise it calls followCharacter(id) without changing the pose.

```ts
if (useIslandStore.getState().followedCharacterId === id)
  togglePose(id);
else followCharacter(id);
```

Static stops the animation action and restores the original model pose; it does not stop road-graph movement. Pause walk is independent. Boby uses Walking.004 and Duckey uses walk. facingOffset corrects asset orientation before calculating camera direction.

characterTracking is a Map outside Zustand: ID -> Group + facingOffset. PathCharacter registers its root on mount and removes that same reference on unmount. Positions mutate on the object rather than through React state each frame.

| Priority | Responsibility |
| --- | --- |
| -2 | OrbitControls flags and auto-rotation |
| -1 | Drei OrbitControls internal update |
| -0.75 | PathCharacter road-graph movement |
| -0.5 | Camera follows the updated position |
| 0 | Label projection and other frame updates |

Character movement updates before the camera; labels project afterward, reducing one-frame lag. Movement remains delta-based; focus does not change asset animation time scale.'''),
('8. Follow camera, transisi dan POV', '8. Follow camera, transitions and POV', '''IslandCamera mempertahankan kamera orthographic untuk overview/gedung. Kamera perspective terpisah digunakan untuk karakter: FOV 55 derajat, near 0.02, far 120, aspect mengikuti viewport. OrbitControls tetap terhubung ke kamera overview agar tidak melawan lookAt pada follow camera.

```ts
yaw = object.rotation.y - facingOffset + povAngle;
target = [x, y + 0.38, z];
cameraPosition = [x + sin(yaw)*1.6, y + 0.65,
                  z + cos(yaw)*1.6];
```

POV depan memakai povAngle=0; belakang PI. Kamera depan mundur seiring karakter maju; kamera belakang mengikuti dari belakang. Tinggi mata 0,65 unit lebih rendah daripada kamera map, sehingga karakter tampak menghadap kamera pada POV depan.

Saat masuk, tinggi view orthographic disetarakan pada bidang target dengan distance=visibleHeight/(2*tan(FOV/2)). GSAP menaikkan progress 0..1 selama 1,25 detik, power3.inOut. Titik tujuan diperbarui mengikuti karakter, ditambah lift berbentuk sin(PI*progress) pada lintasan masuk. Ini pendekatan kecocokan framing pada satu bidang; perspective dan orthographic tidak identik untuk semua kedalaman.

Saat Back/Escape, snapshot overview dipulihkan pada kamera tersembunyi. Perspective bergerak menuju framing setara snapshot, lalu renderer dipindah ke orthographic. Auto-rotate aktif lagi setelah transisi. Tween dibatalkan pada pergantian mode; cleanup unmount memulihkan kamera default.

characterPov di Zustand bernilai front/back. Tombol Switch to back/front view men-toggle field tersebut, bukan motion. GSAP menginterpolasi sudut 0..PI selama 1,25 detik, lalu rumus follow dihitung setiap frame. Kamera tetap mengikuti jalan selama switch. Reduced motion melewati tween masuk, keluar dan pergantian POV. Setiap fokus baru dimulai dari front.

safeFollowPosition memendekkan segmen target-kamera sebelum box penghalang (margin 0,12, minimum jarak 0,04). Smoothing memakai blend=1-exp(-5*min(delta,0.05)); hasilnya dicek ulang. Pemeriksaan ini membantu posisi follow, tetapi tidak menjamin lintasan masuk/keluar bebas gedung atau seluruh karakter selalu terlihat. Box yang memuat target dilewati.''', '''IslandCamera keeps the orthographic camera for overview/buildings. A separate perspective camera follows characters: FOV 55 degrees, near 0.02, far 120, viewport-driven aspect. OrbitControls stays attached to the overview camera so it cannot fight the follow camera's lookAt.

```ts
yaw = object.rotation.y - facingOffset + povAngle;
target = [x, y + 0.38, z];
cameraPosition = [x + sin(yaw)*1.6, y + 0.65,
                  z + cos(yaw)*1.6];
```

Front POV uses povAngle=0; back uses PI. The front camera retreats as the character advances; back POV trails behind. Eye height is 0.65 units, lower than the map camera, presenting the character toward the camera in front view.

On entry, orthographic visible height is matched at the target plane using distance=visibleHeight/(2*tan(FOV/2)). GSAP advances progress 0..1 over 1.25 seconds with power3.inOut. The destination keeps tracking the character, with a sin(PI*progress) lift along entry. This matches framing on one plane; perspective and orthographic projections cannot match at all depths.

On Back/Escape, the hidden overview camera restores the snapshot. Perspective moves toward equivalent snapshot framing, then rendering returns to orthographic. Auto-rotation resumes after the transition. Mode changes cancel tweens; unmount cleanup restores the default camera.

Zustand characterPov stores front/back. Switch to back/front view toggles that field, not motion. GSAP interpolates the angle 0..PI over 1.25 seconds, and the follow formula updates every frame. Road movement continues during switching. Reduced motion skips entry, exit and POV tweens. Every new follow session starts at front.

safeFollowPosition shortens the target-camera segment before obstacle boxes (0.12 margin, 0.04 minimum distance). Smoothing uses blend=1-exp(-5*min(delta,0.05)), then rechecks the result. This helps follow positioning but does not guarantee obstruction-free entry/exit paths or visibility of the entire character. Boxes containing the target are skipped.'''),
('9. State dan tanggung jawab tiap file', '9. State and file responsibilities', '''State useIslandStore tidak dipersist. Refresh halaman mengembalikan nilai awal. selectedBuildingCategory default all; focusedBuildingId/followedCharacterId default null; characterPov default front; staticPoses terpisah per ID. isWalking dan cameraResetKey meneruskan fondasi Chapter 1.

Tabel berikut menjelaskan tiap modul Chapter 2. Source lengkap bernomor baris beserta SHA-256 ada pada lampiran; nomor merujuk snapshot, bukan nomor baris permanen.''', '''useIslandStore is not persisted. A page refresh restores defaults: selectedBuildingCategory=all, focusedBuildingId/followedCharacterId=null, characterPov=front. staticPoses remains keyed by character ID. isWalking and cameraResetKey continue Chapter 1 behavior.

The following table explains each Chapter 2 module. The appendix includes complete line-numbered sources and SHA-256 hashes; line numbers belong to this snapshot, not permanent references.'''),
('10. Panduan perubahan step by step', '10. Step-by-step extension guide', '''Menambahkan gedung:

1. Jalankan node scripts/inspect-assets.mjs untuk melihat struktur/ukuran asset. Inspeksi posisi mesh atap pada map dengan transform yang sama seperti config/island.ts.
2. Tambahkan BuildingDefinition ke config/buildings.ts. Gunakan ID unik, kategori campus/public-service/store, position world-space dan nama roofMesh yang benar.
3. Tambahkan deskripsi ke config/buildingDetails.ts menggunakan ID sama.
4. Uji All dan filter kategori. Putar kamera untuk memastikan label tetap tepat di atas atap.
5. Klik label, cek zoom, sudut dan panel pada desktop/mobile; Back harus kembali ke view sebelumnya.
6. Jalankan check-building-views. Jangan hanya mempercayai anchor lama jika transform map berubah.

Menambahkan kategori: perluas BuildingCategory di types/building.ts, tambah buildingCategories dan cabang SVG di BuildingCategoryIcon. All tetap hanya BuildingCategoryFilter. Perbarui deskripsi/tes dan dokumentasi jumlah label.

Mengatur kamera: di IslandCamera ubah 1.6 untuk jarak, 0.65 untuk tinggi kamera, 0.38 untuk target, FOV pada PerspectiveCamera, serta duration/ease tween. Hindari menambah posisi karakter ke Zustand tiap frame. Setelah mengubah posisi map, ukur ulang buildings dan roads.

Mengubah label: CharacterPopovers mengatur konten; PathCharacter mengatur proyeksi anchor. Saat fokus, jangan mengembalikan nama/motion di atas tombol switch. CharacterFollowPanel boleh tetap menampilkan status bawah. Jangan memakai Html portal baru hanya untuk label; overlay DOM dipertahankan dari perbaikan lifecycle Chapter 1.''', '''To add a building:

1. Run node scripts/inspect-assets.mjs to inspect asset structure/dimensions. Measure the roof mesh using the same map transform as config/island.ts.
2. Add a BuildingDefinition to config/buildings.ts with a unique ID, campus/public-service/store category, world-space position and valid roofMesh name.
3. Add a description to config/buildingDetails.ts using that ID.
4. Test All and category filters. Rotate the view to confirm the label remains above the roof.
5. Click the label and check zoom, angle and panel on desktop/mobile; Back must restore the prior view.
6. Run check-building-views. Do not reuse old anchors blindly after changing the map transform.

To add a category, extend BuildingCategory in types/building.ts, add buildingCategories and an SVG branch in BuildingCategoryIcon. All remains only a BuildingCategoryFilter. Update descriptions/tests and label-count documentation.

Camera tuning: in IslandCamera, 1.6 controls distance, 0.65 camera height, 0.38 target height. Adjust PerspectiveCamera FOV and tween duration/ease as needed. Avoid putting per-frame character positions in Zustand. Re-measure buildings and roads after map-transform changes.

Label changes: CharacterPopovers owns content; PathCharacter owns anchor projection. During follow, retain only the switch button above the character. CharacterFollowPanel can retain bottom status. Do not reintroduce an Html portal just for labels; the DOM overlay preserves the Chapter 1 lifecycle fix.'''),
('11. Verifikasi dan batasan', '11. Verification and limitations', '''Hasil perintah aktual tersedia pada chapter-2-verification.txt. Lint/typecheck memeriksa kode; build memeriksa kompilasi produksi; road check memeriksa jaringan; building check memeriksa geometri tanpa tekstur. Tidak satu pun membuktikan framing visual di browser. Dokumen PDF diperiksa terpisah dari pengujian aplikasi.

Checklist manual setelah menjalankan aplikasi:

- All memiliki 9 label, Campus 3, Public Service 2, Store 4, dikurangi label di luar viewport.
- Pergantian menu memiliki bounce; reduced motion menonaktifkannya.
- Fokus setiap gedung: gedung kiri/panel kanan, mobile panel bawah, sisi gelap, sudut tidak tertutup parah.
- Back/Escape mengembalikan zoom dan sudut overview sebelumnya; kategori tidak di-reset.
- Klik pertama Boby/Duckey tidak mengubah motion; klik ulang saat fokus men-toggle pose tanpa menghentikan jalan.
- Saat fokus, di atas karakter hanya tombol switch; POV belakang/depan berubah halus dan tidak mengubah pose.
- Back/Escape dari follow bertransisi 1,25 detik dan auto-rotate kembali. Uji klik Back saat transisi masuk belum selesai.
- Uji Pause/Resume, belokan, dekat tembok, resize, reduced motion, serta browser console.

Keterbatasan saat ini: label dapat overlap/tertutup; anchor dan zoom bersifat manual/heuristik; bounding box bukan physics; transisi perspektif/orthographic dapat berbeda pada kedalaman; map besar dengan ribuan mesh tetap membutuhkan optimasi. State tidak disimpan lintas refresh. Deskripsi bukan data gedung nyata.''', '''Actual command results are recorded in chapter-2-verification.txt. Lint/typecheck validate code; build checks production compilation; road checks validate navigation; building checks validate geometry without textures. None proves visual browser framing. PDF quality is verified separately from application behavior.

Manual checklist after starting the app:

- All has 9 labels, Campus 3, Public Service 2 and Store 4, excluding offscreen labels.
- Menu changes bounce; reduced motion disables the animation.
- Focus each building: left building/right panel, bottom panel on mobile, darker edges and no severe foreground obstruction.
- Back/Escape restores the previous overview zoom/angle; the category remains selected.
- First Boby/Duckey click preserves motion; repeated focused clicks toggle pose while road movement continues.
- Focused overhead content contains only the switch button; back/front POV transitions smoothly without changing pose.
- Back/Escape from follow transitions for 1.25 seconds and resumes auto-rotation. Test Back during unfinished entry.
- Check Pause/Resume, turns, walls, resize, reduced motion and the browser console.

Current limits: labels can overlap/be occluded; anchors/zoom are manual or heuristic; bounding boxes are not physics; perspective/orthographic depth rendering differs; the large map with thousands of meshes still needs optimization. State does not survive refresh. Descriptions are sample content, not real building data.'''),
('12. Lampiran source snapshot', '12. Source snapshot appendix', '''Source berikut adalah salinan aktual saat dokumentasi dibuat. Setiap blok memiliki nomor baris dan hash SHA-256 untuk menelusuri perubahan. Ini bukan kode tambahan yang perlu disalin kembali ke aplikasi. Pembahasan pada bagian sebelumnya menjelaskan alur, alasan, rumus dan batasannya.''', '''The following is the actual source at documentation generation time. Each block has line numbers and a SHA-256 hash for traceability. It is not additional code to paste into the app. Earlier sections explain the flow, intent, formulas and limitations.'''),
]

files = [
('types/building.ts','Kontrak kategori dan anchor gedung; All hanya filter.','Building categories/anchors; All is filter-only.'),
('config/buildingCategories.ts','Daftar ID dan label menu.','Menu IDs and labels.'),
('config/buildings.ts','Sembilan gedung, kategori dan referensi roof mesh.','Nine buildings, categories and roof mesh references.'),
('config/buildingDetails.ts','Deskripsi dummy berdasarkan ID gedung.','Sample descriptions by building ID.'),
('stores/useIslandStore.ts','Sumber state interaksi; fokus eksklusif dan toggle POV.','Interaction state; exclusive focus and POV toggle.'),
('components/island/IslandExperience.tsx','Komposisi overlay berdasarkan mode.','Mode-dependent overlay composition.'),
('components/island/IslandScene.tsx','Menghubungkan kamera, map, anchor dan karakter.','Connects camera, map, anchors and characters.'),
('components/island/BuildingCategoryIcon.tsx','Icon SVG tanpa paket icon tambahan.','SVG icons without an extra icon package.'),
('components/island/BuildingCategoryMenu.tsx','Pengukuran tombol dan tween indikator bounce.','Button measurements and bouncing indicator tween.'),
('components/island/BuildingPopovers.tsx','Filter DOM label dan klik fokus gedung.','Filters DOM labels and handles building focus clicks.'),
('components/island/BuildingLabelAnchors.tsx','Proyeksi anchor dunia ke pixel layar.','Projects world anchors into screen pixels.'),
('components/island/BuildingFocusPanel.tsx','Deskripsi responsive, vignette, Back/Escape.','Responsive details, vignette, Back/Escape.'),
('components/three/SceneLighting.tsx','Interpolasi intensitas lampu fokus gedung.','Interpolates building-focus light intensities.'),
('lib/buildingVisibility.ts','Index bounding box dan pemilihan sudut pandang.','Bounding-box index and view-angle selection.'),
('lib/characterTracking.ts','Registry Group aktif di luar state React.','Active Group registry outside React state.'),
('lib/followCameraCollision.ts','Memendekkan segmen kamera sebelum obstacle.','Shortens camera segments before obstacles.'),
('components/island/IslandCamera.tsx','Snapshot, kamera ganda, tween masuk/keluar, POV dan follow.','Snapshots, dual cameras, entry/exit tweens, POV and follow.'),
('components/island/PathCharacter.tsx','Gerak jalan, registry, klik mode/pose dan anchor label.','Road movement, registry, mode/pose clicks and label anchors.'),
('components/island/CharacterPopovers.tsx','Label overview dan tombol POV saat fokus.','Overview labels and focused POV button.'),
('components/island/CharacterFollowPanel.tsx','Back/Escape dan status POV di bawah.','Back/Escape and bottom POV status.'),
('scripts/check-building-views.mjs','Pemeriksaan sintetis dan 36 view geometri nyata.','Synthetic tests and 36 actual-map geometry views.'),
]

package = json.loads((ROOT/'package.json').read_text())
manifest=[]
for lang in ['id','en']:
    en=lang=='en'
    parts=['# Tech Island - Chapter 2', 'Version 2.0 | 13 December 2026 | '+('English' if en else 'Bahasa Indonesia'),
           ('Building exploration and cinematic character cameras. Source-based guide and developer handoff.' if en else 'Eksplorasi gedung dan kamera karakter. Panduan berbasis source untuk handoff developer.')]
    for index,(idtitle,entitle,idbody,enbody) in enumerate(sections):
        parts += ['## '+(entitle if en else idtitle), enbody if en else idbody]
        if index==1:
            parts+=['### package.json snapshot', '\n'.join(['| Package | Range |','| --- | --- |'] + [f'| {name} | {version} |' for name,version in {**package['dependencies'], 'typescript':package['devDependencies']['typescript'], 'tailwindcss':package['devDependencies']['tailwindcss']}.items()])]
        if index==3:
            parts+=['### '+('Configured buildings' if en else 'Gedung terkonfigurasi')]
            table=['| Name | Category | World anchor |','| --- | --- | --- |']
            for name,cat,pos in re.findall(r'name: "([^"]+)", category: "([^"]+)", position: \[([^\]]+)\]',(ROOT/'config/buildings.ts').read_text()):
                table.append(f'| {name} | {cat} | {pos} |')
            parts.append('\n'.join(table))
        if index==8:
            parts.append('\n'.join(['| File | '+('Responsibility' if en else 'Tanggung jawab')+' |','| --- | --- |'] + [f'| {path} | {english if en else indo} |' for path,indo,english in files]))
        if index==11:
            for path,indo,english in files:
                raw=(ROOT/path).read_bytes(); source=raw.decode(); digest=hashlib.sha256(raw).hexdigest()
                if not en: manifest.append({'path':path,'sha256':digest,'lines':len(source.splitlines())})
                parts += ['### '+path, english if en else indo, 'SHA-256: '+digest,
                          '```'+('ts' if path.endswith(('.ts','.tsx')) else 'js'),
                          '\n'.join(f'{i:03}  {line}' for i,line in enumerate(source.splitlines(),1)), '```']
    (DOCS/f'tech-island-chapter-2.{lang}.md').write_text('\n\n'.join(parts)+'\n')
(DOCS/'chapter-2-source-manifest.json').write_text(json.dumps({'chapter':2,'version':'2.0','date':'2026-12-13','files':manifest},indent=2)+'\n')
print('Generated Chapter 2 ID/EN Markdown and source manifest.')
