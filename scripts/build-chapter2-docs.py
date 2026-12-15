"""Generate bilingual Chapter 2 guides and a line-numbered source snapshot.
Run with Python 3; application dependencies are not required.
"""
from pathlib import Path
import hashlib
import json
import re
import struct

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

Revisi 2.1 menambahkan Doctor, urutan motion dan panel custom appearance; rincian ada pada bagian 12. Label kantor menjadi Immigration Office dan Population Registry Office. Dokumen ini tetap Chapter 2, diperbarui 15 Desember 2026, bukan pembaruan gallery/Monster Rift. Chapter 1 tetap disimpan sebagai sejarah. Tidak ada API/backend, akun pengguna, database, atau persistensi state pada fitur Chapter 2.''', '''Chapter 1 established the scene, random road network, Boby, Duckey, pause/resume, poses and auto-rotation. Chapter 2 adds building exploration and interactive cameras while retaining the map and original characters.

- All, Campus, Public Service and Store menu with SVG icons and a bouncing selection indicator.
- Nine building popovers configured by name, category, world anchor and roofMesh.
- Click a building popover for close focus, an angle with fewer obstructions, sample description and focus lighting.
- First character click enters front follow without changing motion. Clicking that focused character toggles Walking/Static while road movement continues.
- Character follow uses a perspective camera, entry/exit transitions and a front/back POV switch.
- In focus, the character popover contains only the switch button. Overview labels retain names/motion; the bottom follow panel retains status.

Revision 2.1 adds Doctor, motion cycling and a custom appearance panel; see section 12. Office labels now read Immigration Office and Population Registry Office. This remains Chapter 2, updated 15 December 2026, not a gallery/Monster Rift update. Chapter 1 remains historical documentation. Chapter 2 adds no backend/API, accounts, database or state persistence.'''),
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

buildingDetails.ts menyimpan deskripsi dummy per ID. Teks UI berbahasa Inggris; label kantor saat ini Immigration Office dan Population Registry Office. ID internal kantor-imigrasi/kantor-kependudukan tetap stabil agar pemetaan deskripsi tidak putus.''', '''The building click sequence is:

1. BuildingPopovers calls focusBuilding(id).
2. IslandExperience hides labels, category menu and intro, then mounts BuildingFocusPanel.
3. IslandCamera saves position/target/zoom if no snapshot exists, then computes height, zoom and view angle.
4. GSAP interpolates position, target and zoom over 1.25 seconds with power3.inOut. Manual orbit, pan, zoom and auto-rotation stop during focus/transitions.
5. Desktop composition puts the building to the left and details to the right. At <=800px the panel moves below and the building is framed higher.
6. Back to island or Escape restores the snapshot. Characters keep moving unless Pause walk is active.

Zoom estimates height from the anchor: height=max(0.6, anchorY-0.25). Limits are 30..360; composition uses viewport height and a 2.6-world-unit width bound. This is a heuristic for this map, not automatic fitting of an entire mesh. New buildings/maps need framing adjustments.

SceneLighting fades ambient 1.4 -> 0.6 and directional 2.5 -> 1.2. A warm #fff5e6 spotlight increases 0 -> 65 toward the building. Intensity interpolation uses 1-exp(-4*delta). BuildingFocusPanel adds dark screen-edge gradients too; focus is not produced solely by 3D lights. This lighting responds only to focusedBuildingId, not character follow.

buildingDetails.ts stores sample descriptions by ID. UI labels now use Immigration Office and Population Registry Office. Internal IDs kantor-imigrasi/kantor-kependudukan remain stable so description mappings keep working.'''),
('6. Memilih sudut tanpa halangan', '6. Choosing a clearer view', '''getVisibilityIndex(root) menelusuri hanya root map, memperbarui world matrix, menghitung bounding box geometri dan menerapkannya ke matrixWorld. WeakMap menyimpan index berdasarkan root dan matrix root. Mesh transparan hampir tak terlihat dilewati; hanya box dengan maxY>0.12 menjadi blocker. Karakter tidak masuk index.

chooseBuildingView membuat 27 titik uji (3x3x3) pada volume perkiraan gedung. Box di footprint sendiri dikecualikan. Ray dari posisi kandidat ke tiap titik menghitung fraksi sampel tertutup. Jika arah awal bebas, arah dipertahankan. Jika terhalang, 16 sudut horizontal pada dua elevasi diuji. Cost = blocked*100 + turn*0.1 + elevationChange*0.2.

Sudut dengan cost terkecil dipilih. Vector right/up komposisi dihitung ulang setelah memilih sudut, agar gedung tetap berada di kiri panel. scripts/check-building-views.mjs menguji obstacle sintetis dan 9 gedung x 4 arah awal pada geometri map nyata, tanpa memuat tekstur.

Batasan: box bersifat konservatif dan bukan bentuk mesh presisi. Index tidak otomatis diperbarui bila hanya child geometry/transform berubah dan matrix root tetap. Tidak ada jaminan semua pixel gedung terlihat; transisi kamera juga belum collision-safe di seluruh lintasannya. Map dinamis memerlukan invalidasi cache atau index baru.''', '''getVisibilityIndex(root) traverses only the map root, updates world matrices, computes geometry bounding boxes and applies matrixWorld. A WeakMap caches the index by root and root matrix. Nearly invisible transparent meshes are skipped; only boxes with maxY>0.12 act as blockers. Characters are excluded.

chooseBuildingView generates 27 samples (3x3x3) over an estimated building volume. Boxes inside its own footprint are excluded. Rays from each candidate camera position to the samples measure blocked fraction. An unobstructed preferred view is retained. Otherwise, 16 horizontal angles at two elevations are tested. Cost = blocked*100 + turn*0.1 + elevationChange*0.2.

The lowest-cost angle wins. Composition right/up vectors are recalculated afterward to keep the building left of the panel. scripts/check-building-views.mjs tests a synthetic obstacle and 9 buildings x 4 starting directions using real map geometry without textures.

Limits: boxes are conservative rather than exact meshes. Cache invalidation does not track child-only geometry/transform edits when the root matrix stays unchanged. Visibility is not guaranteed for every building pixel; transition paths are not collision-safe throughout. Dynamic maps need explicit cache invalidation or a new index.'''),
('7. Klik karakter dan urutan frame', '7. Character clicks and frame ordering', '''PathCharacter menghentikan propagation klik dan mengabaikan drag dengan event.delta>4. Jika ID berbeda dari followedCharacterId, followCharacter(id) dijalankan tanpa mengubah motion. Klik ulang Boby/Duckey yang sedang difokuskan menjalankan togglePose(id). Doctor memiliki asset.motions sehingga klik ulang menjalankan cycleCharacterMotion, bukan toggle Static Pose.

```ts
if (useIslandStore.getState().followedCharacterId === id) {
  if (asset?.motions?.length) cycleMotion(id, asset.motions.length);
  else togglePose(id);
} else followCharacter(id);
```

Static berarti action animasi dihentikan dan pose asli model dipulihkan, bukan menghentikan perpindahan pada road graph. Pause walk tetap kontrol terpisah. Boby memakai Walking.004, Duckey walk. facingOffset mengoreksi orientasi asset sebelum menghitung arah kamera.

characterTracking adalah Map di luar Zustand: key ID -> Group + facingOffset. PathCharacter mendaftarkan root pada mount dan menghapus referensi yang sama saat unmount. Posisi berubah langsung pada objek, bukan state React setiap frame.

| Prioritas | Tugas |
| --- | --- |
| -2 | Flag OrbitControls dan auto-rotate |
| -1 | Update internal OrbitControls dari Drei |
| -0.75 | PathCharacter bergerak pada road graph |
| -0.55 | View offset untuk ruang panel Doctor |
| -0.5 | Kamera mengikuti posisi terbaru |
| 0 | Proyeksi label dan update frame lain |

Posisi karakter di-update sebelum kamera; label diproyeksikan sesudah kamera. Ini mengurangi lag satu frame. Movement tetap delta-based; time scale animasi asset tidak diganti oleh fokus.''', '''PathCharacter stops click propagation and ignores drags with event.delta>4. Clicking an ID other than followedCharacterId calls followCharacter(id) without changing motion. Repeated focused clicks toggle Boby/Duckey's static pose. Doctor defines asset.motions, so repeated clicks call cycleCharacterMotion instead of toggling Static Pose.

```ts
if (useIslandStore.getState().followedCharacterId === id) {
  if (asset?.motions?.length) cycleMotion(id, asset.motions.length);
  else togglePose(id);
} else followCharacter(id);
```

Static stops the animation action and restores the original model pose; it does not stop road-graph movement. Pause walk is independent. Boby uses Walking.004 and Duckey uses walk. facingOffset corrects asset orientation before calculating camera direction.

characterTracking is a Map outside Zustand: ID -> Group + facingOffset. PathCharacter registers its root on mount and removes that same reference on unmount. Positions mutate on the object rather than through React state each frame.

| Priority | Responsibility |
| --- | --- |
| -2 | OrbitControls flags and auto-rotation |
| -1 | Drei OrbitControls internal update |
| -0.75 | PathCharacter road-graph movement |
| -0.55 | View offset leaves space for Doctor's panel |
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
('12. Doctor dan custom appearance', '12. Doctor and custom appearance', '''Doctor memakai public/models/characters/Doctor.glb. Config menempatkannya di inner-s dengan scale 0.42, tinggi sekitar 0.75 world unit, speed dasar 0.65, labelHeight 0.85 dan animationTimeScale 1. Semua animasi memakai loop. Ini karakter ketiga selain Boby dan Duckey.

### Motion dan kecepatan

| Clip | Durasi | Multiplier | Gerakan |
| --- | --- | --- | --- |
| Walk | 1.07 s | 1 | Jalan, 0.65 world unit/detik; default |
| Idle | 3.20 s | 0 | Berhenti di tempat; clip Idle tetap diputar |
| Run | 0.73 s | 2 | Lari, 1.30 world unit/detik |
| Wave | 2.40 s | 1 | Melambaikan tangan sambil bergerak 0.65 world unit/detik |

Urutan config adalah Walk -> Idle -> Run -> Wave -> Walk. Klik pertama hanya fokus; klik selanjutnya melakukan cycle. Idle berbeda dari Static Pose: Idle adalah animation clip aktif, sedangkan posisi jalannya tidak bertambah. Pause walk menghentikan perpindahan dan playback semua karakter. Back, fokus ulang dan switch POV tidak mereset pilihan motion.

asset.motions berisi clip, label dan speedMultiplier. PathCharacter menghitung movementSpeed = speed * speedMultiplier untuk road graph maupun fallback path. characterMotionIndices menyimpan index per ID. cycleCharacterMotion maju satu index dengan modulo; setCharacterMotion dipakai dropdown dan menolak index non-integer/di luar rentang. Kedua input memakai state yang sama agar tidak saling bertentangan.

### Panel kustomisasi

DoctorCustomizationPanel hanya dipasang saat followedCharacterId bernilai doctor. Desktop >900px menampilkan panel 320px di kanan; layar kecil menampilkan panel bawah dengan max-height 36dvh dan scroll. Dropdown movement memilih clip, sementara field appearance mengubah state secara langsung. Panel berbahasa Inggris, label input terhubung via useId dan checkbox dapat diakses dengan keyboard.

| Kontrol | Pilihan |
| --- | --- |
| Hairstyle | Side part atau Bald |
| Hair color | Original, Espresso, Soft black, Chestnut, Blonde, Silver |
| Coat color | Original, Ivory, Sea green, Navy, Lavender |
| Shirt color | Original, Powder blue, Rose, Cream, Sage |
| Wear tie / Stethoscope / ID badge | Tampilkan atau sembunyikan aksesori |
| Reset appearance | Warna Original, Side part, ketiga aksesori aktif |

Hair color dinonaktifkan saat Bald tetapi pilihan warnanya tidak dibuang. Bald menyembunyikan mesh rambut yang ada, bukan memasang asset baru. Reset appearance tidak mengganti motion, POV atau pause. State bertahan setelah keluar fokus, sampai refresh; tidak dipersist ke localStorage/backend. Status bawah follow Doctor digantikan panel ini agar tidak bertumpuk; popover di atas tetap hanya tombol switch POV.

### Alur data dan material

![Alur custom appearance Doctor](assets/chapter2-doctor-appearance.png)

1. DoctorCustomizationPanel memanggil updateDoctorAppearance atau setCharacterMotion pada store.
2. doctorAppearance berisi hairstyle, hairColor, coatColor, shirtColor, wearTie, wearStethoscope dan wearBadge. Reset meng-copy defaultDoctorAppearance.
3. DoctorModel berlangganan appearance dan memakai useMemo untuk memanggil doctorMeshAppearance.
4. config/doctorAppearance.ts memetakan node hasil GLTFLoader ke override color/visible. Nama diekspor GLB mengandung spasi; loader menormalisasikannya menjadi underscore.
5. Model menerima meshAppearance dan menjalankan applyMeshAppearance pada hasil SkeletonUtils.clone, bukan scene cache asli.
6. applyMeshAppearance menelusuri Mesh; menyimpan material/visibility awal; lalu hanya meng-clone MeshStandardMaterial pada bagian yang warnanya diganti.
7. Doctor memiliki satu material satin dan satu atlas swatch untuk semua mesh. Pada material salinan, map diatur null dan color diisi warna palette, sehingga hasil tidak sekadar tint warna atlas. Bagian lain tetap memakai atlas asli; tekstur/geometry/rig tidak diubah.
8. Saat warna berubah/unmount, cleanup memulihkan material/visibility dan dispose material salinan saja. Original mengembalikan material/atlas asli. Perubahan appearance tidak me-restart motion karena effect animasi memiliki dependency terpisah.

| Kelompok | Nama node setelah GLTFLoader |
| --- | --- |
| Hair | Hair_•_side_part |
| Coat + lapels + sleeves | Lab_coat_•_open_front, Lapels_and_welts, SleeveL, SleeveR |
| Shirt | Shirt_•_powder_blue |
| Tie | Tie_•_navy |
| Stethoscope | Stethoscope |
| Badge | ID_•_medical_staff |

Jas mencakup empat mesh agar badan, kerah dan kedua lengan tidak berbeda warna. Model umum tetap dapat digunakan Boby/Duckey; hanya DoctorModel yang memasang override Doctor.

### Framing kamera untuk panel

IslandCamera memakai PerspectiveCamera.setViewOffset, bukan memutar lookAt menjauhi Doctor. Offset desktop ditargetkan 184px ke kanan pada proyeksi agar Doctor tampak di kiri. Layar kecil memakai offset Y sebesar 19% tinggi viewport agar karakter terlihat di atas panel. Offset dihaluskan dengan 1-exp(-6*min(delta,0.05)); reduced motion langsung ke nilai akhir. Keluar fokus mengembalikan offset menuju nol. Follow dan switch POV tetap berjalan selama mengedit.

### Ekspresi wajah dan batasan asset

Hasil inspeksi Doctor.glb: 16 mesh, satu material, satu atlas, 4 animation clip. Mesh ekspresi yang tersedia hanya Expression • neutral; tidak ada morph target, channel animasi weights, atau tulang wajah seperti jaw/eye/brow. Head/Neck hanya tulang orientasi kepala. Karena itu dropdown Happy/Surprised belum tersedia; gambar referensi tidak membuktikan ekspresi tersebut ikut diekspor ke GLB. Untuk menambahkannya, sediakan mesh ekspresi alternatif atau morph target/rig wajah lalu ekspor ulang.

Pemeriksaan Boby menemukan 6 mesh/6 material tanpa tekstur; warna per bagian memungkinkan, tetapi panel custom belum diimplementasikan dan pemetaan bagian perlu inspeksi visual. Duckey hanya 1 mesh/1 material bertekstur; warna bagian tertentu memerlukan perubahan tekstur atau pemisahan mesh. Keduanya tidak memiliki morph target.

### Panduan pengembangan dan verifikasi

Untuk menambah warna, tambahkan value/label/color ke palette terkait di config/doctorAppearance.ts. Untuk aksesori baru, ekspor mesh terpisah, cek nama setelah loader, perluas DoctorAppearance/default/doctorParts/doctorMeshAppearance, lalu tambahkan kontrol panel dan pemeriksaan GLB. Jangan mengubah material cache secara langsung. Perubahan source harus diikuti regenerasi appendix/hash.

```sh
node scripts/inspect-assets.mjs --doctor
node --experimental-strip-types scripts/check-doctor-appearance.mjs
```

check-doctor-appearance memakai GLB asli tanpa decode tekstur browser: memeriksa mesh skinned yang ditarget, konsistensi warna jas/lengan, isolasi atlas dan instance kedua, toggle aksesori, playback keempat clip, cleanup dispose dan restorasi Original. Test tidak membuktikan framing visual atau warna final di layar. Uji manual: pilih Sea green/Rose/Bald, toggle aksesori, kembalikan Original, keluar/fokus ulang, reset saat Run, ganti POV, Pause/Resume dan resize desktop/mobile. Ekspresi wajah tidak ditambahkan karena data belum tersedia.''', '''Doctor uses public/models/characters/Doctor.glb. Configuration starts at inner-s with scale 0.42, approximately 0.75 world-unit height, base speed 0.65, labelHeight 0.85 and animationTimeScale 1. All clips loop. Doctor is the third character alongside Boby and Duckey.

### Motion and speed

| Clip | Duration | Multiplier | Movement |
| --- | --- | --- | --- |
| Walk | 1.07 s | 1 | Walking at 0.65 world units/second; default |
| Idle | 3.20 s | 0 | Stays in place while the Idle clip keeps playing |
| Run | 0.73 s | 2 | Runs at 1.30 world units/second |
| Wave | 2.40 s | 1 | Waves while moving at 0.65 world units/second |

Configuration order is Walk -> Idle -> Run -> Wave -> Walk. First click only focuses; subsequent clicks cycle motion. Idle differs from Static Pose: its clip plays while road position stops advancing. Pause walk stops movement and playback for all characters. Back, refocusing and POV switching preserve motion selection.

asset.motions contains clip, label and speedMultiplier. PathCharacter computes movementSpeed = speed * speedMultiplier for both road-graph and fallback-path movement. characterMotionIndices stores an index per ID. cycleCharacterMotion advances it with modulo; setCharacterMotion serves the dropdown and rejects non-integer/out-of-range indices. Both inputs share the same state.

### Customization panel

DoctorCustomizationPanel mounts only when followedCharacterId is doctor. Desktop >900px places a 320px panel on the right; smaller screens use a scrollable bottom panel with max-height 36dvh. Movement selects a clip; appearance fields update state directly. The English UI uses useId for connected input labels and keyboard-accessible checkboxes.

| Control | Choices |
| --- | --- |
| Hairstyle | Side part or Bald |
| Hair color | Original, Espresso, Soft black, Chestnut, Blonde, Silver |
| Coat color | Original, Ivory, Sea green, Navy, Lavender |
| Shirt color | Original, Powder blue, Rose, Cream, Sage |
| Wear tie / Stethoscope / ID badge | Show or hide accessories |
| Reset appearance | Original colors, Side part, all three accessories enabled |

Hair color is disabled for Bald but retains its selected value. Bald hides the existing hair mesh rather than loading another asset. Reset appearance preserves motion, POV and pause. Settings survive leaving focus until refresh; they are not persisted to localStorage/backend. This panel replaces Doctor's bottom follow status to avoid overlap; the overhead popover still contains only the POV switch.

### Data and material flow

![Doctor appearance flow](assets/chapter2-doctor-appearance.png)

1. DoctorCustomizationPanel calls store updateDoctorAppearance or setCharacterMotion.
2. doctorAppearance holds hairstyle, hairColor, coatColor, shirtColor, wearTie, wearStethoscope and wearBadge. Reset copies defaultDoctorAppearance.
3. DoctorModel subscribes to appearance and calls doctorMeshAppearance through useMemo.
4. config/doctorAppearance.ts maps GLTFLoader node names into color/visible overrides. Exported GLB names contain spaces; the loader normalizes them into underscores.
5. Model receives meshAppearance and calls applyMeshAppearance on its SkeletonUtils.clone instance, not the cached original scene.
6. applyMeshAppearance traverses Mesh objects, stores original material/visibility, and clones only MeshStandardMaterial instances that need recoloring.
7. Doctor shares one satin material and one swatch atlas across meshes. Each recolored material copy sets map=null and assigns the palette color, rather than merely tinting an atlas swatch. Other parts retain the original atlas; texture, geometry and rig remain unchanged.
8. On changes/unmount, cleanup restores materials/visibility and disposes only copied materials. Original restores the exact original material/atlas. Appearance edits do not restart motion because animation effects have separate dependencies.

| Group | Node names after GLTFLoader |
| --- | --- |
| Hair | Hair_•_side_part |
| Coat + lapels + sleeves | Lab_coat_•_open_front, Lapels_and_welts, SleeveL, SleeveR |
| Shirt | Shirt_•_powder_blue |
| Tie | Tie_•_navy |
| Stethoscope | Stethoscope |
| Badge | ID_•_medical_staff |

Coat covers four meshes so the body, lapels and both sleeves match. The shared Model remains usable by Boby/Duckey; only DoctorModel installs Doctor's overrides.

### Camera composition for the panel

IslandCamera uses PerspectiveCamera.setViewOffset rather than turning lookAt away from Doctor. Desktop projection targets a 184px horizontal offset so Doctor appears on the left. Small screens use a vertical offset of 19% viewport height to place the character above the panel. Smoothing uses 1-exp(-6*min(delta,0.05)); reduced motion applies the final value immediately. Leaving focus moves the offset toward zero. Follow and POV switching continue while editing.

### Facial expressions and asset limits

Doctor.glb inspection found 16 meshes, one material, one atlas and 4 animation clips. The only expression mesh is Expression • neutral. There are no morph targets, animation weight channels or facial bones such as jaw/eye/brow. Head/Neck control head orientation only. Happy/Surprised controls are therefore unavailable; reference artwork does not prove those expressions were exported. Add alternate expression meshes or morph targets/a facial rig and re-export to support them.

Boby inspection found 6 meshes/6 materials without textures, making per-part color changes possible, but no customization panel has been implemented and visual part mapping is still needed. Duckey has only 1 textured mesh/material; independent part colors need texture editing or mesh separation. Neither asset has morph targets.

### Extension and verification

To add colors, extend the relevant palette's value/label/color entries in config/doctorAppearance.ts. To add accessories, export separate meshes, inspect loader names, extend DoctorAppearance/default/doctorParts/doctorMeshAppearance, then add panel controls and GLB checks. Never mutate cached materials directly. Source edits require appendix/hash regeneration.

```sh
node scripts/inspect-assets.mjs --doctor
node --experimental-strip-types scripts/check-doctor-appearance.mjs
```

check-doctor-appearance loads the real GLB without browser texture decoding: it checks targeted skinned meshes, matching coat/sleeve colors, atlas and second-instance isolation, accessory visibility, all four clips, disposal cleanup and Original restoration. It does not prove visual framing or final on-screen colors. Manual checks: select Sea green/Rose/Bald, toggle accessories, restore Original, leave/refocus, reset during Run, switch POV, Pause/Resume and resize desktop/mobile. Facial expression controls were not added because the required data is absent.'''),
('13. Catatan perubahan Chapter 2', '13. Chapter 2 revision history', '''| Revisi | Tanggal | Perubahan |
| --- | --- | --- |
| 2.0 | 13 Desember 2026 | Kategori, pemetaan 9 gedung, fokus/lighting/deskripsi, sudut visibilitas, follow karakter, transisi masuk/keluar, switch POV |
| 2.1 | 15 Desember 2026 | Doctor sebagai karakter ketiga, motion Walk/Idle/Run/Wave, multiplier kecepatan, panel custom appearance, state dan material override terisolasi, reset appearance, framing panel, label kantor English, hasil inspeksi ekspresi dan Boby/Duckey |

Versi 2.1 tetap berada dalam Chapter 2. Source snapshot, manifest, diagram, verifikasi dan kedua bahasa diperbarui bersama. Chapter 1 tidak diubah. Fitur mobile React Native/negara-kota yang sempat dibahas belum diimplementasikan di web ini.''', '''| Revision | Date | Changes |
| --- | --- | --- |
| 2.0 | 13 December 2026 | Categories, 9-building mapping, focus/lighting/details, visibility angles, character follow, entry/exit transitions, POV switch |
| 2.1 | 15 December 2026 | Doctor as third character, Walk/Idle/Run/Wave, speed multipliers, custom appearance panel, isolated state/material overrides, appearance reset, panel framing, English office labels, facial-expression and Boby/Duckey inspection findings |

Version 2.1 remains within Chapter 2. Source snapshot, manifest, diagrams, verification and both languages are updated together. Chapter 1 remains unchanged. The discussed React Native/country-city mobile concept has not been implemented in this web app.'''),
('14. Lampiran source snapshot', '14. Source snapshot appendix', '''Source berikut adalah salinan aktual saat dokumentasi dibuat. Setiap blok memiliki nomor baris dan hash SHA-256 untuk menelusuri perubahan. Ini bukan kode tambahan yang perlu disalin kembali ke aplikasi. Pembahasan pada bagian sebelumnya menjelaskan alur, alasan, rumus dan batasannya.''', '''The following is the actual source at documentation generation time. Each block has line numbers and a SHA-256 hash for traceability. It is not additional code to paste into the app. Earlier sections explain the flow, intent, formulas and limitations.'''),
]

files = [
('types/island.ts','Kontrak motions, asset dan karakter reusable.','Reusable motion, asset and character contracts.'),
('config/island.ts','Konfigurasi tiga karakter, motion Doctor dan multiplier gerak.','Three-character configuration, Doctor clips and speed multipliers.'),
('config/doctorAppearance.ts','Palette, default appearance dan pemetaan mesh Doctor.','Palettes, appearance defaults and Doctor mesh mapping.'),
('components/island/DoctorCustomizationPanel.tsx','Kontrol movement/appearance responsive dan reset.','Responsive movement/appearance controls and reset.'),
('components/three/DoctorModel.tsx','Adapter state appearance ke override Model.','Adapts appearance state into Model overrides.'),
('components/three/Model.tsx','Clone rigged GLB, playback clip dan effect appearance terpisah.','Clones rigged GLB, plays clips and isolates appearance effects.'),
('lib/meshAppearance.ts','Material per-instance, toggle mesh dan cleanup.','Instance materials, mesh visibility and cleanup.'),
('scripts/inspect-assets.mjs','Inspeksi geometri dan animation clip termasuk --doctor.','Geometry and clip inspection, including --doctor.'),
('scripts/check-doctor-appearance.mjs','Verifikasi appearance pada geometri/rig GLB asli.','Validates appearance against actual GLB geometry/rig.'),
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
    parts=['# Tech Island - Chapter 2', 'Version 2.1 | 15 December 2026 | '+('English' if en else 'Bahasa Indonesia'),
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
        if index==13:
            for path,indo,english in files:
                raw=(ROOT/path).read_bytes(); source=raw.decode(); digest=hashlib.sha256(raw).hexdigest()
                if not en: manifest.append({'path':path,'sha256':digest,'lines':len(source.splitlines())})
                parts += ['### '+path, english if en else indo, 'SHA-256: '+digest,
                          '```'+('ts' if path.endswith(('.ts','.tsx')) else 'js'),
                          '\n'.join(f'{i:03}  {line}'.rstrip() for i,line in enumerate(source.splitlines(),1)), '```']
    (DOCS/f'tech-island-chapter-2.{lang}.md').write_text('\n\n'.join(parts)+'\n')
assets=[]
for filename in ['Doctor.glb', 'pinguin_boby.glb', 'duck_walk_free.glb']:
    path=ROOT/'public/models/characters'/filename
    raw=path.read_bytes(); size=struct.unpack_from('<I',raw,12)[0]; gltf=json.loads(raw[20:20+size])
    assets.append({'path':str(path.relative_to(ROOT)), 'sha256':hashlib.sha256(raw).hexdigest(),
                   'meshes':len(gltf.get('meshes',[])), 'materials':len(gltf.get('materials',[])),
                   'morphTargets':sum(len(p.get('targets',[])) for m in gltf.get('meshes',[]) for p in m['primitives']),
                   'animations':[a.get('name') for a in gltf.get('animations',[])]})
(DOCS/'chapter-2-source-manifest.json').write_text(json.dumps({'chapter':2,'version':'2.1','date':'2026-12-15','files':manifest,'assets':assets},indent=2)+'\n')
print('Generated Chapter 2 ID/EN Markdown and source manifest.')
