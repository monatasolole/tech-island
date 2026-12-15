# Tech Island

Dokumentasi lengkap Chapter 1 dan Chapter 2 (Bahasa Indonesia + English, Markdown + PDF): [docs/README.md](docs/README.md).

Fondasi Next.js App Router + TypeScript untuk map 3D interaktif. Scene memakai map `jujutsu_shenanigans_map.glb` dan karakter `pinguin_boby.glb` dengan clip `Walking.004` (loop, 1,67 detik, time scale 1).

Duckey memakai `duck_walk_free.glb` dengan clip `walk` (loop, 0,79 detik). Daftar karakter ada di `islandConfig.characters`; tiap karakter memiliki asset, titik awal, kecepatan, riwayat rute dan toggle pose sendiri. Boby mulai di persimpangan barat, Duckey di timur. Tombol pause/resume mengontrol keduanya. Klik pertama memfokuskan kamera; klik ulang pada karakter yang sedang difokuskan mengubah posenya tanpa menghentikan perjalanan.

Popover nama dan motion (`Walking` / `Static`) mengikuti posisi masing-masing karakter di layar, termasuk ketika kamera dirotasi atau di-zoom. Pose tersimpan per ID di Zustand. Popover memakai DOM biasa di luar Canvas agar tidak membuat root Html tambahan; styling memakai Tailwind, sedangkan koordinat layar diproyeksikan dari posisi 3D setiap frame. Label tidak menangkap klik/drag. `asset.labelHeight` dapat mengatur tinggi anchor di atas karakter (default 0,8 world unit).

Map diskalakan menjadi 24 world unit dan jalan ditempatkan di Y = 0. Boby menjelajahi jaringan jalan secara acak: lingkar luar, lingkar dalam, lingkar taman dan penghubungnya. Di setiap persimpangan ia memilih jalan dengan jumlah kunjungan paling sedikit, dengan pilihan acak jika seimbang. Ia menghindari putar balik jika ada cabang lain. Kontrol pause/resume menghentikan/melanjutkan gerakan dan animation clip tanpa mengubah posisi atau rute yang sedang ditempuh.

Saat Boby sudah difokuskan, klik Boby untuk toggle `Walking.004` ↔ Static Pose. Static Pose adalah pose asli model saat action dihentikan, bukan nama clip tambahan. Pose terpisah dari gerakan: Boby tetap berpindah mengikuti jalan pada kedua mode. Pause/resume tetap berlaku terpisah; klik pose saat paused tidak melanjutkan perjalanan. Drag kamera tidak memicu toggle pose.

## Menjalankan

### Doctor

`public/models/characters/Doctor.glb` ditambahkan sebagai karakter ketiga, mulai
di `inner-s`, scale 0.42 (tinggi model sekitar 0.75 world unit). Default motion
`Walk`. Klik pertama hanya fokus, klik berikutnya saat fokus berurutan
`Idle -> Run -> Wave -> Walk`, lalu berulang. Idle memakai animasi `Idle`
(3.20 detik) dan berhenti di tempat; Run (0.73 detik) bergerak 2x lebih cepat
(1.3 world unit/detik). Walk (1.07 detik) dan Wave (2.40 detik) bergerak
0.65 world unit/detik. Clip memakai time scale 1 dan loop; Pause walk menghentikan
gerak serta playback semua karakter. Motion tidak di-reset saat Back/fokus ulang.

Urutan clip dan multiplier gerak ada di `asset.motions` pada `config/island.ts`;
index aktif per karakter ada di `characterMotionIndices` Zustand. Idle tidak
memakai Static Pose: hanya kecepatan perpindahannya yang nol, clip tetap berjalan.
Boby/Duckey tetap memakai toggle Walking/Static. Pemeriksaan asset tersedia lewat
`node scripts/inspect-assets.mjs --doctor`. Framing/orientasi visual Doctor perlu
ditinjau di browser. Dokumentasi Chapter 2 revisi 2.1 mencakup Doctor dan custom appearance.

Saat Doctor difokuskan, `DoctorCustomizationPanel` tampil di kanan (viewport >900px)
atau sebagai panel bawah pada layar kecil. Dropdown animasi mengatur state yang sama
dengan klik karakter: Walk, Idle, Run, Wave; kecepatan gerak mengikuti motion.
Panel menyediakan Side part/Bald, warna rambut/jas/kemeja, serta toggle dasi,
stetoskop dan ID badge. `Reset appearance` mengembalikan warna dan aksesori asli,
tanpa mengganti motion. Pilihan bertahan setelah Back/fokus ulang sampai refresh;
tidak ada penyimpanan ke backend/localStorage.

`config/doctorAppearance.ts` memetakan nama node hasil GLTFLoader (spasi menjadi
underscore) dan pilihan warna. Asset hanya memiliki satu mesh rambut; Bald
menyembunyikannya, bukan memasang model rambut baru. Ekspresi wajah belum menjadi
kontrol karena asset hanya mengekspor ekspresi neutral tanpa morph target.
`DoctorModel` menerjemahkan state Zustand menjadi override mesh pada `Model`.
`lib/meshAppearance.ts` meng-clone material hanya pada bagian yang diwarnai, melepas
base-color atlas pada salinan tersebut dan mengatur warna baru. Pilihan Original
menggunakan material/atlas asli. Cleanup memulihkan material dan visibility serta
dispose material salinan; tekstur, geometri, rig dan cache GLB tidak diubah.
Jas termasuk coat, lapels dan kedua sleeve agar warna tetap konsisten.

Kamera follow memakai view offset yang dihaluskan untuk menyediakan ruang panel,
tetap mengarah dan mengikuti Doctor pada POV depan/belakang. Popover atas hanya
berisi tombol switch POV; status Doctor ditampilkan pada panel kustomisasi.
Verifikasi bagian GLB, material, animasi dan cleanup:

```sh
node --experimental-strip-types scripts/check-doctor-appearance.mjs
```

Node.js 22 LTS direkomendasikan. Gunakan Yarn 1.22.22 dan commit `yarn.lock`.

```sh
yarn install
yarn dev --port 3002
```

Buka http://localhost:3002. Validasi: `yarn lint`, `yarn typecheck`, `yarn build`.

Tailwind hanya memindai `app/` dan `components/` agar file GLB besar dalam `public/` tidak ikut diproses sebagai sumber class CSS. Jika menambah folder UI baru, tambahkan `@source` di `app/globals.css`.

Seluruh styling UI menggunakan utility Tailwind di komponen, termasuk responsive breakpoint 601px, warna, tipografi, hover, dan focus keyboard. `app/globals.css` hanya berisi import Tailwind dan direktif `@source`; tidak ada selector CSS custom. Styling canvas/material 3D tetap memakai properti Three.js.

## Stack

Dependency mengikuti interactive-gallery: Next.js, React, Three.js, React Three Fiber, Drei, GSAP, Zustand, Tailwind CSS, TypeScript. GSAP mengatur animasi menu dan transisi kamera; gerakan karakter menggunakan useFrame dengan delta dalam detik.

## Komponen reusable

Rotasi kamera manual memakai `cameraConfig.rotateSpeed = 1.6` (1,6x sensitivitas
default OrbitControls) dan `enableDamping = false`, sehingga drag lebih responsif
dan tidak melambat bertahap setelah mouse dilepas. Auto-rotate berjalan perlahan
sebelum interaksi drag pertama. Setelah drag/geser manual, posisi akhir dipertahankan
dan auto-rotate tidak menyala kembali saat release. Reset view memulihkan view
default dan mengaktifkan auto-rotate lagi; transisi fokus tetap memakai GSAP.

### Building categories

`config/buildings.ts` memetakan 9 bangunan dari referensi: Pallapa University,
Monata University, Adella University (Campus); Immigration Office, Population Registry Office
(Public Service); Electronic Store, Audio Store, Furniture Store, Shoes Store (Store).
`position` adalah anchor dunia di atas atap setelah transform map, sedangkan
`roofMesh` menyimpan referensi mesh sumber pengukuran. Nama dan kategori dapat
diubah di konfigurasi ini. Jika transform map berubah, sesuaikan anchor juga.

`BuildingPopovers` adalah overlay DOM Tailwind; `BuildingLabelAnchors` memproyeksikan
anchor melalui kamera setiap frame. Menu kategori mengatur popover yang dipasang:
All = 9, Campus = 3, Public Service = 2, Store = 4 (yang berada di luar viewport
tetap disembunyikan). Gedung dan label karakter tidak disembunyikan oleh filter.
Label tidak melakukan occlusion terhadap gedung atau menghindari overlap.

Klik popover bangunan untuk masuk mode fokus: kamera menyimpan position, target,
dan zoom sebelum transisi GSAP, lalu mengomposisikan gedung di kiri dengan panel
deskripsi di kanan. Pada viewport <=800px, panel pindah ke bawah dan gedung
ditempatkan lebih tinggi. Back to island atau Escape mengembalikan view yang
disimpan, bukan default cameraConfig. Orbit/pan/zoom dan auto-rotate dinonaktifkan
selama fokus/transisi; karakter tetap mengikuti kontrol Pause walk. Popover nama,
menu kategori dan kartu intro disembunyikan saat fokus. Filter kategori tetap
tersimpan untuk saat kembali.

`config/buildingDetails.ts` berisi teks deskripsi dummy. `BuildingFocusPanel`
menampilkan panel dan gradient gelap pada sisi layar; `SceneLighting` meredupkan
ambient/directional secara bertahap dan menambahkan spotlight hangat ke gedung.
State `focusedBuildingId` disimpan di Zustand. Uji visual tetap diperlukan untuk
menyetel framing, intensitas lampu dan overlap dengan gedung tetangga.

Pemilihan sudut fokus kini memeriksa occlusion memakai bounding box mesh map
yang sudah ditransformasi ke dunia (`lib/buildingVisibility.ts`). Jika arah awal
terbuka, arah dipertahankan; jika terhalang, 16 arah horizontal dan dua elevasi
diuji melalui 27 sampel pada volume gedung. Prioritasnya mengurangi sampel yang
tertutup lalu meminimalkan perubahan sudut. Right/up vector untuk komposisi panel
dihitung ulang dari arah baru. Index map di-cache dan tidak memuat karakter.
Ini pendekatan bounding box konservatif, bukan pemeriksaan pixel atau collider
mesh presisi; jika tidak ada sudut sepenuhnya bebas, sudut dengan halangan paling
sedikit dipilih. Jalankan pemeriksaan geometri nyata dan sintetis dengan:

```sh
node --experimental-strip-types scripts/check-building-views.mjs
```

Klik karakter juga mengaktifkan front-follow camera perspective (FOV 55 derajat,
near 0.02, far 120), terpisah dari kamera orthographic map/gedung. Kamera berada 1,6 world unit
di depan arah hadap (yaw dikurangi facingOffset), setinggi 0,65 unit dan menatap
titik setinggi 0,38 unit pada karakter. Perspective memakai zoom 1 dengan aspect
mengikuti viewport; tidak lagi memakai zoom orthographic 600 untuk street view.
Kamera bergerak mundur mengikuti perjalanan dan berputar mengikuti belokan, dengan
exponential smoothing. Klik pertama hanya fokus tanpa mengubah motion; klik karakter
yang sedang difokuskan melakukan toggle Static/Walking.
Perjalanan tidak di-reset. Pause walk tetap mengontrol semua karakter.
Saat fokus, popover di atas karakter menyediakan tombol **Switch to back/front
view**. Zustand menyimpan `characterPov`; GSAP mengubah sudut follow kamera
antara 0 dan PI selama 1,25 detik, sehingga kamera mengitari karakter sambil tetap
mengikuti geraknya. Tombol ini tidak mengganti motion. Fokus baru dimulai dari POV
depan, dan reduced motion melewati animasi pergantian POV.
Transisi masuk memakai GSAP 1,25 detik dengan easing `power3.inOut`, sama seperti
fokus gedung. Posisi dan titik pandang bergerak dari overview menuju posisi depan
karakter yang terus diperbarui selama berjalan. Preferensi reduced motion melewati
transisi; Back atau pergantian karakter membatalkan tween sebelumnya.

`lib/characterTracking.ts` menyimpan referensi Group, bukan posisi di Zustand tiap
frame. Urutan callback: kontrol -2/-1, gerakan karakter -0.75, follow -0.5,
popover 0. Mode fokus gedung dan follow karakter saling eksklusif; Back/Escape
mengembalikan snapshot kamera sebelum fokus dan melanjutkan auto-rotate.
`lib/followCameraCollision.ts` memendekkan segmen dari karakter ke kamera sebelum
bounding box penghalang, dengan jarak aman 0,12 unit. Posisi hasil smoothing dicek
ulang agar belokan tidak menyapu kamera melewati dinding. Index geometri map
di-cache. Box yang sudah memuat target diabaikan; ini perkiraan konservatif,
bukan physics collider presisi atau jaminan tidak ada occlusion pada seluruh layar.
Saat Back to island atau Escape ditekan, kamera perspective bergerak kembali selama
1,25 detik (`power3.inOut`) menuju framing snapshot sebelum kamera orthographic
dipasang kembali. Auto-rotate dilanjutkan setelah transisi selesai. Reduced motion
melewati transisi. Uji visual tetap diperlukan, terutama dekat tembok dan pepohonan.

- `components/three/SceneCanvas.tsx`: Canvas, lighting, Suspense, WebGL fallback, error boundary. Loading berupa overlay DOM di luar Canvas (tanpa Html portal) dan menghilang setelah scene selesai commit agar aman saat Strict Mode mount/unmount.
- `components/three/Model.tsx`: GLB loader, skeleton-aware clone dan playback animation clip. Cache asset dikelola useGLTF; jangan dispose geometry/material cache saat instance dilepas.
- `components/island/IslandCamera.tsx`: orbit, pan, zoom dan reset kamera.
- `components/island/IslandMap.tsx`: map GLB atau placeholder.
- `components/island/PathCharacter.tsx`: mengikuti waypoint lurus dengan kecepatan world-unit/detik dan arah hadap mengikuti jalan. Jalur otomatis tertutup/loop; waypoint kosong atau berulang ditangani.
- `stores/useIslandStore.ts`: pause/resume dan reset view.
- `config/island.ts`: sumber konfigurasi asset, jalur dan kamera.
- `config/roads.ts`: 24 simpul persimpangan dan 32 ruas dua arah, diukur dari mesh jalan map; koordinat memakai transform map saat ini.
- `lib/roadNavigation.ts`: adjacency graph dan pemilihan cabang. `yarn check:roads` mengecek konektivitas, larangan potong diagonal, U-turn, dead end dan cakupan semua ruas pada 20 simulasi seeded (Node 22).

## Memasang asset nanti

Letakkan map di `public/models/maps/` dan karakter di `public/models/characters/`. Ubah `config/island.ts`:

```ts
// Tambahkan item ini ke array islandConfig.characters:
const newCharacter = {
  id: "new-character",
  name: "New Character",
  startNode: "east-junction",
  asset: {
    url: "/models/characters/character.glb",
    scale: 1,
    walkClip: "Walk", // Nama persis dari file GLB.
    animationTimeScale: 1,
    facingOffset: 0, // Radian; koreksi arah depan model.
  },
};
```

Sesuaikan position, rotation (radian), scale, kamera dan waypoint dengan koordinat map. `character.position` adalah offset lokal dari waypoint; tinggi jalan diatur lewat koordinat Y waypoint. Model diasumsikan origin berada di kaki dan menghadap +Z. Clip berjalan idealnya in-place agar root motion tidak menggeser karakter dari jalurnya. Kecepatan animasi default 1, tidak otomatis 0.001: disesuaikan setelah asset diperiksa.

Jaringan jalan masih ditentukan manual di `config/roads.ts`, belum navigation mesh atau collision detection otomatis. Jika transform atau map berubah, sesuaikan koordinat jaringan agar tetap berada di tengah jalan. `path` tetap tersedia sebagai fallback untuk komponen reusable ketika `roads` tidak diberikan. Placeholder jalan memakai garis untuk mengecek alur, bukan geometri jalan final.

UI memakai bahasa Inggris. Project ini tidak mengubah interactive-gallery dan belum dipublish. Asset asli tetap disimpan tanpa modifikasi. Map berukuran sekitar 29 MB dengan 13.589 mesh, sehingga optimasi asset/rendering masih relevan untuk pengembangan berikutnya.
