# Tech Island - Chapter 2

Version 2.1 | 15 December 2026 | Bahasa Indonesia

Eksplorasi gedung dan kamera karakter. Panduan berbasis source untuk handoff developer.

## 1. Ringkasan perubahan

Chapter 1 menyediakan scene, jaringan jalan acak, Boby, Duckey, pause/resume, pose, dan auto-rotate. Chapter 2 menambahkan eksplorasi gedung dan kamera interaktif tanpa mengganti map atau karakter.

- Menu All, Campus, Public Service, Store dengan icon SVG dan indikator bounce.
- Sembilan popover gedung berdasarkan konfigurasi nama, kategori, anchor dunia dan roofMesh.
- Klik popover: fokus gedung, zoom dekat, sudut dengan halangan lebih sedikit, deskripsi dummy dan pencahayaan fokus.
- Klik pertama karakter: fokus kamera depan tanpa mengubah motion. Klik ulang karakter yang difokuskan: Walking/Static; perjalanan tetap berlangsung.
- Follow karakter memakai perspective camera, transisi masuk/keluar dan tombol switch POV depan/belakang.
- Saat fokus, popover karakter hanya menampilkan tombol switch. Nama/motion tetap ada pada label overview dan panel status bawah saat follow.

Revisi 2.1 menambahkan Doctor, urutan motion dan panel custom appearance; rincian ada pada bagian 12. Label kantor menjadi Immigration Office dan Population Registry Office. Dokumen ini tetap Chapter 2, diperbarui 15 Desember 2026, bukan pembaruan gallery/Monster Rift. Chapter 1 tetap disimpan sebagai sejarah. Tidak ada API/backend, akun pengguna, database, atau persistensi state pada fitur Chapter 2.

## 2. Menjalankan dan library

Jalankan dari folder tech-island. Gunakan Node 22 dan Yarn 1.22.22; yarn.lock adalah lockfile aplikasi.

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

Transform kamera dan material 3D tetap properti Three.js, bukan class Tailwind. Nilai posisi DOM label berubah setiap frame melalui style.setProperty, agar tidak memicu render React setiap frame.

### package.json snapshot

| Package | Range |
| --- | --- |
| @react-three/drei | ^10.7.8 |
| @react-three/fiber | ^9.7.0 |
| gsap | ^3.15.0 |
| next | 16.5.1 |
| react | 19.2.8 |
| react-dom | 19.2.8 |
| three | ^0.185.1 |
| three-stdlib | ^2.36.1 |
| zustand | ^5.0.15 |
| typescript | ^5 |
| tailwindcss | ^4 |

## 3. Arsitektur dan alur

![Arsitektur Chapter 2](assets/chapter2-architecture.png)

IslandExperience memilih overlay berdasarkan state. IslandScene mempertahankan scene map dan karakter yang sama. Store menyimpan ID/mode, sedangkan referensi objek Three.js dan posisi frame disimpan di ref atau characterTracking.

![Alur mode kamera](assets/chapter2-flow.png)

Overview -> fokus gedung atau follow karakter adalah dua mode yang saling eksklusif. focusBuilding membersihkan followedCharacterId; followCharacter membersihkan focusedBuildingId. Back/Escape mengosongkan ID aktif dan mengembalikan snapshot posisi sebelum fokus, bukan selalu cameraConfig default. Reset view pada overview memakai cameraConfig. Kategori tetap tersimpan setelah kembali.

## 4. Pemetaan gedung dan filter

Pemetaan bersifat konfigurasi manual berdasarkan hasil inspeksi GLB, bukan deteksi otomatis tipe gedung. roofMesh menunjuk mesh atap sumber pengukuran; position adalah anchor [X,Y,Z] dalam world space, setelah scale/position map. Tidak ada object gedung lengkap yang dipisah otomatis dari GLB.

```ts
{ id: "electronic-store", name: "Electronic Store",
  category: "store", position: [-3, 0.95, -4.34],
  roofMesh: "Part5890_Part205Mtl_0" }
```

All merupakan filter, bukan kategori gedung. BuildingPopovers hanya memasang DOM sesuai kategori; callback BuildingLabelAnchors melewati ref yang null, sehingga label yang difilter tidak muncul lagi pada frame berikutnya. Filter tidak menghilangkan mesh gedung maupun karakter.

BuildingLabelAnchors memanggil Vector3.project(camera). Koordinat NDC diubah ke pixel: x=(ndc.x+1)*width/2; y=(1-ndc.y)*height/2. Label disembunyikan bila salah satu koordinat NDC berada di luar [-1,1]. Tidak ada penghindaran overlap atau occlusion pada label.

Menu memakai useLayoutEffect untuk mengukur offsetLeft/offsetWidth tombol aktif. GSAP menggeser/mengubah lebar indikator selama 0,55 detik, easing back.out(1.25). ResizeObserver menyesuaikan ukuran tanpa bounce saat resize. prefers-reduced-motion menonaktifkan animasinya. Icon Campus adalah graduation cap, Public Service bangunan institusi, Store storefront; All tanpa icon.

### Gedung terkonfigurasi

| Name | Category | World anchor |
| --- | --- | --- |
| Pallapa University | campus | -1.78, 4.18, -0.07 |
| Monata University | campus | 1.03, 4.18, -0.07 |
| Adella University | campus | 2.65, 1.45, -4.30 |
| Immigration Office | public-service | 1.41, 1.45, 2.73 |
| Population Registry Office | public-service | -3.57, 1.45, -6.40 |
| Electronic Store | store | -3, 0.95, -4.34 |
| Audio Store | store | -3.67, 0.95, -9.21 |
| Furniture Store | store | 5.62, 0.85, -9.11 |
| Shoes Store | store | 5.91, 0.85, 2.47 |

## 5. Fokus gedung, zoom dan pencahayaan

Urutan implementasi saat popover diklik:

1. BuildingPopovers memanggil focusBuilding(id).
2. IslandExperience menyembunyikan label, menu kategori dan intro, lalu memasang BuildingFocusPanel.
3. IslandCamera menyimpan snapshot position/target/zoom jika belum ada, menghitung tinggi gedung, zoom dan sudut pandang.
4. GSAP menginterpolasi posisi, target dan zoom selama 1,25 detik dengan power3.inOut. Orbit, pan, zoom manual dan auto-rotate berhenti selama fokus/transisi.
5. Pada desktop gedung digeser ke kiri, panel di kanan. Pada lebar <=800px panel di bawah dan gedung dikomposisikan lebih tinggi.
6. Back to island atau Escape kembali ke snapshot. Karakter terus berjalan kecuali Pause walk aktif.

Zoom menggunakan perkiraan tinggi anchor: height=max(0.6, anchorY-0.25). Batasnya 30..360; komposisi memakai tinggi viewport dan batas lebar 2,6 world unit. Ini heuristik map saat ini, bukan fitting otomatis seluruh mesh. Ukuran panel/zoom perlu dituning untuk gedung/map baru.

SceneLighting meredupkan ambient 1.4 -> 0.6 dan directional 2.5 -> 1.2. Spotlight hangat #fff5e6 naik 0 -> 65 ke gedung. Interpolasi intensitas memakai 1-exp(-4*delta). BuildingFocusPanel juga menambahkan gradient gelap pada kedua sisi layar; efek fokus bukan seluruhnya berasal dari lampu 3D. Lampu fokus ini hanya merespons focusedBuildingId, bukan mode karakter.

buildingDetails.ts menyimpan deskripsi dummy per ID. Teks UI berbahasa Inggris; label kantor saat ini Immigration Office dan Population Registry Office. ID internal kantor-imigrasi/kantor-kependudukan tetap stabil agar pemetaan deskripsi tidak putus.

## 6. Memilih sudut tanpa halangan

getVisibilityIndex(root) menelusuri hanya root map, memperbarui world matrix, menghitung bounding box geometri dan menerapkannya ke matrixWorld. WeakMap menyimpan index berdasarkan root dan matrix root. Mesh transparan hampir tak terlihat dilewati; hanya box dengan maxY>0.12 menjadi blocker. Karakter tidak masuk index.

chooseBuildingView membuat 27 titik uji (3x3x3) pada volume perkiraan gedung. Box di footprint sendiri dikecualikan. Ray dari posisi kandidat ke tiap titik menghitung fraksi sampel tertutup. Jika arah awal bebas, arah dipertahankan. Jika terhalang, 16 sudut horizontal pada dua elevasi diuji. Cost = blocked*100 + turn*0.1 + elevationChange*0.2.

Sudut dengan cost terkecil dipilih. Vector right/up komposisi dihitung ulang setelah memilih sudut, agar gedung tetap berada di kiri panel. scripts/check-building-views.mjs menguji obstacle sintetis dan 9 gedung x 4 arah awal pada geometri map nyata, tanpa memuat tekstur.

Batasan: box bersifat konservatif dan bukan bentuk mesh presisi. Index tidak otomatis diperbarui bila hanya child geometry/transform berubah dan matrix root tetap. Tidak ada jaminan semua pixel gedung terlihat; transisi kamera juga belum collision-safe di seluruh lintasannya. Map dinamis memerlukan invalidasi cache atau index baru.

## 7. Klik karakter dan urutan frame

PathCharacter menghentikan propagation klik dan mengabaikan drag dengan event.delta>4. Jika ID berbeda dari followedCharacterId, followCharacter(id) dijalankan tanpa mengubah motion. Klik ulang Boby/Duckey yang sedang difokuskan menjalankan togglePose(id). Doctor memiliki asset.motions sehingga klik ulang menjalankan cycleCharacterMotion, bukan toggle Static Pose.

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

Posisi karakter di-update sebelum kamera; label diproyeksikan sesudah kamera. Ini mengurangi lag satu frame. Movement tetap delta-based; time scale animasi asset tidak diganti oleh fokus.

## 8. Follow camera, transisi dan POV

IslandCamera mempertahankan kamera orthographic untuk overview/gedung. Kamera perspective terpisah digunakan untuk karakter: FOV 55 derajat, near 0.02, far 120, aspect mengikuti viewport. OrbitControls tetap terhubung ke kamera overview agar tidak melawan lookAt pada follow camera.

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

safeFollowPosition memendekkan segmen target-kamera sebelum box penghalang (margin 0,12, minimum jarak 0,04). Smoothing memakai blend=1-exp(-5*min(delta,0.05)); hasilnya dicek ulang. Pemeriksaan ini membantu posisi follow, tetapi tidak menjamin lintasan masuk/keluar bebas gedung atau seluruh karakter selalu terlihat. Box yang memuat target dilewati.

## 9. State dan tanggung jawab tiap file

State useIslandStore tidak dipersist. Refresh halaman mengembalikan nilai awal. selectedBuildingCategory default all; focusedBuildingId/followedCharacterId default null; characterPov default front; staticPoses terpisah per ID. isWalking dan cameraResetKey meneruskan fondasi Chapter 1.

Tabel berikut menjelaskan tiap modul Chapter 2. Source lengkap bernomor baris beserta SHA-256 ada pada lampiran; nomor merujuk snapshot, bukan nomor baris permanen.

| File | Tanggung jawab |
| --- | --- |
| types/island.ts | Kontrak motions, asset dan karakter reusable. |
| config/island.ts | Konfigurasi tiga karakter, motion Doctor dan multiplier gerak. |
| config/doctorAppearance.ts | Palette, default appearance dan pemetaan mesh Doctor. |
| components/island/DoctorCustomizationPanel.tsx | Kontrol movement/appearance responsive dan reset. |
| components/three/DoctorModel.tsx | Adapter state appearance ke override Model. |
| components/three/Model.tsx | Clone rigged GLB, playback clip dan effect appearance terpisah. |
| lib/meshAppearance.ts | Material per-instance, toggle mesh dan cleanup. |
| scripts/inspect-assets.mjs | Inspeksi geometri dan animation clip termasuk --doctor. |
| scripts/check-doctor-appearance.mjs | Verifikasi appearance pada geometri/rig GLB asli. |
| types/building.ts | Kontrak kategori dan anchor gedung; All hanya filter. |
| config/buildingCategories.ts | Daftar ID dan label menu. |
| config/buildings.ts | Sembilan gedung, kategori dan referensi roof mesh. |
| config/buildingDetails.ts | Deskripsi dummy berdasarkan ID gedung. |
| stores/useIslandStore.ts | Sumber state interaksi; fokus eksklusif dan toggle POV. |
| components/island/IslandExperience.tsx | Komposisi overlay berdasarkan mode. |
| components/island/IslandScene.tsx | Menghubungkan kamera, map, anchor dan karakter. |
| components/island/BuildingCategoryIcon.tsx | Icon SVG tanpa paket icon tambahan. |
| components/island/BuildingCategoryMenu.tsx | Pengukuran tombol dan tween indikator bounce. |
| components/island/BuildingPopovers.tsx | Filter DOM label dan klik fokus gedung. |
| components/island/BuildingLabelAnchors.tsx | Proyeksi anchor dunia ke pixel layar. |
| components/island/BuildingFocusPanel.tsx | Deskripsi responsive, vignette, Back/Escape. |
| components/three/SceneLighting.tsx | Interpolasi intensitas lampu fokus gedung. |
| lib/buildingVisibility.ts | Index bounding box dan pemilihan sudut pandang. |
| lib/characterTracking.ts | Registry Group aktif di luar state React. |
| lib/followCameraCollision.ts | Memendekkan segmen kamera sebelum obstacle. |
| components/island/IslandCamera.tsx | Snapshot, kamera ganda, tween masuk/keluar, POV dan follow. |
| components/island/PathCharacter.tsx | Gerak jalan, registry, klik mode/pose dan anchor label. |
| components/island/CharacterPopovers.tsx | Label overview dan tombol POV saat fokus. |
| components/island/CharacterFollowPanel.tsx | Back/Escape dan status POV di bawah. |
| scripts/check-building-views.mjs | Pemeriksaan sintetis dan 36 view geometri nyata. |

## 10. Panduan perubahan step by step

Menambahkan gedung:

1. Jalankan node scripts/inspect-assets.mjs untuk melihat struktur/ukuran asset. Inspeksi posisi mesh atap pada map dengan transform yang sama seperti config/island.ts.
2. Tambahkan BuildingDefinition ke config/buildings.ts. Gunakan ID unik, kategori campus/public-service/store, position world-space dan nama roofMesh yang benar.
3. Tambahkan deskripsi ke config/buildingDetails.ts menggunakan ID sama.
4. Uji All dan filter kategori. Putar kamera untuk memastikan label tetap tepat di atas atap.
5. Klik label, cek zoom, sudut dan panel pada desktop/mobile; Back harus kembali ke view sebelumnya.
6. Jalankan check-building-views. Jangan hanya mempercayai anchor lama jika transform map berubah.

Menambahkan kategori: perluas BuildingCategory di types/building.ts, tambah buildingCategories dan cabang SVG di BuildingCategoryIcon. All tetap hanya BuildingCategoryFilter. Perbarui deskripsi/tes dan dokumentasi jumlah label.

Mengatur kamera: di IslandCamera ubah 1.6 untuk jarak, 0.65 untuk tinggi kamera, 0.38 untuk target, FOV pada PerspectiveCamera, serta duration/ease tween. Hindari menambah posisi karakter ke Zustand tiap frame. Setelah mengubah posisi map, ukur ulang buildings dan roads.

Mengubah label: CharacterPopovers mengatur konten; PathCharacter mengatur proyeksi anchor. Saat fokus, jangan mengembalikan nama/motion di atas tombol switch. CharacterFollowPanel boleh tetap menampilkan status bawah. Jangan memakai Html portal baru hanya untuk label; overlay DOM dipertahankan dari perbaikan lifecycle Chapter 1.

## 11. Verifikasi dan batasan

Hasil perintah aktual tersedia pada chapter-2-verification.txt. Lint/typecheck memeriksa kode; build memeriksa kompilasi produksi; road check memeriksa jaringan; building check memeriksa geometri tanpa tekstur. Tidak satu pun membuktikan framing visual di browser. Dokumen PDF diperiksa terpisah dari pengujian aplikasi.

Checklist manual setelah menjalankan aplikasi:

- All memiliki 9 label, Campus 3, Public Service 2, Store 4, dikurangi label di luar viewport.
- Pergantian menu memiliki bounce; reduced motion menonaktifkannya.
- Fokus setiap gedung: gedung kiri/panel kanan, mobile panel bawah, sisi gelap, sudut tidak tertutup parah.
- Back/Escape mengembalikan zoom dan sudut overview sebelumnya; kategori tidak di-reset.
- Klik pertama Boby/Duckey tidak mengubah motion; klik ulang saat fokus men-toggle pose tanpa menghentikan jalan.
- Saat fokus, di atas karakter hanya tombol switch; POV belakang/depan berubah halus dan tidak mengubah pose.
- Back/Escape dari follow bertransisi 1,25 detik dan auto-rotate kembali. Uji klik Back saat transisi masuk belum selesai.
- Uji Pause/Resume, belokan, dekat tembok, resize, reduced motion, serta browser console.

Keterbatasan saat ini: label dapat overlap/tertutup; anchor dan zoom bersifat manual/heuristik; bounding box bukan physics; transisi perspektif/orthographic dapat berbeda pada kedalaman; map besar dengan ribuan mesh tetap membutuhkan optimasi. State tidak disimpan lintas refresh. Deskripsi bukan data gedung nyata.

## 12. Doctor dan custom appearance

Doctor memakai public/models/characters/Doctor.glb. Config menempatkannya di inner-s dengan scale 0.42, tinggi sekitar 0.75 world unit, speed dasar 0.65, labelHeight 0.85 dan animationTimeScale 1. Semua animasi memakai loop. Ini karakter ketiga selain Boby dan Duckey.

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

check-doctor-appearance memakai GLB asli tanpa decode tekstur browser: memeriksa mesh skinned yang ditarget, konsistensi warna jas/lengan, isolasi atlas dan instance kedua, toggle aksesori, playback keempat clip, cleanup dispose dan restorasi Original. Test tidak membuktikan framing visual atau warna final di layar. Uji manual: pilih Sea green/Rose/Bald, toggle aksesori, kembalikan Original, keluar/fokus ulang, reset saat Run, ganti POV, Pause/Resume dan resize desktop/mobile. Ekspresi wajah tidak ditambahkan karena data belum tersedia.

## 13. Catatan perubahan Chapter 2

| Revisi | Tanggal | Perubahan |
| --- | --- | --- |
| 2.0 | 13 Desember 2026 | Kategori, pemetaan 9 gedung, fokus/lighting/deskripsi, sudut visibilitas, follow karakter, transisi masuk/keluar, switch POV |
| 2.1 | 15 Desember 2026 | Doctor sebagai karakter ketiga, motion Walk/Idle/Run/Wave, multiplier kecepatan, panel custom appearance, state dan material override terisolasi, reset appearance, framing panel, label kantor English, hasil inspeksi ekspresi dan Boby/Duckey |

Versi 2.1 tetap berada dalam Chapter 2. Source snapshot, manifest, diagram, verifikasi dan kedua bahasa diperbarui bersama. Chapter 1 tidak diubah. Fitur mobile React Native/negara-kota yang sempat dibahas belum diimplementasikan di web ini.

## 14. Lampiran source snapshot

Source berikut adalah salinan aktual saat dokumentasi dibuat. Setiap blok memiliki nomor baris dan hash SHA-256 untuk menelusuri perubahan. Ini bukan kode tambahan yang perlu disalin kembali ke aplikasi. Pembahasan pada bagian sebelumnya menjelaskan alur, alasan, rumus dan batasannya.

### types/island.ts

Kontrak motions, asset dan karakter reusable.

SHA-256: 5fcfaf56b769a486cd98c654ce2bcf26217fbb524581854d3f43e06ab473e0b0

```ts

001  export type Vector3Tuple = [number, number, number];
002
003  export type ModelAsset = {
004    url: string;
005    position?: Vector3Tuple;
006    rotation?: Vector3Tuple;
007    scale?: number;
008  };
009
010  export type CharacterAsset = ModelAsset & {
011    walkClip?: string;
012    // First item is the default; focused clicks cycle through this sequence.
013    motions?: { clip: string; label: string; speedMultiplier: number }[];
014    animationTimeScale?: number;
015    facingOffset?: number;
016    hitArea?: { size: Vector3Tuple; position: Vector3Tuple };
017    labelHeight?: number;
018  };
019
020  export type IslandConfig = {
021    map: ModelAsset | null;
022    characters: IslandCharacter[];
023    path: Vector3Tuple[];
024    roads?: RoadNetwork;
025    walkingSpeed: number;
026  };
027
028  export type IslandCharacter = {
029    id: string;
030    name: string;
031    asset: CharacterAsset;
032    startNode?: string;
033    speed?: number;
034  };
035
036  export type RoadNetwork = {
037    nodes: Record<string, Vector3Tuple>;
038    edges: [string, string][];
039    start: string;
040  };

```

### config/island.ts

Konfigurasi tiga karakter, motion Doctor dan multiplier gerak.

SHA-256: 6de65721755507dfe3cf45d40d84bf90246b07eb666979554a52f9dada4f5190

```ts

001  import type { IslandConfig } from "@/types/island";
002  import { cityRoads } from "./roads";
003
004  // All coordinates use the same world space as the map.
005  export const islandConfig: IslandConfig = {
006    map: {
007      url: "/models/maps/jujutsu_shenanigans_map.glb",
008      // Center the 24-unit map footprint and bring the street to Y = 0.
009      scale: 2.45586606,
010      position: [2.26037928, -0.04367414, -3.11435782],
011    },
012    characters: [
013      {
014        id: "doctor",
015        name: "Doctor",
016        startNode: "inner-s",
017        speed: 0.65,
018        asset: {
019          url: "/models/characters/Doctor.glb",
020          walkClip: "Walk",
021          motions: [
022            { clip: "Walk", label: "Walk", speedMultiplier: 1 },
023            { clip: "Idle", label: "Idle", speedMultiplier: 0 },
024            { clip: "Run", label: "Run", speedMultiplier: 2 },
025            { clip: "Wave", label: "Wave", speedMultiplier: 1 },
026          ],
027          animationTimeScale: 1,
028          scale: 0.42,
029          facingOffset: 0,
030          labelHeight: 0.85,
031          hitArea: { size: [0.55, 0.8, 0.4], position: [0, 0.4, 0] },
032        },
033      },
034      {
035        id: "boby",
036        name: "Boby",
037        startNode: "west-junction",
038        asset: {
039          url: "/models/characters/pinguin_boby.glb",
040          walkClip: "Walking.004",
041          animationTimeScale: 1.3,
042          scale: 0.16,
043          position: [0, -0.0063, 0],
044          facingOffset: 0,
045        },
046      },
047      {
048        id: "duckey",
049        name: "Duckey",
050        startNode: "east-junction",
051        speed: 0.5,
052        asset: {
053          url: "/models/characters/duck_walk_free.glb",
054          walkClip: "walk",
055          animationTimeScale: 1,
056          scale: 1.3,
057          position: [0, 0.0247, 0],
058          facingOffset: 0,
059          hitArea: { size: [0.55, 0.65, 0.8], position: [0, 0.32, -0.07] },
060        },
061      },
062    ],
063    // First route: back and forth along the open cross-town street.
064    path: [
065      [-6.5, 0.008, -3],
066      [-2, 0.008, -3],
067      [-1.6, 0.033, -3],
068      [0.6, 0.033, -3],
069      [1.1, 0.008, -3],
070      [6.5, 0.008, -3],
071      // Return along the same street, including its raised crossing.
072      [1.1, 0.008, -3],
073      [0.6, 0.033, -3],
074      [-1.6, 0.033, -3],
075      [-2, 0.008, -3],
076    ],
077    walkingSpeed: 0.65,
078    roads: cityRoads,
079  };
080
081  export const cameraConfig = {
082    position: [16, 17, 19] as [number, number, number],
083    target: [0, 0.8, -1] as [number, number, number],
084    zoom: 85,
085    minZoom: 12,
086    maxZoom: 220,
087  };

```

### config/doctorAppearance.ts

Palette, default appearance dan pemetaan mesh Doctor.

SHA-256: a6cf9d6edb4caed4f3736065398124ab8b90aa4d8113ff5698894a3b40963056

```ts

001  import type { MeshAppearanceOverrides } from "../lib/meshAppearance";
002
003  export const hairColors = [
004    { value: "original", label: "Original" },
005    { value: "espresso", label: "Espresso", color: "#513526" },
006    { value: "black", label: "Soft black", color: "#292526" },
007    { value: "chestnut", label: "Chestnut", color: "#895337" },
008    { value: "blonde", label: "Blonde", color: "#c49b60" },
009    { value: "silver", label: "Silver", color: "#b3b5b8" },
010  ] as const;
011  export const coatColors = [
012    { value: "original", label: "Original" },
013    { value: "ivory", label: "Ivory", color: "#eee7db" },
014    { value: "sea-green", label: "Sea green", color: "#55968d" },
015    { value: "navy", label: "Navy", color: "#31485e" },
016    { value: "lavender", label: "Lavender", color: "#aaa0c5" },
017  ] as const;
018  export const shirtColors = [
019    { value: "original", label: "Original" },
020    { value: "powder-blue", label: "Powder blue", color: "#a6c2d2" },
021    { value: "rose", label: "Rose", color: "#b97e87" },
022    { value: "cream", label: "Cream", color: "#e7d8b8" },
023    { value: "sage", label: "Sage", color: "#93aa8b" },
024  ] as const;
025
026  export type DoctorAppearance = {
027    hairstyle: "side-part" | "bald";
028    hairColor: typeof hairColors[number]["value"];
029    coatColor: typeof coatColors[number]["value"];
030    shirtColor: typeof shirtColors[number]["value"];
031    wearTie: boolean;
032    wearStethoscope: boolean;
033    wearBadge: boolean;
034  };
035
036  export const defaultDoctorAppearance: DoctorAppearance = {
037    hairstyle: "side-part", hairColor: "original", coatColor: "original",
038    shirtColor: "original", wearTie: true, wearStethoscope: true, wearBadge: true,
039  };
040
041  // GLTFLoader sanitizes spaces/dots in exported node names. These are the names
042  // inspected on the loaded Doctor scene, rather than guessed material names.
043  export const doctorParts = {
044    hair: ["Hair_•_side_part"],
045    coat: ["Lab_coat_•_open_front", "Lapels_and_welts", "SleeveL", "SleeveR"],
046    shirt: ["Shirt_•_powder_blue"],
047    tie: ["Tie_•_navy"], stethoscope: ["Stethoscope"], badge: ["ID_•_medical_staff"],
048  } as const;
049
050  export function doctorMeshAppearance(appearance: DoctorAppearance): MeshAppearanceOverrides {
051    const color = (options: readonly { value: string; color?: string }[], value: string) => options.find((option) => option.value === value)?.color;
052    const overrides: MeshAppearanceOverrides = {};
053    for (const name of doctorParts.hair) overrides[name] = { visible: appearance.hairstyle !== "bald", color: color(hairColors, appearance.hairColor) };
054    for (const name of doctorParts.coat) overrides[name] = { color: color(coatColors, appearance.coatColor) };
055    for (const name of doctorParts.shirt) overrides[name] = { color: color(shirtColors, appearance.shirtColor) };
056    for (const name of doctorParts.tie) overrides[name] = { visible: appearance.wearTie };
057    for (const name of doctorParts.stethoscope) overrides[name] = { visible: appearance.wearStethoscope };
058    for (const name of doctorParts.badge) overrides[name] = { visible: appearance.wearBadge };
059    return overrides;
060  }

```

### components/island/DoctorCustomizationPanel.tsx

Kontrol movement/appearance responsive dan reset.

SHA-256: 4584f2897051f83a01c0efda3a1c885b0a7cf0865168392b796e97ea6cd39387

```ts

001  "use client";
002
003  import { useId, type ReactNode } from "react";
004  import { coatColors, hairColors, shirtColors, type DoctorAppearance } from "@/config/doctorAppearance";
005  import { islandConfig } from "@/config/island";
006  import { useIslandStore } from "@/stores/useIslandStore";
007
008  const selectClasses = "min-h-10 w-[48%] min-w-0 cursor-pointer rounded-lg border border-[#a8bfb6] bg-white px-2 py-1.5 text-sm text-[#203e36] focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-[#328d7d]";
009
010  function Field({ label, children }: { label: string; children: (id: string) => ReactNode }) {
011    const id = useId();
012    return <div className="flex items-center justify-between gap-3"><label htmlFor={id} className="text-sm text-[#29473f]">{label}</label>{children(id)}</div>;
013  }
014
015  export function DoctorCustomizationPanel() {
016    const appearance = useIslandStore((state) => state.doctorAppearance);
017    const update = useIslandStore((state) => state.updateDoctorAppearance);
018    const reset = useIslandStore((state) => state.resetDoctorAppearance);
019    const index = useIslandStore((state) => state.characterMotionIndices.doctor ?? 0);
020    const setMotion = useIslandStore((state) => state.setCharacterMotion);
021    const pov = useIslandStore((state) => state.characterPov);
022    const isWalking = useIslandStore((state) => state.isWalking);
023    const motions = islandConfig.characters.find((character) => character.id === "doctor")!.asset.motions!;
024
025    return <aside aria-labelledby="doctor-customize-title" className="absolute inset-x-3 bottom-3 z-20 max-h-[36dvh] overflow-y-auto overscroll-contain rounded-3xl border border-white/70 bg-[#faf9f3]/95 p-5 text-[#203e36] shadow-xl backdrop-blur-md min-[901px]:inset-x-auto min-[901px]:top-[108px] min-[901px]:right-6 min-[901px]:bottom-6 min-[901px]:w-[320px] min-[901px]:max-h-none min-[901px]:p-6">
026      <div className="mb-5 flex items-start justify-between gap-3">
027        <div>
028          <h2 id="doctor-customize-title" className="font-serif text-4xl leading-tight tracking-tight">Doctor</h2>
029          <p className="mt-1 text-xs text-[#536d68]">Doctor.glb · 4 animations</p>
030        </div>
031        <span className="rounded-full bg-[#e5efea] px-2.5 py-1 text-xs text-[#328d7d]">{pov === "front" ? "Front" : "Back"} view</span>
032      </div>
033
034      <fieldset className="mb-6 space-y-3">
035        <legend className="mb-3 w-full border-b border-[#cbd9d2] pb-2 text-sm font-semibold">Movement</legend>
036        <Field label="Animation">{(id) => <select id={id} value={index} onChange={(event) => setMotion("doctor", Number(event.target.value), motions.length)} className={selectClasses}>
037          {motions.map((motion, i) => <option key={motion.clip} value={i}>{motion.label}</option>)}
038        </select>}</Field>
039        <p role="status" className="text-xs leading-relaxed text-[#536d68]">{!isWalking ? "Paused with the island." : index === 1 ? "Standing still. Idle animation is playing." : index === 2 ? "Running at twice the walking speed." : "Moving at walking speed."}</p>
040      </fieldset>
041
042      <fieldset className="space-y-3">
043        <legend className="mb-3 w-full border-b border-[#cbd9d2] pb-2 text-sm font-semibold">Appearance</legend>
044        <Field label="Hairstyle">{(id) => <select id={id} value={appearance.hairstyle} onChange={(event) => update({ hairstyle: event.target.value as DoctorAppearance["hairstyle"] })} className={selectClasses}>
045          <option value="side-part">Side part</option><option value="bald">Bald</option>
046        </select>}</Field>
047        <Field label="Hair color">{(id) => <select id={id} value={appearance.hairColor} disabled={appearance.hairstyle === "bald"} onChange={(event) => update({ hairColor: event.target.value as DoctorAppearance["hairColor"] })} className={`${selectClasses} disabled:cursor-not-allowed disabled:opacity-40`}>
048          {hairColors.map((option) => <option key={option.value} value={option.value}>{option.label}</option>)}
049        </select>}</Field>
050        <Field label="Coat color">{(id) => <select id={id} value={appearance.coatColor} onChange={(event) => update({ coatColor: event.target.value as DoctorAppearance["coatColor"] })} className={selectClasses}>
051          {coatColors.map((option) => <option key={option.value} value={option.value}>{option.label}</option>)}
052        </select>}</Field>
053        <Field label="Shirt color">{(id) => <select id={id} value={appearance.shirtColor} onChange={(event) => update({ shirtColor: event.target.value as DoctorAppearance["shirtColor"] })} className={selectClasses}>
054          {shirtColors.map((option) => <option key={option.value} value={option.value}>{option.label}</option>)}
055        </select>}</Field>
056        {([
057          ["wearTie", "Wear tie"], ["wearStethoscope", "Stethoscope"], ["wearBadge", "ID badge"],
058        ] as const).map(([key, label]) => <Field key={key} label={label}>{(id) => <input id={id} type="checkbox" checked={appearance[key]} onChange={(event) => update({ [key]: event.target.checked })} className="size-5 cursor-pointer accent-[#328d7d] focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-[#328d7d]" />}</Field>)}
059      </fieldset>
060      <button type="button" onClick={reset} className="mt-6 w-full cursor-pointer rounded-xl border border-[#cbd9d2] px-4 py-2.5 text-sm font-semibold transition-colors hover:bg-[#e5efea] focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-[#328d7d]">Reset appearance</button>
061    </aside>;
062  }

```

### components/three/DoctorModel.tsx

Adapter state appearance ke override Model.

SHA-256: 151f6e442598246b25cf318252c5882e53788d75178ec12d2f249f8d1f91b66c

```ts

001  "use client";
002
003  import { useMemo } from "react";
004  import { Model, type ModelProps } from "./Model";
005  import { useIslandStore } from "@/stores/useIslandStore";
006  import { doctorMeshAppearance } from "@/config/doctorAppearance";
007
008  export function DoctorModel(props: ModelProps) {
009    const appearance = useIslandStore((state) => state.doctorAppearance);
010    const overrides = useMemo(() => doctorMeshAppearance(appearance), [appearance]);
011    return <Model {...props} meshAppearance={overrides} />;
012  }

```

### components/three/Model.tsx

Clone rigged GLB, playback clip dan effect appearance terpisah.

SHA-256: cc2b6170204a85f56dbeeef74b590e4c677762a396418cce7e4110d184ab93a4

```ts

001  "use client";
002
003  import { useAnimations, useGLTF } from "@react-three/drei";
004  import { useEffect, useMemo } from "react";
005  import { SkeletonUtils } from "three-stdlib";
006  import { LoopRepeat } from "three";
007  import type { ModelAsset } from "@/types/island";
008  import { applyMeshAppearance, type MeshAppearanceOverrides } from "@/lib/meshAppearance";
009
010  export type ModelProps = ModelAsset & { animationClip?: string; animationTimeScale?: number; paused?: boolean; meshAppearance?: MeshAppearanceOverrides };
011
012  export function Model({ url, position, rotation, scale = 1, animationClip, animationTimeScale = 1, paused = false, meshAppearance }: ModelProps) {
013    const { scene, animations } = useGLTF(url);
014    // Skeleton-aware cloning allows the same GLB to be reused independently.
015    const instance = useMemo(() => SkeletonUtils.clone(scene), [scene]);
016    const { actions, mixer } = useAnimations(animations, instance);
017
018    useEffect(() => {
019      if (meshAppearance) return applyMeshAppearance(instance, meshAppearance);
020    }, [instance, meshAppearance]);
021
022    useEffect(() => {
023      if (!animationClip) {
024        mixer.stopAllAction();
025        instance.updateMatrixWorld(true);
026        return;
027      }
028      const action = actions[animationClip];
029      if (!action) {
030        console.warn(`Animation "${animationClip}" not found in ${url}. Available: ${Object.keys(actions).join(", ")}`);
031        return;
032      }
033      action.reset().setLoop(LoopRepeat, Infinity).play();
034      // stop() restores the original property bindings (the exported static
035      // pose). paused/timeScale=0 would freeze an arbitrary walking frame.
036      return () => { action.stop(); };
037    }, [actions, animationClip, instance, mixer, url]);
038
039    useEffect(() => {
040      const action = animationClip ? actions[animationClip] : null;
041      action?.setEffectiveTimeScale(paused ? 0 : animationTimeScale);
042    }, [actions, animationClip, animationTimeScale, paused]);
043
044    return <primitive object={instance} position={position} rotation={rotation} scale={scale} dispose={null} />;
045  }

```

### lib/meshAppearance.ts

Material per-instance, toggle mesh dan cleanup.

SHA-256: 104db8222054948d605087e5b9433579d49069ea5953ce3fe1ff5f89be6ce462

```ts

001  import { Mesh, MeshStandardMaterial, type Object3D } from "three";
002
003  export type MeshAppearanceOverrides = Record<string, { visible?: boolean; color?: string }>;
004
005  // Override only an instance. Cached GLB geometry, textures and materials remain
006  // untouched; cleanup also makes this safe across React Strict Mode remounts.
007  export function applyMeshAppearance(root: Object3D, overrides: MeshAppearanceOverrides) {
008    const restore: (() => void)[] = [];
009    root.traverse((object) => {
010      if (!(object instanceof Mesh)) return;
011      const override = overrides[object.name];
012      if (!override) return;
013      const originalVisible = object.visible;
014      const originalMaterial = object.material;
015      if (override.visible !== undefined) object.visible = override.visible;
016      const cloned: MeshStandardMaterial[] = [];
017      if (override.color) {
018        const materials = (Array.isArray(originalMaterial) ? originalMaterial : [originalMaterial]).map((material) => {
019          if (!(material instanceof MeshStandardMaterial)) return material;
020          const copy = material.clone();
021          // Doctor uses one swatch atlas for all parts. Replacing its base-color
022          // map on this part gives the requested color instead of tinting a swatch.
023          copy.map = null;
024          copy.color.set(override.color!);
025          cloned.push(copy);
026          return copy;
027        });
028        object.material = Array.isArray(originalMaterial) ? materials : materials[0];
029      }
030      restore.push(() => {
031        object.visible = originalVisible;
032        object.material = originalMaterial;
033        for (const material of cloned) material.dispose();
034      });
035    });
036    return () => { for (const reset of restore) reset(); };
037  }

```

### scripts/inspect-assets.mjs

Inspeksi geometri dan animation clip termasuk --doctor.

SHA-256: f47602bc1e631563bce05caf30ce96be48738408b20262053bd2e425466653cb

```js

001  import fs from 'node:fs';
002  import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
003  import { Box3, Vector3, Raycaster, AnimationMixer } from 'three';
004  import assert from 'node:assert/strict';
005  globalThis.ProgressEvent ??= class ProgressEvent extends Event { constructor(type, data) { super(type); Object.assign(this, data); } };
006
007  const files = process.argv.includes('--doctor') ? ['characters/Doctor.glb'] : process.argv.includes('--duck') ? ['characters/duck_walk_free.glb'] : ['characters/pinguin_boby.glb', 'maps/jujutsu_shenanigans_map.glb'];
008  for (const file of files) {
009    const buffer = fs.readFileSync(new URL('../public/models/' + file, import.meta.url));
010    const jsonSize = buffer.readUInt32LE(12);
011    const json = JSON.parse(buffer.subarray(20, 20 + jsonSize).toString());
012    // Diagnostic geometry load only; skip browser-only texture decoding.
013    json.images = []; json.textures = [];
014    json.materials = (json.materials ?? []).map(m => ({ name: m.name, pbrMetallicRoughness: { baseColorFactor: m.pbrMetallicRoughness?.baseColorFactor } }));
015    const binary = buffer.subarray(20 + jsonSize + 8);
016    json.buffers = [{ byteLength: binary.length, uri: 'data:application/octet-stream;base64,' + binary.toString('base64') }];
017    const gltf = await new GLTFLoader().parseAsync(JSON.stringify(json), '');
018    gltf.scene.updateMatrixWorld(true);
019    const bounds = new Box3().setFromObject(gltf.scene);
020    console.log(file, 'bounds', bounds.min.toArray(), bounds.max.toArray(), 'size', bounds.getSize(new Vector3()).toArray());
021    console.log('animations', gltf.animations.map(clip => ({ name: clip.name, duration: clip.duration })));
022    if (process.argv.includes('--duck')) {
023      const snapshot = () => {
024        const values = [];
025        gltf.scene.traverse(node => values.push(...node.position.toArray(), ...node.quaternion.toArray(), ...node.scale.toArray()));
026        return values;
027      };
028      const original = snapshot();
029      const mixer = new AnimationMixer(gltf.scene);
030      const action = mixer.clipAction(gltf.animations.find(clip => clip.name === 'walk'));
031      action.play(); mixer.update(0.3);
032      assert.notDeepEqual(snapshot(), original, 'Walking must animate the model');
033      mixer.stopAllAction();
034      const restored = snapshot();
035      assert.ok(restored.every((value, i) => Math.abs(value - original[i]) < 0.000001), 'Stopping must restore the exported static pose');
036      action.reset().play(); mixer.update(0.3);
037      assert.notDeepEqual(snapshot(), original, 'Walking must restart after static pose');
038      console.log('Duckey animation toggle verified: walk -> static pose -> walk');
039    }
040    if (file.startsWith('maps')) {
041      const size = bounds.getSize(new Vector3());
042      const scale = 24 / Math.max(size.x, size.z);
043      const center = bounds.getCenter(new Vector3());
044      gltf.scene.scale.setScalar(scale);
045      gltf.scene.position.set(-center.x * scale, -bounds.min.y * scale, -center.z * scale);
046      gltf.scene.updateMatrixWorld(true);
047      if (process.argv.includes('--buildings')) {
048        const objects=[];
049        gltf.scene.traverse(child => {
050          if (!child.isMesh) return;
051          const box = new Box3().setFromObject(child);
052          const extent = box.getSize(new Vector3());
053          objects.push({child,box,extent,center:box.getCenter(new Vector3())});
054        });
055        const roofs=objects.filter(o=>o.child.name.includes('Part205Mtl')&&o.box.min.y>3&&o.extent.x>0.8&&o.extent.z>0.8&&o.extent.y<0.15);
056        const unique=[];
057        for(const roof of roofs.sort((a,b)=>b.box.max.y-a.box.max.y)) {
058          if(unique.some(o=>Math.abs(o.center.x-roof.center.x)<0.45&&Math.abs(o.center.z-roof.center.z)<0.45))continue;
059          unique.push(roof);
060          const walls=objects.filter(o=>!o.child.name.includes('Part205Mtl')&&Math.abs(o.center.x-roof.center.x)<0.85&&Math.abs(o.center.z-roof.center.z)<0.85&&o.box.max.y>roof.box.max.y-0.3&&o.box.max.y<roof.box.max.y+0.3).sort((a,b)=>(b.extent.x*b.extent.y+b.extent.z*b.extent.y+b.extent.x*b.extent.z)-(a.extent.x*a.extent.y+a.extent.z*a.extent.y+a.extent.x*a.extent.z));
061          console.log(roof.child.name, 'center/top',roof.center.x.toFixed(2),roof.center.z.toFixed(2),(roof.box.max.y-2.78142437).toFixed(2), 'trim',walls.slice(0,2).map(o=>o.child.material.color.getHexString()+':'+o.child.material.name));
062        }
063        continue;
064      }
065      if (process.argv.includes('--roads')) {
066        gltf.scene.traverse(child => {
067          if (!child.isMesh) return;
068          const box = new Box3().setFromObject(child);
069          if (child.name.includes('Part215Mtl')) console.log(child.name, box.min.toArray().map(n=>+n.toFixed(3)), box.max.toArray().map(n=>+n.toFixed(3)));
070        });
071        continue;
072      }
073      const ray = new Raycaster();
074      console.log('scale/position', scale, gltf.scene.position.toArray());
075      const heights = new Map();
076      for (let z = -3; z <= -3; z += 1) {
077        let row = '';
078        for(let x = -10; x <= 10; x += 0.5) {
079          ray.set(new Vector3(x, 30, z), new Vector3(0,-1,0));
080          const hit = ray.intersectObject(gltf.scene, true)[0];
081          const y = hit ? Math.round(hit.point.y * 10) / 10 : null;
082          if(y !== null) heights.set(y, (heights.get(y) ?? 0) + 1);
083          if (x >= -6.5 && x <= 6.5) console.log('road sample', x, z, hit?.point.y, hit?.object.name);
084          row += !hit ? ' ' : hit.point.y > 3.5 ? '#' : hit.point.y > 3 ? '+' : '.';
085        }
086        console.log(z.toFixed(1), row);
087      }
088      console.log('heights', [...heights].sort((a,b)=>b[1]-a[1]).slice(0,12));
089    }
090  }

```

### scripts/check-doctor-appearance.mjs

Verifikasi appearance pada geometri/rig GLB asli.

SHA-256: 7233e203acf3621c81e228d0e45dd1e757dc336ebf8652af67bfe8ae8016b21f

```js

001  import assert from 'node:assert/strict';
002  import fs from 'node:fs';
003  import { AnimationMixer, Texture } from 'three';
004  import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
005  import { clone } from 'three/examples/jsm/utils/SkeletonUtils.js';
006  import { defaultDoctorAppearance, doctorMeshAppearance, doctorParts } from '../config/doctorAppearance.ts';
007  import { applyMeshAppearance } from '../lib/meshAppearance.ts';
008
009  globalThis.ProgressEvent ??= class extends Event {};
010  const buffer = fs.readFileSync(new URL('../public/models/characters/Doctor.glb', import.meta.url));
011  const length = buffer.readUInt32LE(12);
012  const json = JSON.parse(buffer.subarray(20, 20 + length));
013  // Geometry/skeleton checks do not require browser texture decoding.
014  json.images = []; json.textures = [];
015  json.materials = json.materials.map((material) => ({ name: material.name, pbrMetallicRoughness: { roughnessFactor: 0.77 } }));
016  const binary = buffer.subarray(28 + length);
017  json.buffers = [{ byteLength: binary.length, uri: 'data:application/octet-stream;base64,' + binary.toString('base64') }];
018  const gltf = await new GLTFLoader().parseAsync(JSON.stringify(json), '');
019  const texture = new Texture();
020  gltf.scene.traverse((object) => { if (object.isMesh) object.material.map = texture; });
021  const instance = clone(gltf.scene);
022  const untouched = clone(gltf.scene);
023  for (const names of Object.values(doctorParts)) for (const name of names) {
024    assert.ok(instance.getObjectByName(name)?.isSkinnedMesh, `Missing skinned part: ${name}`);
025  }
026  const coat = instance.getObjectByName(doctorParts.coat[0]);
027  const sharedMaterial = coat.material;
028  let disposed = false;
029  let restore = applyMeshAppearance(instance, doctorMeshAppearance({
030    ...defaultDoctorAppearance, hairstyle: 'bald', coatColor: 'sea-green',
031    shirtColor: 'rose', wearTie: false, wearStethoscope: false, wearBadge: false,
032  }));
033  coat.material.addEventListener('dispose', () => { disposed = true; });
034  for (const name of doctorParts.coat) {
035    const part = instance.getObjectByName(name);
036    assert.equal(part.material.color.getHexString(), '55968d');
037    assert.equal(part.material.map, null);
038    assert.notEqual(part.material, sharedMaterial);
039  }
040  assert.equal(instance.getObjectByName(doctorParts.shirt[0]).material.color.getHexString(), 'b97e87');
041  for (const group of ['hair', 'tie', 'stethoscope', 'badge']) for (const name of doctorParts[group]) {
042    assert.equal(instance.getObjectByName(name).visible, false);
043    assert.equal(untouched.getObjectByName(name).visible, true, 'A second instance must remain unchanged');
044  }
045  assert.equal(sharedMaterial.map, texture, 'Cached atlas must not be changed/disposed');
046  // All four rigged clips remain usable after appearance edits.
047  const mixer = new AnimationMixer(instance);
048  for (const name of ['Walk', 'Idle', 'Run', 'Wave']) {
049    const clip = gltf.animations.find((item) => item.name === name);
050    assert.ok(clip);
051    const action = mixer.clipAction(clip).play();
052    mixer.update(0.2);
053    assert.ok(action.isRunning());
054    action.stop();
055  }
056  restore();
057  assert.ok(disposed, 'Replaced instance materials must be disposed on cleanup');
058  assert.equal(coat.material, sharedMaterial);
059  assert.equal(coat.material.map, texture);
060  restore = applyMeshAppearance(instance, doctorMeshAppearance(defaultDoctorAppearance));
061  for (const name of [...doctorParts.hair, ...doctorParts.tie, ...doctorParts.stethoscope, ...doctorParts.badge]) assert.equal(instance.getObjectByName(name).visible, true);
062  assert.equal(coat.material, sharedMaterial, 'Original restores the exact original material');
063  restore();
064  console.log('Doctor appearance OK: actual GLB parts, coat/sleeve colors, atlas isolation, accessories, four animations and reset cleanup.');

```

### types/building.ts

Kontrak kategori dan anchor gedung; All hanya filter.

SHA-256: ce224a7827d96d9380d1940c96bb69df933af664a86b2d7cac8a15fd1b843db0

```ts

001  // "all" is a menu option, not a category assigned to an individual building.
002  export type BuildingCategory = "campus" | "public-service" | "store";
003  export type BuildingCategoryFilter = "all" | BuildingCategory;
004
005  export type BuildingDefinition = {
006    id: string;
007    name: string;
008    category: BuildingCategory;
009    // World-space anchor above the roof, after the configured map transform.
010    position: [number, number, number];
011    roofMesh: string;
012  };

```

### config/buildingCategories.ts

Daftar ID dan label menu.

SHA-256: 680b9c51369f3ae3828a3210a226b6fa8dad0212e08a7d333b7cb372791e0fe8

```ts

001  import type { BuildingCategoryFilter } from "@/types/building";
002
003  export const buildingCategories: readonly {
004    id: BuildingCategoryFilter;
005    label: string;
006  }[] = [
007    { id: "all", label: "All" },
008    { id: "campus", label: "Campus" },
009    { id: "public-service", label: "Public Service" },
010    { id: "store", label: "Store" },
011  ];

```

### config/buildings.ts

Sembilan gedung, kategori dan referensi roof mesh.

SHA-256: ce1556f2408870c05cfbea629b66c3ac6d4b50888afd910bfa021ca8f496a7b1

```ts

001  import type { BuildingDefinition } from "@/types/building";
002
003  // Names/categories follow the annotated reference. Roof centers are measured
004  // from the current GLB; update these anchors if the map transform changes.
005  export const buildings: readonly BuildingDefinition[] = [
006    { id: "pallapa-university", name: "Pallapa University", category: "campus", position: [-1.78, 4.18, -0.07], roofMesh: "Part3986_Part205Mtl_0" },
007    { id: "monata-university", name: "Monata University", category: "campus", position: [1.03, 4.18, -0.07], roofMesh: "Part5018_Part205Mtl_0" },
008    { id: "adella-university", name: "Adella University", category: "campus", position: [2.65, 1.45, -4.30], roofMesh: "Part1327_Part205Mtl_0" },
009    { id: "kantor-imigrasi", name: "Immigration Office", category: "public-service", position: [1.41, 1.45, 2.73], roofMesh: "Part2792_Part205Mtl_0" },
010    { id: "kantor-kependudukan", name: "Population Registry Office", category: "public-service", position: [-3.57, 1.45, -6.40], roofMesh: "Part985_Part205Mtl_0" },
011    { id: "electronic-store", name: "Electronic Store", category: "store", position: [-3, 0.95, -4.34], roofMesh: "Part5890_Part205Mtl_0" },
012    { id: "audio-store", name: "Audio Store", category: "store", position: [-3.67, 0.95, -9.21], roofMesh: "Part7878_Part205Mtl_0" },
013    { id: "furniture-store", name: "Furniture Store", category: "store", position: [5.62, 0.85, -9.11], roofMesh: "Part3168_Part205Mtl_0" },
014    { id: "shoes-store", name: "Shoes Store", category: "store", position: [5.91, 0.85, 2.47], roofMesh: "Part7807_Part205Mtl_0" },
015  ];

```

### config/buildingDetails.ts

Deskripsi dummy berdasarkan ID gedung.

SHA-256: 9a4393a7ad3f7b3fd1adc6c1d95c3a71312501c9de64483e6056bc7cd2145862

```ts

001  // Fictional copy for the focus panel; replace with real building information.
002  export const buildingDescriptions: Record<string, string> = {
003    "pallapa-university": "A campus for curious minds. Pallapa University brings technology, design and research together through collaborative studios and open learning spaces.",
004    "monata-university": "Discover new ideas at Monata University. Its city campus connects students with modern laboratories, creative workshops and a welcoming academic community.",
005    "adella-university": "A place to learn, connect and create. Adella University offers an inviting campus where students explore practical skills and share their next big ideas.",
006    "kantor-imigrasi": "A convenient destination for immigration services, travel-document enquiries and visitor assistance. Explore the service centre and learn about its facilities.",
007    "kantor-kependudukan": "A neighbourhood centre for population administration and resident services. The building provides a welcoming point of contact for the island community.",
008    "electronic-store": "Explore everyday technology, useful accessories and creative gadgets. Electronic Store is the island's destination for discovering tools for work and play.",
009    "audio-store": "A space for music lovers and sound explorers. Discover headphones, speakers and listening equipment in a shop dedicated to better everyday audio.",
010    "furniture-store": "Make room for new possibilities. Furniture Store features comfortable seating, useful workspaces and thoughtful pieces for homes around the island.",
011    "shoes-store": "Find your next favourite pair. Shoes Store brings together everyday comfort, city-ready designs and footwear for your next island adventure.",
012  };

```

### stores/useIslandStore.ts

Sumber state interaksi; fokus eksklusif dan toggle POV.

SHA-256: c21384579d191c2d7b77bb4676b8d22ea202eaa989c78cbd1ebc037f0dbf9c55

```ts

001  import { create } from "zustand";
002  import type { BuildingCategoryFilter } from "@/types/building";
003  import { defaultDoctorAppearance, type DoctorAppearance } from "../config/doctorAppearance";
004
005  type IslandState = {
006    isWalking: boolean;
007    cameraResetKey: number;
008    staticPoses: Record<string, boolean>;
009    characterMotionIndices: Record<string, number>;
010    cycleCharacterMotion: (id: string, count: number) => void;
011    setCharacterMotion: (id: string, index: number, count: number) => void;
012    doctorAppearance: DoctorAppearance;
013    updateDoctorAppearance: (changes: Partial<DoctorAppearance>) => void;
014    resetDoctorAppearance: () => void;
015    focusedBuildingId: string | null;
016    followedCharacterId: string | null;
017    characterPov: "front" | "back";
018    toggleCharacterPov: () => void;
019    followCharacter: (id: string | null) => void;
020    focusBuilding: (id: string | null) => void;
021    selectedBuildingCategory: BuildingCategoryFilter;
022    selectBuildingCategory: (category: BuildingCategoryFilter) => void;
023    togglePose: (id: string) => void;
024    toggleWalking: () => void;
025    resetCamera: () => void;
026  };
027
028  export const useIslandStore = create<IslandState>((set) => ({
029    isWalking: true,
030    cameraResetKey: 0,
031    staticPoses: {},
032    characterMotionIndices: {},
033    doctorAppearance: { ...defaultDoctorAppearance },
034    updateDoctorAppearance: (changes) => set((state) => ({ doctorAppearance: { ...state.doctorAppearance, ...changes } })),
035    resetDoctorAppearance: () => set({ doctorAppearance: { ...defaultDoctorAppearance } }),
036    setCharacterMotion: (id, index, count) => set((state) => Number.isInteger(index) && index >= 0 && index < count ? {
037      characterMotionIndices: { ...state.characterMotionIndices, [id]: index },
038    } : {}),
039    cycleCharacterMotion: (id, count) => set((state) => count > 0 ? {
040      characterMotionIndices: { ...state.characterMotionIndices, [id]: ((state.characterMotionIndices[id] ?? 0) + 1) % count },
041    } : {}),
042    focusedBuildingId: null,
043    followedCharacterId: null,
044    characterPov: "front",
045    toggleCharacterPov: () => set((state) => state.followedCharacterId ? { characterPov: state.characterPov === "front" ? "back" : "front" } : {}),
046    followCharacter: (id) => set({ followedCharacterId: id, focusedBuildingId: null, characterPov: "front" }),
047    focusBuilding: (id) => set({ focusedBuildingId: id, followedCharacterId: null }),
048    selectedBuildingCategory: "all",
049    selectBuildingCategory: (category) => set({ selectedBuildingCategory: category }),
050    togglePose: (id) => set((state) => ({ staticPoses: { ...state.staticPoses, [id]: !state.staticPoses[id] } })),
051    toggleWalking: () => set((state) => ({ isWalking: !state.isWalking })),
052    resetCamera: () => set((state) => ({ cameraResetKey: state.cameraResetKey + 1 })),
053  }));

```

### components/island/IslandExperience.tsx

Komposisi overlay berdasarkan mode.

SHA-256: 7685820ebd174dccc760302b1e1b1fa6f9cb847d65a1252eba289a531c75d183

```ts

001  "use client";
002
003  import dynamic from "next/dynamic";
004  import { useRef } from "react";
005  import { CharacterPopovers } from "./CharacterPopovers";
006  import { BuildingPopovers } from "./BuildingPopovers";
007  import { BuildingCategoryMenu } from "./BuildingCategoryMenu";
008  import { BuildingFocusPanel } from "./BuildingFocusPanel";
009  import { CharacterFollowPanel } from "./CharacterFollowPanel";
010  import { DoctorCustomizationPanel } from "./DoctorCustomizationPanel";
011  import { useIslandStore } from "@/stores/useIslandStore";
012  import { LoadingMessage } from "@/components/ui/LoadingMessage";
013
014  const IslandScene = dynamic(() => import("./IslandScene"), { ssr: false, loading: () => <LoadingMessage>Preparing your island…</LoadingMessage> });
015
016  const panelClasses = "rounded-[18px] border border-white bg-[#ffffffed] shadow-[0_8px_30px_#23494312]";
017  const buttonClasses = "cursor-pointer rounded-[11px] border-0 bg-[#edf5f2] p-2.5 text-[13px] leading-[normal] text-[#173d39] hover:bg-[#d7eae3] focus-visible:outline-3 focus-visible:outline-offset-4 focus-visible:outline-[#238d82] min-[601px]:px-4 min-[601px]:py-3 min-[601px]:text-base";
018
019  export function IslandExperience() {
020    const labelRefs = useRef<Record<string, HTMLDivElement | null>>({});
021    const buildingLabelRefs = useRef<Record<string, HTMLDivElement | null>>({});
022    const isWalking = useIslandStore((state) => state.isWalking);
023    const toggleWalking = useIslandStore((state) => state.toggleWalking);
024    const resetCamera = useIslandStore((state) => state.resetCamera);
025    const focusedBuildingId = useIslandStore((state) => state.focusedBuildingId);
026    const followedCharacterId = useIslandStore((state) => state.followedCharacterId);
027    const focusActive = Boolean(focusedBuildingId || followedCharacterId);
028    return <main className="relative h-dvh w-full overflow-hidden">
029      <div className="absolute inset-0" aria-label="Interactive 3D island"><IslandScene labelRefs={labelRefs} buildingLabelRefs={buildingLabelRefs} /></div>
030      {!focusActive && <BuildingPopovers labelRefs={buildingLabelRefs} />}
031      {!focusedBuildingId && <CharacterPopovers labelRefs={labelRefs} />}
032      {focusedBuildingId && <BuildingFocusPanel />}
033      {followedCharacterId && <CharacterFollowPanel />}
034      {followedCharacterId === "doctor" && <DoctorCustomizationPanel />}
035      <header className="pointer-events-none absolute inset-x-3 top-3 flex items-center justify-between gap-2 min-[601px]:inset-x-6 min-[601px]:top-6">
036        <div className={`${panelClasses} p-3.5 text-[17px] leading-[normal] font-bold tracking-[-0.5px] min-[601px]:px-[22px] min-[601px]:py-4 min-[601px]:text-xl`}>tech<span className="text-[#328d7d]">island.</span></div>
037        <nav className={`${panelClasses} pointer-events-auto flex gap-2 p-2`} aria-label="Island controls">
038          <button className={buttonClasses} onClick={toggleWalking} aria-pressed={!isWalking}>{isWalking ? "Pause walk" : "Resume walk"}</button>
039          {!focusActive && <button className={buttonClasses} onClick={resetCamera}>Reset view</button>}
040        </nav>
041      </header>
042      {!focusActive && <BuildingCategoryMenu />}
043      {!focusActive && <section className={`${panelClasses} pointer-events-none absolute inset-x-3 bottom-3 p-4 min-[601px]:inset-x-auto min-[601px]:bottom-6 min-[601px]:left-6 min-[601px]:max-w-[350px] min-[601px]:p-[22px]`}>
044        <p className="mb-2 text-xs leading-[normal] font-bold tracking-[2px] text-[#328d7d] uppercase">Explore Tech Island</p>
045        <h1 className="mb-2.5 text-[23px] leading-[normal] font-bold tracking-[-1px] min-[601px]:text-[28px]">Meet Boby, Duckey &amp; Doctor.</h1>
046        <p className="m-0 text-sm leading-[1.6] text-[#536d68]">Drag to orbit · Right-drag to pan · Scroll to zoom. Click an explorer to follow from the front. Click again while focused to change their motion.</p>
047      </section>}
048    </main>;
049  }

```

### components/island/IslandScene.tsx

Menghubungkan kamera, map, anchor dan karakter.

SHA-256: fea533aafcad4e435a4dfbb168cde848f71842f1bb10d485f7c27336e77b2ca3

```ts

001  "use client";
002
003  import { SceneCanvas } from "@/components/three/SceneCanvas";
004  import { islandConfig } from "@/config/island";
005  import { IslandCamera } from "./IslandCamera";
006  import { IslandMap } from "./IslandMap";
007  import { PathCharacter } from "./PathCharacter";
008  import type { CharacterLabelRefs } from "./CharacterPopovers";
009  import type { BuildingLabelRefs } from "./BuildingPopovers";
010  import { BuildingLabelAnchors } from "./BuildingLabelAnchors";
011
012  export default function IslandScene({ labelRefs, buildingLabelRefs }: { labelRefs: CharacterLabelRefs; buildingLabelRefs: BuildingLabelRefs }) {
013    return <SceneCanvas>
014      <IslandCamera />
015      <IslandMap asset={islandConfig.map} path={islandConfig.path} />
016      <BuildingLabelAnchors labelRefs={buildingLabelRefs} />
017      {islandConfig.characters.map((character) => <PathCharacter
018        key={character.id}
019        id={character.id}
020        labelRefs={labelRefs}
021        asset={character.asset}
022        path={islandConfig.path}
023        roads={islandConfig.roads}
024        startNode={character.startNode}
025        speed={character.speed ?? islandConfig.walkingSpeed}
026      />)}
027    </SceneCanvas>;
028  }

```

### components/island/BuildingCategoryIcon.tsx

Icon SVG tanpa paket icon tambahan.

SHA-256: 523b603d90f8a8886c69f91e57a323c1b2cca35be4a06d962115c43ef033f775

```ts

001  import type { BuildingCategoryFilter } from "@/types/building";
002
003  export function BuildingCategoryIcon({ category }: { category: BuildingCategoryFilter }) {
004    if (category === "all") return null;
005    return <svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth={1.7} strokeLinecap="round" strokeLinejoin="round" className="size-5 shrink-0">
006      {category === "campus" && <>
007        <path d="m2 8 10-5 10 5-10 5L2 8Z" />
008        <path d="M6 10v6c3 3 9 3 12 0v-6M22 8v7" />
009      </>}
010      {category === "public-service" && <>
011        <path d="m3 7 9-4 9 4v2H3V7ZM3 21h18M5 18h14M6 9v9M10 9v9M14 9v9M18 9v9" />
012      </>}
013      {category === "store" && <>
014        <path d="M4 10v11h16V10M3 3h18l1 7a3 3 0 0 1-5 2 3 3 0 0 1-5 0 3 3 0 0 1-5 0 3 3 0 0 1-5-2l1-7ZM9 21v-6h6v6M3 7h18" />
015      </>}
016    </svg>;
017  }

```

### components/island/BuildingCategoryMenu.tsx

Pengukuran tombol dan tween indikator bounce.

SHA-256: 82ac915d7fb356f8200ca8efcf9640c75b0d753e33a9e787167c903dc534fade

```ts

001  "use client";
002
003  import { buildingCategories } from "@/config/buildingCategories";
004  import { useIslandStore } from "@/stores/useIslandStore";
005  import { useLayoutEffect, useRef } from "react";
006  import { gsap } from "gsap";
007  import { BuildingCategoryIcon } from "./BuildingCategoryIcon";
008
009  export function BuildingCategoryMenu() {
010    const selectedCategory = useIslandStore((state) => state.selectedBuildingCategory);
011    const selectCategory = useIslandStore((state) => state.selectBuildingCategory);
012    const trackRef = useRef<HTMLDivElement>(null);
013    const indicatorRef = useRef<HTMLDivElement>(null);
014    const positioned = useRef(false);
015
016    useLayoutEffect(() => {
017      const track = trackRef.current;
018      const indicator = indicatorRef.current;
019      if (!track || !indicator) return;
020      const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)");
021      const update = (animate: boolean) => {
022        const button = track.querySelector<HTMLButtonElement>(`[data-category="${selectedCategory}"]`);
023        if (!button) return;
024        gsap.killTweensOf(indicator);
025        const target = { x: button.offsetLeft, width: button.offsetWidth, opacity: 1 };
026        if (animate && positioned.current && !reducedMotion.matches) {
027          gsap.to(indicator, { ...target, duration: 0.55, ease: "back.out(1.25)", overwrite: true });
028        } else gsap.set(indicator, target);
029        positioned.current = true;
030      };
031      update(true);
032      // The first observer notification should not cancel the selection tween.
033      let initialResize = true;
034      const observer = new ResizeObserver(() => {
035        if (initialResize) { initialResize = false; return; }
036        update(false);
037      });
038      observer.observe(track);
039      const onMotionPreferenceChange = () => update(false);
040      reducedMotion.addEventListener("change", onMotionPreferenceChange);
041      return () => {
042        observer.disconnect();
043        reducedMotion.removeEventListener("change", onMotionPreferenceChange);
044        gsap.killTweensOf(indicator);
045      };
046    }, [selectedCategory]);
047
048    return <nav
049      aria-label="Building categories"
050      className="absolute inset-x-3 top-[92px] z-10 w-fit max-w-[calc(100%_-_1.5rem)] overflow-x-auto rounded-[18px] border border-white bg-white/95 p-1.5 shadow-[0_8px_30px_#23494312] min-[601px]:inset-x-auto min-[601px]:top-[104px] min-[601px]:left-6 min-[601px]:max-w-[calc(100%_-_3rem)]"
051    >
052      <div ref={trackRef} className="relative flex w-max gap-1">
053        <div ref={indicatorRef} aria-hidden="true" className="pointer-events-none absolute top-0 left-0 h-full w-0 rounded-xl bg-[#292d2c] opacity-0" />
054        {buildingCategories.map((category) => {
055          const selected = selectedCategory === category.id;
056          return <button
057            key={category.id}
058            type="button"
059            data-category={category.id}
060            aria-pressed={selected}
061            onClick={() => selectCategory(category.id)}
062            className={`relative z-10 flex min-h-11 cursor-pointer items-center gap-2.5 rounded-xl bg-transparent px-3.5 py-3 text-sm font-medium whitespace-nowrap transition-colors duration-200 focus-visible:outline-2 focus-visible:-outline-offset-2 focus-visible:outline-[#238d82] motion-reduce:transition-none min-[601px]:px-5 min-[601px]:text-base ${selected ? "text-white" : "text-[#173d39] hover:text-[#328d7d]"}`}
063          >
064            <BuildingCategoryIcon category={category.id} />
065            {category.label}
066          </button>;
067        })}
068      </div>
069    </nav>;
070  }

```

### components/island/BuildingPopovers.tsx

Filter DOM label dan klik fokus gedung.

SHA-256: f2bf1ac983186230ec5bd47647bcb8ff61ca8dc9bf0c63cfab4252bc265e8214

```ts

001  "use client";
002
003  import type { RefObject } from "react";
004  import { buildings } from "@/config/buildings";
005  import { buildingCategories } from "@/config/buildingCategories";
006  import { useIslandStore } from "@/stores/useIslandStore";
007
008  export type BuildingLabelRefs = RefObject<Record<string, HTMLDivElement | null>>;
009
010  // Keep labels in the existing DOM root, just like character popovers.
011  export function BuildingPopovers({ labelRefs }: { labelRefs: BuildingLabelRefs }) {
012    const category = useIslandStore((state) => state.selectedBuildingCategory);
013    const focusBuilding = useIslandStore((state) => state.focusBuilding);
014    const visibleBuildings = buildings.filter((building) => category === "all" || building.category === category);
015
016    return <div className="pointer-events-none absolute inset-0 overflow-hidden" aria-label="Building names">
017      {visibleBuildings.map((building) => <div
018        key={building.id}
019        ref={(element) => { labelRefs.current[building.id] = element; }}
020        className="invisible absolute top-0 left-0 will-change-transform"
021      >
022        <button type="button" onClick={() => focusBuilding(building.id)} aria-label={`Explore ${building.name}`} className="pointer-events-auto relative max-w-56 -translate-x-1/2 -translate-y-full cursor-pointer rounded-xl bg-[#171b1a]/95 px-4 py-2.5 text-center text-white shadow-lg transition-colors hover:bg-[#328d7d] focus-visible:outline-2 focus-visible:outline-offset-4 focus-visible:outline-[#328d7d]">
023          <p className="m-0 text-sm leading-tight font-semibold whitespace-nowrap">{building.name}</p>
024          <p className="m-0 mt-1 text-xs leading-tight text-white/75">{buildingCategories.find((item) => item.id === building.category)?.label}</p>
025          <span aria-hidden="true" className="absolute -bottom-1 left-1/2 size-2 -translate-x-1/2 rotate-45 bg-[#171b1a]" />
026        </button>
027      </div>)}
028    </div>;
029  }

```

### components/island/BuildingLabelAnchors.tsx

Proyeksi anchor dunia ke pixel layar.

SHA-256: fc533e6e198f21e6572a5f3f63b3f78c14e16a84dc83da84887441e89974fe89

```ts

001  "use client";
002
003  import { useMemo } from "react";
004  import { useFrame } from "@react-three/fiber";
005  import { Vector3 } from "three";
006  import { buildings } from "@/config/buildings";
007  import type { BuildingLabelRefs } from "./BuildingPopovers";
008
009  export function BuildingLabelAnchors({ labelRefs }: { labelRefs: BuildingLabelRefs }) {
010    const projected = useMemo(() => new Vector3(), []);
011
012    useFrame(({ camera, size }) => {
013      for (const building of buildings) {
014        const label = labelRefs.current[building.id];
015        // Filtered DOM elements are unmounted, so they cannot be revealed again
016        // by this projection callback when the active category changes.
017        if (!label) continue;
018        projected.set(...building.position).project(camera);
019        const visible = Math.abs(projected.x) <= 1 && Math.abs(projected.y) <= 1 && Math.abs(projected.z) <= 1;
020        label.style.setProperty("visibility", visible ? "visible" : "hidden");
021        if (visible) label.style.setProperty("transform", `translate3d(${(projected.x + 1) * size.width / 2}px,${(1 - projected.y) * size.height / 2}px,0)`);
022      }
023    });
024    return null;
025  }

```

### components/island/BuildingFocusPanel.tsx

Deskripsi responsive, vignette, Back/Escape.

SHA-256: a670139b2161663eb3cf3e4b506a9575097061fdd19d6ff2daead32d74484752

```ts

001  "use client";
002
003  import { useEffect, useRef } from "react";
004  import { buildings } from "@/config/buildings";
005  import { buildingDescriptions } from "@/config/buildingDetails";
006  import { buildingCategories } from "@/config/buildingCategories";
007  import { useIslandStore } from "@/stores/useIslandStore";
008  import { BuildingCategoryIcon } from "./BuildingCategoryIcon";
009
010  export function BuildingFocusPanel() {
011    const id = useIslandStore((state) => state.focusedBuildingId);
012    const focusBuilding = useIslandStore((state) => state.focusBuilding);
013    const backRef = useRef<HTMLButtonElement>(null);
014    const building = buildings.find((item) => item.id === id);
015
016    useEffect(() => {
017      backRef.current?.focus();
018      const escape = (event: KeyboardEvent) => { if (event.key === "Escape") focusBuilding(null); };
019      window.addEventListener("keydown", escape);
020      return () => window.removeEventListener("keydown", escape);
021    }, [focusBuilding]);
022
023    if (!building) return null;
024    return <>
025      <div aria-hidden="true" className="pointer-events-none absolute inset-0 bg-[linear-gradient(90deg,rgba(3,12,11,0.52)_0%,rgba(3,12,11,0)_25%,rgba(3,12,11,0)_55%,rgba(3,12,11,0.68)_100%)]" />
026      <button ref={backRef} type="button" onClick={() => focusBuilding(null)} className="absolute top-[100px] left-3 z-20 cursor-pointer rounded-xl border border-white/30 bg-white/95 px-5 py-3 text-sm font-semibold text-[#173d39] shadow-lg hover:bg-white focus-visible:outline-2 focus-visible:outline-offset-4 focus-visible:outline-[#238d82] min-[601px]:left-6">Back to island</button>
027      <aside aria-labelledby="building-focus-title" className="absolute inset-x-3 bottom-3 z-20 max-h-[38dvh] overflow-y-auto rounded-3xl border border-white/30 bg-white/95 p-6 shadow-2xl backdrop-blur-md min-[801px]:inset-x-auto min-[801px]:top-1/2 min-[801px]:right-6 min-[801px]:bottom-auto min-[801px]:w-[340px] min-[801px]:max-w-[32vw] min-[801px]:max-h-[70dvh] min-[801px]:-translate-y-1/2 min-[801px]:p-7">
028        <div className="mb-5 flex items-center gap-2 text-sm font-semibold text-[#328d7d]"><BuildingCategoryIcon category={building.category} />{buildingCategories.find((item) => item.id === building.category)?.label}</div>
029        <h2 id="building-focus-title" className="mb-4 text-3xl leading-tight font-bold tracking-tight text-[#173d39]">{building.name}</h2>
030        <p className="text-base leading-relaxed text-[#536d68]">{buildingDescriptions[building.id]}</p>
031        <div className="mt-6 border-t border-[#173d39]/10 pt-4 text-xs leading-relaxed text-[#536d68]">Sample description for this Tech Island prototype.</div>
032      </aside>
033    </>;
034  }

```

### components/three/SceneLighting.tsx

Interpolasi intensitas lampu fokus gedung.

SHA-256: e94d51741d54c53a69f7201a3d88943936a8e67802107b57bcba8010ef03ae20

```ts

001  "use client";
002
003  import { useMemo, useRef } from "react";
004  import { useFrame } from "@react-three/fiber";
005  import { AmbientLight, DirectionalLight, Object3D, SpotLight, MathUtils } from "three";
006  import { buildings } from "@/config/buildings";
007  import { useIslandStore } from "@/stores/useIslandStore";
008
009  export function SceneLighting() {
010    const id = useIslandStore((state) => state.focusedBuildingId);
011    const building = buildings.find((item) => item.id === id);
012    const ambient = useRef<AmbientLight>(null);
013    const directional = useRef<DirectionalLight>(null);
014    const spotlight = useRef<SpotLight>(null);
015    const target = useMemo(() => {
016      const object = new Object3D();
017      if (building) object.position.set(building.position[0], building.position[1] / 2, building.position[2]);
018      return object;
019    }, [building]);
020
021    useFrame((_, delta) => {
022      const blend = 1 - Math.exp(-4 * delta);
023      if (ambient.current) ambient.current.intensity = MathUtils.lerp(ambient.current.intensity, building ? 0.6 : 1.4, blend);
024      if (directional.current) directional.current.intensity = MathUtils.lerp(directional.current.intensity, building ? 1.2 : 2.5, blend);
025      if (spotlight.current) spotlight.current.intensity = MathUtils.lerp(spotlight.current.intensity, building ? 65 : 0, blend);
026    });
027    return <>
028      <ambientLight ref={ambient} intensity={1.4} />
029      <directionalLight ref={directional} position={[8, 14, 6]} intensity={2.5} />
030      <primitive object={target} />
031      <spotLight ref={spotlight} target={target} position={building ? [building.position[0] + 1, building.position[1] + 6, building.position[2] + 2] : [0, 10, 0]} color="#fff5e6" intensity={0} angle={0.55} penumbra={0.85} distance={25} decay={1} />
032    </>;
033  }

```

### lib/buildingVisibility.ts

Index bounding box dan pemilihan sudut pandang.

SHA-256: fb7b8af76c38d1c219cc9037c72d15ec0e86be43b2ad0eb347509458f08a55ee

```ts

001  import { Box3, Mesh, Object3D, Ray, Spherical, Vector3 } from "three";
002  import type { BuildingDefinition } from "@/types/building";
003
004  export type VisibilityIndex = { boxes: Box3[]; named: Map<string, Box3> };
005  const cache = new WeakMap<Object3D, { matrix: string; index: VisibilityIndex }>();
006
007  // Build once from the actual transformed map. Characters and UI are excluded
008  // by indexing only the map root that owns the selected roof mesh.
009  export function getVisibilityIndex(root: Object3D): VisibilityIndex {
010    root.updateWorldMatrix(true, true);
011    const matrix = root.matrixWorld.elements.join(",");
012    const existing = cache.get(root);
013    if (existing?.matrix === matrix) return existing.index;
014    const index: VisibilityIndex = { boxes: [], named: new Map() };
015    root.traverse((object) => {
016      if (!(object instanceof Mesh) || !object.visible) return;
017      const materials = Array.isArray(object.material) ? object.material : [object.material];
018      if (materials.every((material) => !material.visible || (material.transparent && material.opacity < 0.1))) return;
019      object.geometry.computeBoundingBox();
020      if (!object.geometry.boundingBox) return;
021      const bounds = object.geometry.boundingBox.clone().applyMatrix4(object.matrixWorld);
022      index.named.set(object.name, bounds);
023      if (!bounds.isEmpty() && bounds.max.y > 0.12) index.boxes.push(bounds);
024    });
025    cache.set(root, { matrix, index });
026    return index;
027  }
028
029  export function chooseBuildingView(index: VisibilityIndex, building: BuildingDefinition, preferredOffset: Vector3) {
030    const height = Math.max(0.6, building.position[1] - 0.25);
031    const center = new Vector3(building.position[0], height / 2, building.position[2]);
032    const roof = index.named.get(building.roofMesh);
033    // Include both roof halves when the configured anchor is their midpoint.
034    const halfX = roof ? Math.max(Math.abs(roof.min.x - center.x), Math.abs(roof.max.x - center.x)) + 0.1 : 0.8;
035    const halfZ = roof ? Math.max(Math.abs(roof.min.z - center.z), Math.abs(roof.max.z - center.z)) + 0.1 : 0.8;
036    const blockers = index.boxes.filter((box) => {
037      const ownFootprint = box.min.x >= center.x - halfX - 0.15 && box.max.x <= center.x + halfX + 0.15 && box.min.z >= center.z - halfZ - 0.15 && box.max.z <= center.z + halfZ + 0.15;
038      return !ownFootprint && box.distanceToPoint(center) < 15;
039    });
040    const targets: Vector3[] = [];
041    for (const y of [0.25, 0.55, 0.85]) for (const x of [-0.65, 0, 0.65]) for (const z of [-0.65, 0, 0.65]) {
042      targets.push(new Vector3(center.x + x * halfX, height * y, center.z + z * halfZ));
043    }
044    const ray = new Ray();
045    const hit = new Vector3();
046    const direction = new Vector3();
047    const origin = new Vector3();
048    const blockedFraction = (offset: Vector3) => {
049      direction.copy(offset).normalize().negate();
050      let blocked = 0;
051      for (const target of targets) {
052        origin.copy(target).add(offset);
053        ray.set(origin, direction);
054        // A box enclosing the target sample belongs to/overlaps the selected
055        // structure; it is not a separate foreground obstruction.
056        if (blockers.some((box) => !box.containsPoint(target) && ray.intersectBox(box, hit) && origin.distanceTo(hit) < offset.length() - 0.08)) blocked++;
057      }
058      return blocked / targets.length;
059    };
060    const original = new Spherical().setFromVector3(preferredOffset);
061    original.phi = Math.max(Math.PI / 5, Math.min(Math.PI / 2.5, original.phi));
062    let best = new Vector3().setFromSpherical(original);
063    const initialBlocked = blockedFraction(best);
064    if (initialBlocked === 0) return { offset: best, blocked: 0, initialBlocked };
065    let bestBlocked = initialBlocked;
066    let bestCost = initialBlocked * 100;
067    // Test yaw in both directions, then a higher view within OrbitControls limits.
068    for (const phi of [original.phi, Math.PI / 5]) for (let step = 0; step < 16; step++) {
069      const theta = original.theta + step * Math.PI / 8;
070      const candidate = new Vector3().setFromSpherical(new Spherical(original.radius, phi, theta));
071      const blocked = blockedFraction(candidate);
072      const turn = Math.abs(Math.atan2(Math.sin(theta - original.theta), Math.cos(theta - original.theta)));
073      const cost = blocked * 100 + turn * 0.1 + Math.abs(phi - original.phi) * 0.2;
074      if (cost < bestCost) { best = candidate; bestCost = cost; bestBlocked = blocked; }
075    }
076    return { offset: best, blocked: bestBlocked, initialBlocked };
077  }

```

### lib/characterTracking.ts

Registry Group aktif di luar state React.

SHA-256: 903b38071dcb5a9fb0d3be7a4e76c0cdb7330be5f303b221f45dd20d5de9e474

```ts

001  import type { Group } from "three";
002
003  // Mutable scene objects are kept outside Zustand: no React renders per frame.
004  export const characterTracking = new Map<string, { object: Group; facingOffset: number }>();

```

### lib/followCameraCollision.ts

Memendekkan segmen kamera sebelum obstacle.

SHA-256: 04e4400e0d09ab5020b397fff5a57bbc12a75f7bc8324cf0885ae02f96a0d78b

```ts

001  import { Box3, Ray, Vector3 } from "three";
002
003  const ray = new Ray();
004  const direction = new Vector3();
005  const intersection = new Vector3();
006
007  // Shorten the target-to-camera segment before a wall/tree. Bounding boxes are
008  // conservative; boxes enclosing the target cannot define a foreground wall.
009  export function safeFollowPosition(target: Vector3, desired: Vector3, boxes: readonly Box3[], result: Vector3) {
010    direction.subVectors(desired, target);
011    const distance = direction.length();
012    if (distance < 0.00001) return result.copy(desired);
013    direction.divideScalar(distance);
014    ray.set(target, direction);
015    let safeDistance = distance;
016    for (const box of boxes) {
017      if (box.containsPoint(target) || !ray.intersectBox(box, intersection)) continue;
018      const hitDistance = target.distanceTo(intersection);
019      safeDistance = Math.min(safeDistance, Math.max(0.04, hitDistance - 0.12));
020    }
021    return result.copy(target).addScaledVector(direction, safeDistance);
022  }

```

### components/island/IslandCamera.tsx

Snapshot, kamera ganda, tween masuk/keluar, POV dan follow.

SHA-256: c596294fc7feedee0f3cc79637aefc1bf3258098e25efd79aa3c2b8ef4226032

```ts

001  "use client";
002
003  import { OrbitControls } from "@react-three/drei";
004  import { useFrame, useThree } from "@react-three/fiber";
005  import { useEffect, useRef, useState } from "react";
006  import type { OrbitControls as OrbitControlsImpl } from "three-stdlib";
007  import { cameraConfig } from "@/config/island";
008  import { useIslandStore } from "@/stores/useIslandStore";
009  import { Vector3, OrthographicCamera, PerspectiveCamera, Box3 } from "three";
010  import { gsap } from "gsap";
011  import { buildings } from "@/config/buildings";
012  import { chooseBuildingView, getVisibilityIndex } from "@/lib/buildingVisibility";
013  import { characterTracking } from "@/lib/characterTracking";
014  import { safeFollowPosition } from "@/lib/followCameraCollision";
015
016  export function IslandCamera() {
017    const controls = useRef<OrbitControlsImpl>(null);
018    const get = useThree((state) => state.get);
019    const [overviewControlsCamera] = useState(() => get().camera);
020    const overviewCamera = useRef(overviewControlsCamera);
021    const followCamera = useRef(new PerspectiveCamera(55, 1, 0.02, 120));
022    const followObstacles = useRef<readonly Box3[]>([]);
023    const followEntry = useRef({ progress: 1, position: new Vector3(), target: new Vector3(), lift: 0 });
024    const entryTarget = useRef(new Vector3());
025    const [isPressed, setIsPressed] = useState(false);
026    const resetKey = useIslandStore((state) => state.cameraResetKey);
027    const focusedId = useIslandStore((state) => state.focusedBuildingId);
028    const followedId = useIslandStore((state) => state.followedCharacterId);
029    const characterPov = useIslandStore((state) => state.characterPov);
030    const followAngle = useRef({ value: 0 });
031    const followComposition = useRef({ x: 0, y: 0 });
032    const focusActive = Boolean(focusedId || followedId);
033    const followPosition = useRef(new Vector3());
034    const followTarget = useRef(new Vector3());
035    const characterPosition = useRef(new Vector3());
036    const reducedMotion = useRef(false);
037    const savedView = useRef<{ position: Vector3; target: Vector3; zoom: number } | null>(null);
038    const transitioning = useRef(false);
039
040    useEffect(() => {
041      const preference = window.matchMedia("(prefers-reduced-motion: reduce)");
042      const update = () => { reducedMotion.current = preference.matches; };
043      update();
044      preference.addEventListener("change", update);
045      return () => preference.removeEventListener("change", update);
046    }, []);
047
048    useEffect(() => {
049      if (!followedId) { followAngle.current.value = 0; return; }
050      const tween = gsap.to(followAngle.current, {
051        value: characterPov === "back" ? Math.PI : 0,
052        duration: reducedMotion.current ? 0 : 1.25,
053        ease: "power3.inOut",
054      });
055      return () => { tween.kill(); };
056    }, [characterPov, followedId]);
057
058    useEffect(() => {
059      const control = controls.current;
060      const camera = overviewCamera.current;
061      if (!control || !(camera instanceof OrthographicCamera)) return;
062      let tween: gsap.core.Tween | undefined;
063      const animate = (position: Vector3, target: Vector3, zoom: number) => {
064        tween?.kill();
065        transitioning.current = true;
066        control.autoRotate = false;
067        control.enableDamping = false;
068        control.maxPolarAngle = Math.PI / 2 - 0.03;
069        control.maxZoom = Math.max(cameraConfig.maxZoom, 600);
070        const values = { px: camera.position.x, py: camera.position.y, pz: camera.position.z, tx: control.target.x, ty: control.target.y, tz: control.target.z, zoom: camera.zoom };
071        tween = gsap.to(values, {
072          px: position.x, py: position.y, pz: position.z,
073          tx: target.x, ty: target.y, tz: target.z, zoom,
074          duration: window.matchMedia("(prefers-reduced-motion: reduce)").matches ? 0 : 1.25,
075          ease: "power3.inOut",
076          onUpdate: () => {
077            const liveCamera = get().camera;
078            if (!(liveCamera instanceof OrthographicCamera)) return;
079            liveCamera.position.set(values.px, values.py, values.pz);
080            liveCamera.zoom = values.zoom;
081            liveCamera.updateProjectionMatrix();
082            controls.current?.target.set(values.tx, values.ty, values.tz);
083            controls.current?.update();
084          },
085          onComplete: () => { transitioning.current = false; },
086        });
087      };
088      if (followedId) {
089        savedView.current ??= { position: camera.position.clone(), target: control.target.clone(), zoom: camera.zoom };
090        control.autoRotate = false;
091        control.enableDamping = false;
092        return;
093      }
094      if (focusedId) {
095        const building = buildings.find((item) => item.id === focusedId);
096        if (!building) return;
097        savedView.current ??= { position: camera.position.clone(), target: control.target.clone(), zoom: camera.zoom };
098        const focus = () => {
099          const { width, height } = get().size;
100          const desktop = width > 800;
101          const buildingHeight = Math.max(0.6, building.position[1] - 0.25);
102          const zoom = Math.max(30, Math.min(360, height * (desktop ? 0.86 : 0.52) / (buildingHeight + 0.7), width * (desktop ? 0.58 : 0.85) / 2.6));
103          let offset = savedView.current!.position.clone().sub(savedView.current!.target);
104          const scene = get().scene;
105          let mapRoot = scene.getObjectByName(building.roofMesh);
106          if (mapRoot) {
107            while (mapRoot.parent && mapRoot.parent !== scene) mapRoot = mapRoot.parent;
108            offset = chooseBuildingView(getVisibilityIndex(mapRoot), building, offset).offset;
109          }
110          const center = new Vector3(building.position[0], buildingHeight / 2, building.position[2]);
111          // Recompute the composition axes from the chosen angle, not the old
112          // camera matrix, so the building stays left of the details panel.
113          const forward = offset.clone().normalize();
114          const right = new Vector3().crossVectors(camera.up, forward).normalize();
115          const up = new Vector3().crossVectors(forward, right).normalize();
116          if (desktop) center.addScaledVector(right, width * 0.17 / zoom);
117          else center.addScaledVector(up, -height * 0.13 / zoom);
118          animate(center.clone().add(offset), center, zoom);
119        };
120        focus();
121        window.addEventListener("resize", focus);
122        return () => { tween?.kill(); window.removeEventListener("resize", focus); transitioning.current = false; };
123      }
124      if (savedView.current) {
125        const previous = savedView.current;
126        if (get().camera === followCamera.current) {
127          // Restore the hidden overview first; the perspective exit tween below
128          // approaches this view before handing rendering back to it.
129          camera.position.copy(previous.position);
130          camera.zoom = previous.zoom;
131          camera.updateProjectionMatrix();
132          control.target.copy(previous.target);
133          control.update();
134        } else animate(previous.position, previous.target, previous.zoom);
135        savedView.current = null;
136      }
137      return () => { tween?.kill(); transitioning.current = false; };
138    }, [focusedId, followedId, get]);
139
140    useEffect(() => {
141      if (!followedId) {
142        if (get().camera !== followCamera.current) return;
143        const camera = followCamera.current;
144        const overview = overviewCamera.current;
145        const startPosition = camera.position.clone();
146        const startTarget = entryTarget.current.clone();
147        const target = controls.current?.target.clone() ?? new Vector3(...cameraConfig.target);
148        const destination = overview.position.clone();
149        if (overview instanceof OrthographicCamera) {
150          const visibleHeight = (overview.top - overview.bottom) / overview.zoom;
151          const distance = visibleHeight / (2 * Math.tan(camera.fov * Math.PI / 360));
152          destination.sub(target).normalize().multiplyScalar(distance).add(target);
153        }
154        const progress = { value: 0 };
155        const lookTarget = new Vector3();
156        transitioning.current = true;
157        const tween = gsap.to(progress, {
158          value: 1,
159          duration: reducedMotion.current ? 0 : 1.25,
160          ease: "power3.inOut",
161          onUpdate: () => {
162            camera.position.lerpVectors(startPosition, destination, progress.value);
163            lookTarget.lerpVectors(startTarget, target, progress.value);
164            entryTarget.current.copy(lookTarget);
165            camera.aspect = get().size.width / get().size.height;
166            camera.lookAt(lookTarget);
167            camera.updateProjectionMatrix();
168          },
169          onComplete: () => {
170            get().set({ camera: overview });
171            transitioning.current = false;
172          },
173        });
174        return () => { tween.kill(); transitioning.current = false; };
175      }
176      const scene = get().scene;
177      let mapRoot = scene.getObjectByName(buildings[0].roofMesh);
178      if (mapRoot) {
179        while (mapRoot.parent && mapRoot.parent !== scene) mapRoot = mapRoot.parent;
180        followObstacles.current = getVisibilityIndex(mapRoot).boxes;
181      } else followObstacles.current = [];
182      const previousCamera = overviewCamera.current;
183      const entry = followEntry.current;
184      const continuingFollow = get().camera === followCamera.current;
185      const target = continuingFollow ? entryTarget.current : controls.current?.target ?? new Vector3(...cameraConfig.target);
186      entry.target.copy(target);
187      entry.position.copy(continuingFollow ? followCamera.current.position : previousCamera.position);
188      // Match the overview's visible height at its target plane before dollying
189      // into the moving character. Keep the perspective lens constant throughout.
190      if (!continuingFollow && previousCamera instanceof OrthographicCamera) {
191        const visibleHeight = (previousCamera.top - previousCamera.bottom) / previousCamera.zoom;
192        const distance = visibleHeight / (2 * Math.tan(followCamera.current.fov * Math.PI / 360));
193        entry.position.sub(target).normalize().multiplyScalar(distance).add(target);
194      }
195      entry.lift = entry.position.distanceTo(target) * 0.15;
196      entry.progress = reducedMotion.current ? 1 : 0;
197      followCamera.current.position.copy(entry.position);
198      followCamera.current.aspect = get().size.width / get().size.height;
199      followCamera.current.lookAt(target);
200      followCamera.current.updateProjectionMatrix();
201      get().set({ camera: followCamera.current });
202      const tween = gsap.to(entry, {
203        progress: 1,
204        duration: reducedMotion.current ? 0 : 1.25,
205        ease: "power3.inOut",
206      });
207      return () => { tween.kill(); };
208    }, [followedId, get]);
209
210    useEffect(() => () => {
211      // Also restore the default camera when the whole experience unmounts.
212      if (get().camera === followCamera.current) get().set({ camera: overviewCamera.current });
213    }, [get]);
214
215    useEffect(() => {
216      const canvas = get().gl.domElement;
217      const pointers = new Set<number>();
218      const press = (event: PointerEvent) => {
219        pointers.add(event.pointerId);
220        setIsPressed(true);
221        if (controls.current) controls.current.autoRotate = false;
222      };
223      const release = (event: PointerEvent) => {
224        pointers.delete(event.pointerId);
225        setIsPressed(pointers.size > 0);
226        const state = useIslandStore.getState();
227        if (controls.current) controls.current.autoRotate = pointers.size === 0 && !state.focusedBuildingId && !state.followedCharacterId && !transitioning.current;
228      };
229      const reset = () => {
230        pointers.clear();
231        setIsPressed(false);
232        const state = useIslandStore.getState();
233        if (controls.current) controls.current.autoRotate = !state.focusedBuildingId && !state.followedCharacterId && !transitioning.current;
234      };
235      // Capture also handles presses on characters that stop R3F propagation.
236      canvas.addEventListener("pointerdown", press, true);
237      window.addEventListener("pointerup", release, true);
238      window.addEventListener("pointercancel", release, true);
239      window.addEventListener("blur", reset);
240      return () => {
241        canvas.removeEventListener("pointerdown", press, true);
242        window.removeEventListener("pointerup", release, true);
243        window.removeEventListener("pointercancel", release, true);
244        window.removeEventListener("blur", reset);
245      };
246    }, [get]);
247
248    useFrame((_, delta) => {
249      if (!controls.current) return;
250      controls.current.autoRotate = !focusActive && !isPressed && !transitioning.current;
251      controls.current.enabled = !focusActive && !transitioning.current;
252      controls.current.enableDamping = !focusActive && !transitioning.current;
253      // Front-follow needs an almost horizontal view. Keep that range while
254      // returning too, so OrbitControls does not snap back to the map tilt.
255      controls.current.maxPolarAngle = followedId || transitioning.current ? Math.PI / 2 - 0.03 : Math.PI / 2.5;
256      controls.current.maxZoom = followedId || transitioning.current ? Math.max(cameraConfig.maxZoom, 600) : focusedId ? Math.max(cameraConfig.maxZoom, 360) : cameraConfig.maxZoom;
257      // three-stdlib OrbitControls uses a fixed 60 Hz auto-rotation step.
258      // Compensate for frame rate; negative speed orbits to the right.
259      controls.current.autoRotateSpeed = -0.22 * Math.min(delta, 0.05) * 60;
260    }, -2);
261
262    // Leave room for Doctor's DOM panel using an off-axis projection.
263    // It changes composition rather than rotating the camera away from Doctor.
264    useFrame(({ camera, size }, delta) => {
265      if (camera !== followCamera.current) return;
266      const desktop = size.width > 900;
267      const doctor = followedId === "doctor";
268      const composition = followComposition.current;
269      const blend = reducedMotion.current ? 1 : 1 - Math.exp(-6 * Math.min(delta, 0.05));
270      composition.x += ((doctor && desktop ? 184 : 0) - composition.x) * blend;
271      composition.y += ((doctor && !desktop ? size.height * 0.19 : 0) - composition.y) * blend;
272      if (Math.abs(composition.x) + Math.abs(composition.y) < 0.01) followCamera.current.clearViewOffset();
273      else followCamera.current.setViewOffset(size.width, size.height, composition.x, composition.y, size.width, size.height);
274    }, -0.55);
275
276    // Road movement runs at -0.75, then tracking at -0.5, then DOM labels at 0.
277    useFrame(({ camera, size }, delta) => {
278      if (!followedId || camera !== followCamera.current) return;
279      const tracked = characterTracking.get(followedId);
280      if (!tracked) return;
281      tracked.object.getWorldPosition(characterPosition.current);
282      const yaw = tracked.object.rotation.y - tracked.facingOffset + followAngle.current.value;
283      followTarget.current.copy(characterPosition.current).setY(characterPosition.current.y + 0.38);
284      // Orbit to the chosen side while continuing to follow road movement.
285      followPosition.current.set(characterPosition.current.x + Math.sin(yaw) * 1.6, characterPosition.current.y + 0.65, characterPosition.current.z + Math.cos(yaw) * 1.6);
286      safeFollowPosition(followTarget.current, followPosition.current, followObstacles.current, followPosition.current);
287      const entry = followEntry.current;
288      if (entry.progress < 1 && !reducedMotion.current) {
289        // The destination tracks live movement, so walking continues during entry.
290        camera.position.lerpVectors(entry.position, followPosition.current, entry.progress);
291        camera.position.y += Math.sin(Math.PI * entry.progress) * entry.lift;
292        entryTarget.current.lerpVectors(entry.target, followTarget.current, entry.progress);
293      } else {
294        const blend = reducedMotion.current ? 1 : 1 - Math.exp(-5 * Math.min(delta, 0.05));
295        camera.position.lerp(followPosition.current, blend);
296        // Recheck after smoothing so turns do not sweep the camera through walls.
297        safeFollowPosition(followTarget.current, camera.position, followObstacles.current, camera.position);
298        entryTarget.current.copy(followTarget.current);
299      }
300      followCamera.current.aspect = size.width / size.height;
301      camera.lookAt(entryTarget.current);
302      camera.updateProjectionMatrix();
303    }, -0.5);
304
305    useEffect(() => {
306      const camera = overviewCamera.current;
307      camera.position.set(...cameraConfig.position);
308      if ("zoom" in camera) camera.zoom = cameraConfig.zoom;
309      camera.updateProjectionMatrix();
310      controls.current?.target.set(...cameraConfig.target);
311      controls.current?.update();
312    }, [get, resetKey]);
313
314    return <OrbitControls ref={controls} camera={overviewControlsCamera} makeDefault enabled={!focusActive} autoRotate={!isPressed && !focusActive} autoRotateSpeed={-0.22} enableDamping={!focusActive} dampingFactor={0.08} target={cameraConfig.target} minZoom={cameraConfig.minZoom} maxZoom={cameraConfig.maxZoom} minPolarAngle={Math.PI / 5} maxPolarAngle={followedId ? Math.PI / 2 - 0.03 : Math.PI / 2.5} />;
315  }

```

### components/island/PathCharacter.tsx

Gerak jalan, registry, klik mode/pose dan anchor label.

SHA-256: ed521a8ac23e74980e6c034c3deffccf14e42e629e22eaca3270df7c60263d4b

```ts

001  "use client";
002
003  import { useEffect, useMemo, useRef, useState } from "react";
004  import { useFrame } from "@react-three/fiber";
005  import { useCursor } from "@react-three/drei";
006  import { Group, Vector3 } from "three";
007  import { Model } from "@/components/three/Model";
008  import { DoctorModel } from "@/components/three/DoctorModel";
009  import { useIslandStore } from "@/stores/useIslandStore";
010  import type { CharacterAsset, Vector3Tuple, RoadNetwork } from "@/types/island";
011  import { buildRoadGraph, chooseNextRoad, roadKey } from "@/lib/roadNavigation";
012  import type { CharacterLabelRefs } from "./CharacterPopovers";
013  import { characterTracking } from "@/lib/characterTracking";
014
015  // Piecewise linear path: constant world-space speed and no corner overshoot.
016  export function PathCharacter({ id, labelRefs, asset, path, roads, startNode, speed }: { id: string; labelRefs?: CharacterLabelRefs; asset: CharacterAsset | null; path: Vector3Tuple[]; roads?: RoadNetwork; startNode?: string; speed: number }) {
017    const CharacterModel = id === "doctor" ? DoctorModel : Model;
018    const root = useRef<Group>(null);
019    const distance = useRef(0);
020    const isWalking = useIslandStore((state) => state.isWalking);
021    // Pose playback is independent of movement along the road network.
022    const staticPose = useIslandStore((state) => state.staticPoses[id] ?? false);
023    const motionIndex = useIslandStore((state) => state.characterMotionIndices[id] ?? 0);
024    const cycleMotion = useIslandStore((state) => state.cycleCharacterMotion);
025    const motion = asset?.motions?.[motionIndex];
026    const movementSpeed = speed * (motion?.speedMultiplier ?? 1);
027    const togglePose = useIslandStore((state) => state.togglePose);
028    const followCharacter = useIslandStore((state) => state.followCharacter);
029    useEffect(() => {
030      const object = root.current;
031      if (!object) return;
032      characterTracking.set(id, { object, facingOffset: asset?.facingOffset ?? 0 });
033      return () => { if (characterTracking.get(id)?.object === object) characterTracking.delete(id); };
034    }, [id, asset?.facingOffset]);
035    const [hovered, setHovered] = useState(false);
036    useCursor(hovered);
037    const graph = useMemo(() => roads ? buildRoadGraph(roads) : null, [roads]);
038    const journey = useRef<{ network: RoadNetwork; current: string; previous: string | null; next: string | null; travelled: number; visits: Map<string, number> } | null>(null);
039    const fromPoint = useMemo(() => new Vector3(), []);
040    const toPoint = useMemo(() => new Vector3(), []);
041    const labelPoint = useMemo(() => new Vector3(), []);
042    const route = useMemo(() => {
043      const points = path.map((point) => new Vector3(...point));
044      const segments = points.map((from, index) => {
045        const to = points[(index + 1) % points.length];
046        return { from, to, length: from.distanceTo(to) };
047      }).filter((segment) => segment.length > 0);
048      return { segments, length: segments.reduce((total, segment) => total + segment.length, 0) };
049    }, [path]);
050
051    useFrame((_, delta) => {
052      if (!root.current) return;
053      if (roads && graph) {
054        if (journey.current?.network !== roads) {
055          journey.current = { network: roads, current: startNode ?? roads.start, previous: null, next: null, travelled: 0, visits: new Map() };
056        }
057        const walker = journey.current;
058        let budget = isWalking ? Math.max(0, movementSpeed) * Math.min(delta, 0.05) : 0;
059        // Carry remaining movement across junctions without teleporting.
060        for (let step = 0; step < 32; step++) {
061          walker.next ??= chooseNextRoad(graph, walker.current, walker.previous, walker.visits);
062          if (!walker.next || !roads.nodes[walker.current]) return;
063          fromPoint.set(...roads.nodes[walker.current]);
064          toPoint.set(...roads.nodes[walker.next]);
065          const length = fromPoint.distanceTo(toPoint);
066          const movement = Math.min(budget, length - walker.travelled);
067          walker.travelled += movement;
068          budget -= movement;
069          root.current.position.lerpVectors(fromPoint, toPoint, walker.travelled / length);
070          const heading = Math.atan2(toPoint.x - fromPoint.x, toPoint.z - fromPoint.z) + (asset?.facingOffset ?? 0);
071          const difference = Math.atan2(Math.sin(heading - root.current.rotation.y), Math.cos(heading - root.current.rotation.y));
072          if (isWalking && movementSpeed > 0) root.current.rotation.y += difference * (1 - Math.exp(-10 * delta));
073          if (walker.travelled < length) break;
074          const key = roadKey(walker.current, walker.next);
075          walker.visits.set(key, (walker.visits.get(key) ?? 0) + 1);
076          walker.previous = walker.current;
077          walker.current = walker.next;
078          walker.next = null;
079          walker.travelled = 0;
080          if (budget <= 0) break;
081        }
082        return;
083      }
084      if (route.length === 0) return;
085      if (isWalking) distance.current = (distance.current + Math.max(0, movementSpeed) * Math.min(delta, 0.05)) % route.length;
086      let remaining = distance.current % route.length;
087      for (const segment of route.segments) {
088        if (remaining <= segment.length) {
089          root.current.position.lerpVectors(segment.from, segment.to, remaining / segment.length);
090          root.current.rotation.y = Math.atan2(segment.to.x - segment.from.x, segment.to.z - segment.from.z) + (asset?.facingOffset ?? 0);
091          break;
092        }
093        remaining -= segment.length;
094      }
095    }, -0.75);
096
097    // Runs after the movement callback, and projects the anchor into the DOM
098    // overlay. Only screen coordinates are updated per frame, not React state.
099    useFrame(({ camera, size }) => {
100      const element = labelRefs?.current[id];
101      if (!root.current || !element) return;
102      root.current.getWorldPosition(labelPoint);
103      labelPoint.setY(labelPoint.y + (asset?.labelHeight ?? 0.8));
104      labelPoint.project(camera);
105      const visible = root.current.visible && Math.abs(labelPoint.x) <= 1 && Math.abs(labelPoint.y) <= 1 && Math.abs(labelPoint.z) <= 1;
106      element.style.setProperty("visibility", visible ? "visible" : "hidden");
107      if (visible) element.style.setProperty("transform", `translate3d(${(labelPoint.x + 1) * size.width / 2}px,${(1 - labelPoint.y) * size.height / 2}px,0)`);
108    });
109
110    return <group
111      ref={root}
112      visible={roads ? Boolean(roads.nodes[startNode ?? roads.start]) : route.length > 0}
113      onClick={(event) => {
114        event.stopPropagation();
115        // Dragging the camera across Boby must not change his pose.
116        if (event.delta > 4) return;
117        if (useIslandStore.getState().followedCharacterId === id) {
118          if (asset?.motions?.length) cycleMotion(id, asset.motions.length);
119          else togglePose(id);
120        }
121        else followCharacter(id);
122      }}
123      onPointerOver={(event) => { event.stopPropagation(); setHovered(true); }}
124      onPointerOut={() => setHovered(false)}
125    >
126      {asset?.hitArea && <mesh position={asset.hitArea.position}>
127        <boxGeometry args={asset.hitArea.size} />
128        <meshBasicMaterial transparent opacity={0} depthWrite={false} colorWrite={false} />
129      </mesh>}
130      {asset ? <CharacterModel {...asset} animationClip={motion?.clip ?? (staticPose ? undefined : asset.walkClip)} animationTimeScale={asset.animationTimeScale} paused={!isWalking} /> : <group position={[0, 0.3, 0]}>
131        <mesh><capsuleGeometry args={[0.13, 0.28, 4, 8]} /><meshStandardMaterial color="#ed8e5c" /></mesh>
132        <mesh position={[0, 0.36, 0]}><sphereGeometry args={[0.13, 12, 8]} /><meshStandardMaterial color="#fff3db" /></mesh>
133      </group>}
134    </group>;
135  }

```

### components/island/CharacterPopovers.tsx

Label overview dan tombol POV saat fokus.

SHA-256: 2c997051e5dc9a34ac18763b415bca4961399f27777e932d9caafa9efefe4b10

```ts

001  "use client";
002
003  import type { RefObject } from "react";
004  import { islandConfig } from "@/config/island";
005  import { useIslandStore } from "@/stores/useIslandStore";
006
007  export type CharacterLabelRefs = RefObject<Record<string, HTMLDivElement | null>>;
008
009  // Ordinary DOM in the main React root. No Html/createRoot inside the Canvas.
010  export function CharacterPopovers({ labelRefs }: { labelRefs: CharacterLabelRefs }) {
011    const staticPoses = useIslandStore((state) => state.staticPoses);
012    const motionIndices = useIslandStore((state) => state.characterMotionIndices);
013    const followedId = useIslandStore((state) => state.followedCharacterId);
014    const pov = useIslandStore((state) => state.characterPov);
015    const togglePov = useIslandStore((state) => state.toggleCharacterPov);
016    return <div className="pointer-events-none absolute inset-0 overflow-hidden" aria-label="Character poses">
017      {islandConfig.characters.filter((character) => !followedId || character.id === followedId).map((character) => <div
018        key={character.id}
019        ref={(element) => { labelRefs.current[character.id] = element; }}
020        className="invisible absolute top-0 left-0 will-change-transform"
021      >
022        <div className="relative -translate-x-1/2 -translate-y-full rounded-xl border border-white bg-white/95 px-3 py-2 text-center shadow-lg">
023          {!followedId && <>
024            <p className="m-0 text-sm leading-tight font-bold text-[#173d39]">{character.name}</p>
025            <p className="m-0 mt-1 text-xs leading-tight text-[#328d7d]">{character.asset.motions?.[motionIndices[character.id] ?? 0]?.label ?? (staticPoses[character.id] ? "Static" : "Walking")}</p>
026          </>}
027          {followedId === character.id && <button
028            type="button"
029            onClick={(event) => { event.stopPropagation(); togglePov(); }}
030            aria-label={`Switch to ${pov === "front" ? "back" : "front"} view of ${character.name}`}
031            className="pointer-events-auto cursor-pointer rounded-lg bg-[#edf5f2] px-3 py-2 text-xs font-semibold whitespace-nowrap text-[#173d39] transition-colors hover:bg-[#d7eae3] focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-[#238d82]"
032          >Switch to {pov === "front" ? "back" : "front"} view ↻</button>}
033          <span aria-hidden="true" className="absolute -bottom-1 left-1/2 size-2 -translate-x-1/2 rotate-45 bg-white" />
034        </div>
035      </div>)}
036    </div>;
037  }

```

### components/island/CharacterFollowPanel.tsx

Back/Escape dan status POV di bawah.

SHA-256: 7f7dd5b990d23b5095c31fbbcd951a99096c900a3600213490700b8c5d228fa1

```ts

001  "use client";
002
003  import { useEffect, useRef } from "react";
004  import { islandConfig } from "@/config/island";
005  import { useIslandStore } from "@/stores/useIslandStore";
006
007  export function CharacterFollowPanel() {
008    const id = useIslandStore((state) => state.followedCharacterId);
009    const followCharacter = useIslandStore((state) => state.followCharacter);
010    const pov = useIslandStore((state) => state.characterPov);
011    const staticPose = useIslandStore((state) => id ? state.staticPoses[id] ?? false : false);
012    const motionIndex = useIslandStore((state) => id ? state.characterMotionIndices[id] ?? 0 : 0);
013    const button = useRef<HTMLButtonElement>(null);
014    const character = islandConfig.characters.find((item) => item.id === id);
015    useEffect(() => {
016      button.current?.focus();
017      const escape = (event: KeyboardEvent) => { if (event.key === "Escape") followCharacter(null); };
018      window.addEventListener("keydown", escape);
019      return () => window.removeEventListener("keydown", escape);
020    }, [followCharacter]);
021    if (!character) return null;
022    return <>
023      <button ref={button} type="button" onClick={() => followCharacter(null)} className="absolute top-[100px] left-3 z-20 cursor-pointer rounded-xl border border-white bg-white/95 px-5 py-3 text-sm font-semibold text-[#173d39] shadow-lg hover:bg-white focus-visible:outline-2 focus-visible:outline-offset-4 focus-visible:outline-[#238d82] min-[601px]:left-6">Back to island</button>
024      {id !== "doctor" && <section aria-label="Following character" className="pointer-events-none absolute bottom-6 left-1/2 -translate-x-1/2 rounded-2xl border border-white bg-white/95 px-6 py-4 text-center shadow-lg">
025        <h2 className="text-lg font-bold text-[#173d39]">Following {character.name}</h2>
026        <p className="mt-1 text-sm text-[#328d7d]">{character.asset.motions?.[motionIndex]?.label ?? (staticPose ? "Static" : "Walking")} · {pov === "front" ? "Front" : "Back"} view</p>
027      </section>}
028    </>;
029  }

```

### scripts/check-building-views.mjs

Pemeriksaan sintetis dan 36 view geometri nyata.

SHA-256: ba0e7439039ca662867f79cf6f559b81e8360aa8df2517225ef059ef87fa06d7

```js

001  import fs from 'node:fs';
002  import assert from 'node:assert/strict';
003  import { Box3, Vector3, Spherical } from 'three';
004  import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
005  import { buildings } from '../config/buildings.ts';
006  import { chooseBuildingView, getVisibilityIndex } from '../lib/buildingVisibility.ts';
007
008  globalThis.ProgressEvent ??= class ProgressEvent extends Event { constructor(type, values) { super(type); Object.assign(this, values); } };
009  const building = { id: 'test', name: 'Test', category: 'store', position: [0, 1.75, 0], roofMesh: 'roof' };
010  const preferred = new Vector3(0, 6, 8);
011  const empty = { boxes: [], named: new Map() };
012  assert.ok(chooseBuildingView(empty, building, preferred).offset.distanceTo(preferred) < 1e-6);
013  const obstacle = { boxes: [new Box3(new Vector3(-2, 0, 2), new Vector3(2, 5, 4))], named: new Map() };
014  const rotated = chooseBuildingView(obstacle, building, preferred);
015  assert.ok(rotated.initialBlocked > 0);
016  assert.equal(rotated.blocked, 0, 'Camera must find an open side around a tall foreground obstacle');
017
018  // Read the map transform from the source config without importing Next aliases.
019  const config = fs.readFileSync(new URL('../config/island.ts', import.meta.url), 'utf8').split('characters:')[0];
020  const scale = Number(config.match(/scale:\s*([\d.]+)/)[1]);
021  const position = config.match(/position:\s*\[([^\]]+)\]/)[1].split(',').map(Number);
022  const buffer = fs.readFileSync(new URL('../public/models/maps/jujutsu_shenanigans_map.glb', import.meta.url));
023  const size = buffer.readUInt32LE(12);
024  const json = JSON.parse(buffer.subarray(20, 20 + size).toString());
025  json.images = []; json.textures = [];
026  json.materials = (json.materials ?? []).map(m => ({ name: m.name, pbrMetallicRoughness: { baseColorFactor: m.pbrMetallicRoughness?.baseColorFactor } }));
027  const binary = buffer.subarray(20 + size + 8);
028  json.buffers = [{ byteLength: binary.length, uri: 'data:application/octet-stream;base64,' + binary.toString('base64') }];
029  const gltf = await new GLTFLoader().parseAsync(JSON.stringify(json), '');
030  gltf.scene.scale.setScalar(scale); gltf.scene.position.set(...position);
031  const index = getVisibilityIndex(gltf.scene);
032  assert.equal(getVisibilityIndex(gltf.scene), index, 'Static map index should be cached');
033  let improved = 0;
034  for (const entry of buildings) {
035    assert.ok(index.named.has(entry.roofMesh), `Missing roof mesh: ${entry.id}`);
036    const checks = [];
037    for (const theta of [0, Math.PI / 2, Math.PI, Math.PI * 1.5]) {
038      const view = chooseBuildingView(index, entry, new Vector3().setFromSpherical(new Spherical(30, Math.PI / 4, theta)));
039      assert.ok(view.blocked <= view.initialBlocked, `${entry.id} visibility must not get worse`);
040      if (view.blocked < view.initialBlocked) improved++;
041      checks.push(`${Math.round(view.initialBlocked * 100)}% -> ${Math.round(view.blocked * 100)}%`);
042    }
043    console.log(entry.id, checks.join(' | '));
044  }
045  assert.ok(improved > 0, 'Real map should exercise the occlusion correction');
046  console.log(`Visibility checks passed: synthetic obstacle + 36 real-map views; ${improved} improved. Bounds are conservative approximations, not pixel-level occlusion.`);

```
