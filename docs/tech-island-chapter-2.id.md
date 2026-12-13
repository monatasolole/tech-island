# Tech Island - Chapter 2

Version 2.0 | 13 December 2026 | Bahasa Indonesia

Eksplorasi gedung dan kamera karakter. Panduan berbasis source untuk handoff developer.

## 1. Ringkasan perubahan

Chapter 1 menyediakan scene, jaringan jalan acak, Boby, Duckey, pause/resume, pose, dan auto-rotate. Chapter 2 menambahkan eksplorasi gedung dan kamera interaktif tanpa mengganti map atau karakter.

- Menu All, Campus, Public Service, Store dengan icon SVG dan indikator bounce.
- Sembilan popover gedung berdasarkan konfigurasi nama, kategori, anchor dunia dan roofMesh.
- Klik popover: fokus gedung, zoom dekat, sudut dengan halangan lebih sedikit, deskripsi dummy dan pencahayaan fokus.
- Klik pertama karakter: fokus kamera depan tanpa mengubah motion. Klik ulang karakter yang difokuskan: Walking/Static; perjalanan tetap berlangsung.
- Follow karakter memakai perspective camera, transisi masuk/keluar dan tombol switch POV depan/belakang.
- Saat fokus, popover karakter hanya menampilkan tombol switch. Nama/motion tetap ada pada label overview dan panel status bawah saat follow.

Dokumen ini snapshot Chapter 2, 13 Desember 2026, bukan pembaruan dokumentasi gallery/Monster Rift. Chapter 1 tetap disimpan sebagai sejarah. Tidak ada API/backend, akun pengguna, database, atau persistensi state pada fitur Chapter 2.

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
| Kantor Imigrasi | public-service | 1.41, 1.45, 2.73 |
| Kantor Kependudukan | public-service | -3.57, 1.45, -6.40 |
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

buildingDetails.ts menyimpan deskripsi dummy per ID. Teks UI berbahasa Inggris; nama kantor tetap sesuai konfigurasi pengguna.

## 6. Memilih sudut tanpa halangan

getVisibilityIndex(root) menelusuri hanya root map, memperbarui world matrix, menghitung bounding box geometri dan menerapkannya ke matrixWorld. WeakMap menyimpan index berdasarkan root dan matrix root. Mesh transparan hampir tak terlihat dilewati; hanya box dengan maxY>0.12 menjadi blocker. Karakter tidak masuk index.

chooseBuildingView membuat 27 titik uji (3x3x3) pada volume perkiraan gedung. Box di footprint sendiri dikecualikan. Ray dari posisi kandidat ke tiap titik menghitung fraksi sampel tertutup. Jika arah awal bebas, arah dipertahankan. Jika terhalang, 16 sudut horizontal pada dua elevasi diuji. Cost = blocked*100 + turn*0.1 + elevationChange*0.2.

Sudut dengan cost terkecil dipilih. Vector right/up komposisi dihitung ulang setelah memilih sudut, agar gedung tetap berada di kiri panel. scripts/check-building-views.mjs menguji obstacle sintetis dan 9 gedung x 4 arah awal pada geometri map nyata, tanpa memuat tekstur.

Batasan: box bersifat konservatif dan bukan bentuk mesh presisi. Index tidak otomatis diperbarui bila hanya child geometry/transform berubah dan matrix root tetap. Tidak ada jaminan semua pixel gedung terlihat; transisi kamera juga belum collision-safe di seluruh lintasannya. Map dinamis memerlukan invalidasi cache atau index baru.

## 7. Klik karakter dan urutan frame

PathCharacter menghentikan propagation klik dan mengabaikan drag dengan event.delta>4. Jika ID yang diklik sama dengan followedCharacterId, togglePose(id) dijalankan. Jika berbeda, followCharacter(id) dijalankan tanpa mengubah pose.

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

## 12. Lampiran source snapshot

Source berikut adalah salinan aktual saat dokumentasi dibuat. Setiap blok memiliki nomor baris dan hash SHA-256 untuk menelusuri perubahan. Ini bukan kode tambahan yang perlu disalin kembali ke aplikasi. Pembahasan pada bagian sebelumnya menjelaskan alur, alasan, rumus dan batasannya.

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

SHA-256: 7eda4e50b1e617a876c4526ea41819e885ebddd50d4a8ab72a0587a933c2e1e3

```ts

001  import type { BuildingDefinition } from "@/types/building";
002  
003  // Names/categories follow the annotated reference. Roof centers are measured
004  // from the current GLB; update these anchors if the map transform changes.
005  export const buildings: readonly BuildingDefinition[] = [
006    { id: "pallapa-university", name: "Pallapa University", category: "campus", position: [-1.78, 4.18, -0.07], roofMesh: "Part3986_Part205Mtl_0" },
007    { id: "monata-university", name: "Monata University", category: "campus", position: [1.03, 4.18, -0.07], roofMesh: "Part5018_Part205Mtl_0" },
008    { id: "adella-university", name: "Adella University", category: "campus", position: [2.65, 1.45, -4.30], roofMesh: "Part1327_Part205Mtl_0" },
009    { id: "kantor-imigrasi", name: "Kantor Imigrasi", category: "public-service", position: [1.41, 1.45, 2.73], roofMesh: "Part2792_Part205Mtl_0" },
010    { id: "kantor-kependudukan", name: "Kantor Kependudukan", category: "public-service", position: [-3.57, 1.45, -6.40], roofMesh: "Part985_Part205Mtl_0" },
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

SHA-256: 6cf1276a71bf11dabf88baae80633ac35e200d874f211d5e123cbac1e4bf47d0

```ts

001  import { create } from "zustand";
002  import type { BuildingCategoryFilter } from "@/types/building";
003  
004  type IslandState = {
005    isWalking: boolean;
006    cameraResetKey: number;
007    staticPoses: Record<string, boolean>;
008    focusedBuildingId: string | null;
009    followedCharacterId: string | null;
010    characterPov: "front" | "back";
011    toggleCharacterPov: () => void;
012    followCharacter: (id: string | null) => void;
013    focusBuilding: (id: string | null) => void;
014    selectedBuildingCategory: BuildingCategoryFilter;
015    selectBuildingCategory: (category: BuildingCategoryFilter) => void;
016    togglePose: (id: string) => void;
017    toggleWalking: () => void;
018    resetCamera: () => void;
019  };
020  
021  export const useIslandStore = create<IslandState>((set) => ({
022    isWalking: true,
023    cameraResetKey: 0,
024    staticPoses: {},
025    focusedBuildingId: null,
026    followedCharacterId: null,
027    characterPov: "front",
028    toggleCharacterPov: () => set((state) => state.followedCharacterId ? { characterPov: state.characterPov === "front" ? "back" : "front" } : {}),
029    followCharacter: (id) => set({ followedCharacterId: id, focusedBuildingId: null, characterPov: "front" }),
030    focusBuilding: (id) => set({ focusedBuildingId: id, followedCharacterId: null }),
031    selectedBuildingCategory: "all",
032    selectBuildingCategory: (category) => set({ selectedBuildingCategory: category }),
033    togglePose: (id) => set((state) => ({ staticPoses: { ...state.staticPoses, [id]: !state.staticPoses[id] } })),
034    toggleWalking: () => set((state) => ({ isWalking: !state.isWalking })),
035    resetCamera: () => set((state) => ({ cameraResetKey: state.cameraResetKey + 1 })),
036  }));

```

### components/island/IslandExperience.tsx

Komposisi overlay berdasarkan mode.

SHA-256: fce0eb0b2fac1e2f9db40c24dde8193faf31eee551296a844ddf68a32b46c8e7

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
010  import { useIslandStore } from "@/stores/useIslandStore";
011  import { LoadingMessage } from "@/components/ui/LoadingMessage";
012  
013  const IslandScene = dynamic(() => import("./IslandScene"), { ssr: false, loading: () => <LoadingMessage>Preparing your island…</LoadingMessage> });
014  
015  const panelClasses = "rounded-[18px] border border-white bg-[#ffffffed] shadow-[0_8px_30px_#23494312]";
016  const buttonClasses = "cursor-pointer rounded-[11px] border-0 bg-[#edf5f2] p-2.5 text-[13px] leading-[normal] text-[#173d39] hover:bg-[#d7eae3] focus-visible:outline-3 focus-visible:outline-offset-4 focus-visible:outline-[#238d82] min-[601px]:px-4 min-[601px]:py-3 min-[601px]:text-base";
017  
018  export function IslandExperience() {
019    const labelRefs = useRef<Record<string, HTMLDivElement | null>>({});
020    const buildingLabelRefs = useRef<Record<string, HTMLDivElement | null>>({});
021    const isWalking = useIslandStore((state) => state.isWalking);
022    const toggleWalking = useIslandStore((state) => state.toggleWalking);
023    const resetCamera = useIslandStore((state) => state.resetCamera);
024    const focusedBuildingId = useIslandStore((state) => state.focusedBuildingId);
025    const followedCharacterId = useIslandStore((state) => state.followedCharacterId);
026    const focusActive = Boolean(focusedBuildingId || followedCharacterId);
027    return <main className="relative h-dvh w-full overflow-hidden">
028      <div className="absolute inset-0" aria-label="Interactive 3D island"><IslandScene labelRefs={labelRefs} buildingLabelRefs={buildingLabelRefs} /></div>
029      {!focusActive && <BuildingPopovers labelRefs={buildingLabelRefs} />}
030      {!focusedBuildingId && <CharacterPopovers labelRefs={labelRefs} />}
031      {focusedBuildingId && <BuildingFocusPanel />}
032      {followedCharacterId && <CharacterFollowPanel />}
033      <header className="pointer-events-none absolute inset-x-3 top-3 flex items-center justify-between gap-2 min-[601px]:inset-x-6 min-[601px]:top-6">
034        <div className={`${panelClasses} p-3.5 text-[17px] leading-[normal] font-bold tracking-[-0.5px] min-[601px]:px-[22px] min-[601px]:py-4 min-[601px]:text-xl`}>tech<span className="text-[#328d7d]">island.</span></div>
035        <nav className={`${panelClasses} pointer-events-auto flex gap-2 p-2`} aria-label="Island controls">
036          <button className={buttonClasses} onClick={toggleWalking} aria-pressed={!isWalking}>{isWalking ? "Pause walk" : "Resume walk"}</button>
037          {!focusActive && <button className={buttonClasses} onClick={resetCamera}>Reset view</button>}
038        </nav>
039      </header>
040      {!focusActive && <BuildingCategoryMenu />}
041      {!focusActive && <section className={`${panelClasses} pointer-events-none absolute inset-x-3 bottom-3 p-4 min-[601px]:inset-x-auto min-[601px]:bottom-6 min-[601px]:left-6 min-[601px]:max-w-[350px] min-[601px]:p-[22px]`}>
042        <p className="mb-2 text-xs leading-[normal] font-bold tracking-[2px] text-[#328d7d] uppercase">Explore Tech Island</p>
043        <h1 className="mb-2.5 text-[23px] leading-[normal] font-bold tracking-[-1px] min-[601px]:text-[28px]">Meet Boby &amp; Duckey.</h1>
044        <p className="m-0 text-sm leading-[1.6] text-[#536d68]">Drag to orbit · Right-drag to pan · Scroll to zoom. Click an explorer to follow from the front. Click again while focused to switch between walking and static poses.</p>
045      </section>}
046    </main>;
047  }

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

SHA-256: ccdc08de23c926712f22e9f4a021614ec016c40685d7a9f336f41bc9a830a2c2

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
031    const focusActive = Boolean(focusedId || followedId);
032    const followPosition = useRef(new Vector3());
033    const followTarget = useRef(new Vector3());
034    const characterPosition = useRef(new Vector3());
035    const reducedMotion = useRef(false);
036    const savedView = useRef<{ position: Vector3; target: Vector3; zoom: number } | null>(null);
037    const transitioning = useRef(false);
038  
039    useEffect(() => {
040      const preference = window.matchMedia("(prefers-reduced-motion: reduce)");
041      const update = () => { reducedMotion.current = preference.matches; };
042      update();
043      preference.addEventListener("change", update);
044      return () => preference.removeEventListener("change", update);
045    }, []);
046  
047    useEffect(() => {
048      if (!followedId) { followAngle.current.value = 0; return; }
049      const tween = gsap.to(followAngle.current, {
050        value: characterPov === "back" ? Math.PI : 0,
051        duration: reducedMotion.current ? 0 : 1.25,
052        ease: "power3.inOut",
053      });
054      return () => { tween.kill(); };
055    }, [characterPov, followedId]);
056  
057    useEffect(() => {
058      const control = controls.current;
059      const camera = overviewCamera.current;
060      if (!control || !(camera instanceof OrthographicCamera)) return;
061      let tween: gsap.core.Tween | undefined;
062      const animate = (position: Vector3, target: Vector3, zoom: number) => {
063        tween?.kill();
064        transitioning.current = true;
065        control.autoRotate = false;
066        control.enableDamping = false;
067        control.maxPolarAngle = Math.PI / 2 - 0.03;
068        control.maxZoom = Math.max(cameraConfig.maxZoom, 600);
069        const values = { px: camera.position.x, py: camera.position.y, pz: camera.position.z, tx: control.target.x, ty: control.target.y, tz: control.target.z, zoom: camera.zoom };
070        tween = gsap.to(values, {
071          px: position.x, py: position.y, pz: position.z,
072          tx: target.x, ty: target.y, tz: target.z, zoom,
073          duration: window.matchMedia("(prefers-reduced-motion: reduce)").matches ? 0 : 1.25,
074          ease: "power3.inOut",
075          onUpdate: () => {
076            const liveCamera = get().camera;
077            if (!(liveCamera instanceof OrthographicCamera)) return;
078            liveCamera.position.set(values.px, values.py, values.pz);
079            liveCamera.zoom = values.zoom;
080            liveCamera.updateProjectionMatrix();
081            controls.current?.target.set(values.tx, values.ty, values.tz);
082            controls.current?.update();
083          },
084          onComplete: () => { transitioning.current = false; },
085        });
086      };
087      if (followedId) {
088        savedView.current ??= { position: camera.position.clone(), target: control.target.clone(), zoom: camera.zoom };
089        control.autoRotate = false;
090        control.enableDamping = false;
091        return;
092      }
093      if (focusedId) {
094        const building = buildings.find((item) => item.id === focusedId);
095        if (!building) return;
096        savedView.current ??= { position: camera.position.clone(), target: control.target.clone(), zoom: camera.zoom };
097        const focus = () => {
098          const { width, height } = get().size;
099          const desktop = width > 800;
100          const buildingHeight = Math.max(0.6, building.position[1] - 0.25);
101          const zoom = Math.max(30, Math.min(360, height * (desktop ? 0.86 : 0.52) / (buildingHeight + 0.7), width * (desktop ? 0.58 : 0.85) / 2.6));
102          let offset = savedView.current!.position.clone().sub(savedView.current!.target);
103          const scene = get().scene;
104          let mapRoot = scene.getObjectByName(building.roofMesh);
105          if (mapRoot) {
106            while (mapRoot.parent && mapRoot.parent !== scene) mapRoot = mapRoot.parent;
107            offset = chooseBuildingView(getVisibilityIndex(mapRoot), building, offset).offset;
108          }
109          const center = new Vector3(building.position[0], buildingHeight / 2, building.position[2]);
110          // Recompute the composition axes from the chosen angle, not the old
111          // camera matrix, so the building stays left of the details panel.
112          const forward = offset.clone().normalize();
113          const right = new Vector3().crossVectors(camera.up, forward).normalize();
114          const up = new Vector3().crossVectors(forward, right).normalize();
115          if (desktop) center.addScaledVector(right, width * 0.17 / zoom);
116          else center.addScaledVector(up, -height * 0.13 / zoom);
117          animate(center.clone().add(offset), center, zoom);
118        };
119        focus();
120        window.addEventListener("resize", focus);
121        return () => { tween?.kill(); window.removeEventListener("resize", focus); transitioning.current = false; };
122      }
123      if (savedView.current) {
124        const previous = savedView.current;
125        if (get().camera === followCamera.current) {
126          // Restore the hidden overview first; the perspective exit tween below
127          // approaches this view before handing rendering back to it.
128          camera.position.copy(previous.position);
129          camera.zoom = previous.zoom;
130          camera.updateProjectionMatrix();
131          control.target.copy(previous.target);
132          control.update();
133        } else animate(previous.position, previous.target, previous.zoom);
134        savedView.current = null;
135      }
136      return () => { tween?.kill(); transitioning.current = false; };
137    }, [focusedId, followedId, get]);
138  
139    useEffect(() => {
140      if (!followedId) {
141        if (get().camera !== followCamera.current) return;
142        const camera = followCamera.current;
143        const overview = overviewCamera.current;
144        const startPosition = camera.position.clone();
145        const startTarget = entryTarget.current.clone();
146        const target = controls.current?.target.clone() ?? new Vector3(...cameraConfig.target);
147        const destination = overview.position.clone();
148        if (overview instanceof OrthographicCamera) {
149          const visibleHeight = (overview.top - overview.bottom) / overview.zoom;
150          const distance = visibleHeight / (2 * Math.tan(camera.fov * Math.PI / 360));
151          destination.sub(target).normalize().multiplyScalar(distance).add(target);
152        }
153        const progress = { value: 0 };
154        const lookTarget = new Vector3();
155        transitioning.current = true;
156        const tween = gsap.to(progress, {
157          value: 1,
158          duration: reducedMotion.current ? 0 : 1.25,
159          ease: "power3.inOut",
160          onUpdate: () => {
161            camera.position.lerpVectors(startPosition, destination, progress.value);
162            lookTarget.lerpVectors(startTarget, target, progress.value);
163            entryTarget.current.copy(lookTarget);
164            camera.aspect = get().size.width / get().size.height;
165            camera.lookAt(lookTarget);
166            camera.updateProjectionMatrix();
167          },
168          onComplete: () => {
169            get().set({ camera: overview });
170            transitioning.current = false;
171          },
172        });
173        return () => { tween.kill(); transitioning.current = false; };
174      }
175      const scene = get().scene;
176      let mapRoot = scene.getObjectByName(buildings[0].roofMesh);
177      if (mapRoot) {
178        while (mapRoot.parent && mapRoot.parent !== scene) mapRoot = mapRoot.parent;
179        followObstacles.current = getVisibilityIndex(mapRoot).boxes;
180      } else followObstacles.current = [];
181      const previousCamera = overviewCamera.current;
182      const entry = followEntry.current;
183      const continuingFollow = get().camera === followCamera.current;
184      const target = continuingFollow ? entryTarget.current : controls.current?.target ?? new Vector3(...cameraConfig.target);
185      entry.target.copy(target);
186      entry.position.copy(continuingFollow ? followCamera.current.position : previousCamera.position);
187      // Match the overview's visible height at its target plane before dollying
188      // into the moving character. Keep the perspective lens constant throughout.
189      if (!continuingFollow && previousCamera instanceof OrthographicCamera) {
190        const visibleHeight = (previousCamera.top - previousCamera.bottom) / previousCamera.zoom;
191        const distance = visibleHeight / (2 * Math.tan(followCamera.current.fov * Math.PI / 360));
192        entry.position.sub(target).normalize().multiplyScalar(distance).add(target);
193      }
194      entry.lift = entry.position.distanceTo(target) * 0.15;
195      entry.progress = reducedMotion.current ? 1 : 0;
196      followCamera.current.position.copy(entry.position);
197      followCamera.current.aspect = get().size.width / get().size.height;
198      followCamera.current.lookAt(target);
199      followCamera.current.updateProjectionMatrix();
200      get().set({ camera: followCamera.current });
201      const tween = gsap.to(entry, {
202        progress: 1,
203        duration: reducedMotion.current ? 0 : 1.25,
204        ease: "power3.inOut",
205      });
206      return () => { tween.kill(); };
207    }, [followedId, get]);
208  
209    useEffect(() => () => {
210      // Also restore the default camera when the whole experience unmounts.
211      if (get().camera === followCamera.current) get().set({ camera: overviewCamera.current });
212    }, [get]);
213  
214    useEffect(() => {
215      const canvas = get().gl.domElement;
216      const pointers = new Set<number>();
217      const press = (event: PointerEvent) => {
218        pointers.add(event.pointerId);
219        setIsPressed(true);
220        if (controls.current) controls.current.autoRotate = false;
221      };
222      const release = (event: PointerEvent) => {
223        pointers.delete(event.pointerId);
224        setIsPressed(pointers.size > 0);
225        const state = useIslandStore.getState();
226        if (controls.current) controls.current.autoRotate = pointers.size === 0 && !state.focusedBuildingId && !state.followedCharacterId && !transitioning.current;
227      };
228      const reset = () => {
229        pointers.clear();
230        setIsPressed(false);
231        const state = useIslandStore.getState();
232        if (controls.current) controls.current.autoRotate = !state.focusedBuildingId && !state.followedCharacterId && !transitioning.current;
233      };
234      // Capture also handles presses on characters that stop R3F propagation.
235      canvas.addEventListener("pointerdown", press, true);
236      window.addEventListener("pointerup", release, true);
237      window.addEventListener("pointercancel", release, true);
238      window.addEventListener("blur", reset);
239      return () => {
240        canvas.removeEventListener("pointerdown", press, true);
241        window.removeEventListener("pointerup", release, true);
242        window.removeEventListener("pointercancel", release, true);
243        window.removeEventListener("blur", reset);
244      };
245    }, [get]);
246  
247    useFrame((_, delta) => {
248      if (!controls.current) return;
249      controls.current.autoRotate = !focusActive && !isPressed && !transitioning.current;
250      controls.current.enabled = !focusActive && !transitioning.current;
251      controls.current.enableDamping = !focusActive && !transitioning.current;
252      // Front-follow needs an almost horizontal view. Keep that range while
253      // returning too, so OrbitControls does not snap back to the map tilt.
254      controls.current.maxPolarAngle = followedId || transitioning.current ? Math.PI / 2 - 0.03 : Math.PI / 2.5;
255      controls.current.maxZoom = followedId || transitioning.current ? Math.max(cameraConfig.maxZoom, 600) : focusedId ? Math.max(cameraConfig.maxZoom, 360) : cameraConfig.maxZoom;
256      // three-stdlib OrbitControls uses a fixed 60 Hz auto-rotation step.
257      // Compensate for frame rate; negative speed orbits to the right.
258      controls.current.autoRotateSpeed = -0.22 * Math.min(delta, 0.05) * 60;
259    }, -2);
260  
261    // Road movement runs at -0.75, then tracking at -0.5, then DOM labels at 0.
262    useFrame(({ camera, size }, delta) => {
263      if (!followedId || camera !== followCamera.current) return;
264      const tracked = characterTracking.get(followedId);
265      if (!tracked) return;
266      tracked.object.getWorldPosition(characterPosition.current);
267      const yaw = tracked.object.rotation.y - tracked.facingOffset + followAngle.current.value;
268      followTarget.current.copy(characterPosition.current).setY(characterPosition.current.y + 0.38);
269      // Orbit to the chosen side while continuing to follow road movement.
270      followPosition.current.set(characterPosition.current.x + Math.sin(yaw) * 1.6, characterPosition.current.y + 0.65, characterPosition.current.z + Math.cos(yaw) * 1.6);
271      safeFollowPosition(followTarget.current, followPosition.current, followObstacles.current, followPosition.current);
272      const entry = followEntry.current;
273      if (entry.progress < 1 && !reducedMotion.current) {
274        // The destination tracks live movement, so walking continues during entry.
275        camera.position.lerpVectors(entry.position, followPosition.current, entry.progress);
276        camera.position.y += Math.sin(Math.PI * entry.progress) * entry.lift;
277        entryTarget.current.lerpVectors(entry.target, followTarget.current, entry.progress);
278      } else {
279        const blend = reducedMotion.current ? 1 : 1 - Math.exp(-5 * Math.min(delta, 0.05));
280        camera.position.lerp(followPosition.current, blend);
281        // Recheck after smoothing so turns do not sweep the camera through walls.
282        safeFollowPosition(followTarget.current, camera.position, followObstacles.current, camera.position);
283        entryTarget.current.copy(followTarget.current);
284      }
285      followCamera.current.aspect = size.width / size.height;
286      camera.lookAt(entryTarget.current);
287      camera.updateProjectionMatrix();
288    }, -0.5);
289  
290    useEffect(() => {
291      const camera = overviewCamera.current;
292      camera.position.set(...cameraConfig.position);
293      if ("zoom" in camera) camera.zoom = cameraConfig.zoom;
294      camera.updateProjectionMatrix();
295      controls.current?.target.set(...cameraConfig.target);
296      controls.current?.update();
297    }, [get, resetKey]);
298  
299    return <OrbitControls ref={controls} camera={overviewControlsCamera} makeDefault enabled={!focusActive} autoRotate={!isPressed && !focusActive} autoRotateSpeed={-0.22} enableDamping={!focusActive} dampingFactor={0.08} target={cameraConfig.target} minZoom={cameraConfig.minZoom} maxZoom={cameraConfig.maxZoom} minPolarAngle={Math.PI / 5} maxPolarAngle={followedId ? Math.PI / 2 - 0.03 : Math.PI / 2.5} />;
300  }

```

### components/island/PathCharacter.tsx

Gerak jalan, registry, klik mode/pose dan anchor label.

SHA-256: f34c6556c964ce5017542f9f047a6559c29b81fed19fbb4a2a61cfa0fd1e4a51

```ts

001  "use client";
002  
003  import { useEffect, useMemo, useRef, useState } from "react";
004  import { useFrame } from "@react-three/fiber";
005  import { useCursor } from "@react-three/drei";
006  import { Group, Vector3 } from "three";
007  import { Model } from "@/components/three/Model";
008  import { useIslandStore } from "@/stores/useIslandStore";
009  import type { CharacterAsset, Vector3Tuple, RoadNetwork } from "@/types/island";
010  import { buildRoadGraph, chooseNextRoad, roadKey } from "@/lib/roadNavigation";
011  import type { CharacterLabelRefs } from "./CharacterPopovers";
012  import { characterTracking } from "@/lib/characterTracking";
013  
014  // Piecewise linear path: constant world-space speed and no corner overshoot.
015  export function PathCharacter({ id, labelRefs, asset, path, roads, startNode, speed }: { id: string; labelRefs?: CharacterLabelRefs; asset: CharacterAsset | null; path: Vector3Tuple[]; roads?: RoadNetwork; startNode?: string; speed: number }) {
016    const root = useRef<Group>(null);
017    const distance = useRef(0);
018    const isWalking = useIslandStore((state) => state.isWalking);
019    // Pose playback is independent of movement along the road network.
020    const staticPose = useIslandStore((state) => state.staticPoses[id] ?? false);
021    const togglePose = useIslandStore((state) => state.togglePose);
022    const followCharacter = useIslandStore((state) => state.followCharacter);
023    useEffect(() => {
024      const object = root.current;
025      if (!object) return;
026      characterTracking.set(id, { object, facingOffset: asset?.facingOffset ?? 0 });
027      return () => { if (characterTracking.get(id)?.object === object) characterTracking.delete(id); };
028    }, [id, asset?.facingOffset]);
029    const [hovered, setHovered] = useState(false);
030    useCursor(hovered);
031    const graph = useMemo(() => roads ? buildRoadGraph(roads) : null, [roads]);
032    const journey = useRef<{ network: RoadNetwork; current: string; previous: string | null; next: string | null; travelled: number; visits: Map<string, number> } | null>(null);
033    const fromPoint = useMemo(() => new Vector3(), []);
034    const toPoint = useMemo(() => new Vector3(), []);
035    const labelPoint = useMemo(() => new Vector3(), []);
036    const route = useMemo(() => {
037      const points = path.map((point) => new Vector3(...point));
038      const segments = points.map((from, index) => {
039        const to = points[(index + 1) % points.length];
040        return { from, to, length: from.distanceTo(to) };
041      }).filter((segment) => segment.length > 0);
042      return { segments, length: segments.reduce((total, segment) => total + segment.length, 0) };
043    }, [path]);
044  
045    useFrame((_, delta) => {
046      if (!root.current) return;
047      if (roads && graph) {
048        if (journey.current?.network !== roads) {
049          journey.current = { network: roads, current: startNode ?? roads.start, previous: null, next: null, travelled: 0, visits: new Map() };
050        }
051        const walker = journey.current;
052        let budget = isWalking ? Math.max(0, speed) * Math.min(delta, 0.05) : 0;
053        // Carry remaining movement across junctions without teleporting.
054        for (let step = 0; step < 32; step++) {
055          walker.next ??= chooseNextRoad(graph, walker.current, walker.previous, walker.visits);
056          if (!walker.next || !roads.nodes[walker.current]) return;
057          fromPoint.set(...roads.nodes[walker.current]);
058          toPoint.set(...roads.nodes[walker.next]);
059          const length = fromPoint.distanceTo(toPoint);
060          const movement = Math.min(budget, length - walker.travelled);
061          walker.travelled += movement;
062          budget -= movement;
063          root.current.position.lerpVectors(fromPoint, toPoint, walker.travelled / length);
064          const heading = Math.atan2(toPoint.x - fromPoint.x, toPoint.z - fromPoint.z) + (asset?.facingOffset ?? 0);
065          const difference = Math.atan2(Math.sin(heading - root.current.rotation.y), Math.cos(heading - root.current.rotation.y));
066          if (isWalking) root.current.rotation.y += difference * (1 - Math.exp(-10 * delta));
067          if (walker.travelled < length) break;
068          const key = roadKey(walker.current, walker.next);
069          walker.visits.set(key, (walker.visits.get(key) ?? 0) + 1);
070          walker.previous = walker.current;
071          walker.current = walker.next;
072          walker.next = null;
073          walker.travelled = 0;
074          if (budget <= 0) break;
075        }
076        return;
077      }
078      if (route.length === 0) return;
079      if (isWalking) distance.current = (distance.current + Math.max(0, speed) * Math.min(delta, 0.05)) % route.length;
080      let remaining = distance.current % route.length;
081      for (const segment of route.segments) {
082        if (remaining <= segment.length) {
083          root.current.position.lerpVectors(segment.from, segment.to, remaining / segment.length);
084          root.current.rotation.y = Math.atan2(segment.to.x - segment.from.x, segment.to.z - segment.from.z) + (asset?.facingOffset ?? 0);
085          break;
086        }
087        remaining -= segment.length;
088      }
089    }, -0.75);
090  
091    // Runs after the movement callback, and projects the anchor into the DOM
092    // overlay. Only screen coordinates are updated per frame, not React state.
093    useFrame(({ camera, size }) => {
094      const element = labelRefs?.current[id];
095      if (!root.current || !element) return;
096      root.current.getWorldPosition(labelPoint);
097      labelPoint.setY(labelPoint.y + (asset?.labelHeight ?? 0.8));
098      labelPoint.project(camera);
099      const visible = root.current.visible && Math.abs(labelPoint.x) <= 1 && Math.abs(labelPoint.y) <= 1 && Math.abs(labelPoint.z) <= 1;
100      element.style.setProperty("visibility", visible ? "visible" : "hidden");
101      if (visible) element.style.setProperty("transform", `translate3d(${(labelPoint.x + 1) * size.width / 2}px,${(1 - labelPoint.y) * size.height / 2}px,0)`);
102    });
103  
104    return <group
105      ref={root}
106      visible={roads ? Boolean(roads.nodes[startNode ?? roads.start]) : route.length > 0}
107      onClick={(event) => {
108        event.stopPropagation();
109        // Dragging the camera across Boby must not change his pose.
110        if (event.delta > 4) return;
111        if (useIslandStore.getState().followedCharacterId === id) togglePose(id);
112        else followCharacter(id);
113      }}
114      onPointerOver={(event) => { event.stopPropagation(); setHovered(true); }}
115      onPointerOut={() => setHovered(false)}
116    >
117      {asset?.hitArea && <mesh position={asset.hitArea.position}>
118        <boxGeometry args={asset.hitArea.size} />
119        <meshBasicMaterial transparent opacity={0} depthWrite={false} colorWrite={false} />
120      </mesh>}
121      {asset ? <Model {...asset} animationClip={staticPose ? undefined : asset.walkClip} animationTimeScale={asset.animationTimeScale} paused={!isWalking} /> : <group position={[0, 0.3, 0]}>
122        <mesh><capsuleGeometry args={[0.13, 0.28, 4, 8]} /><meshStandardMaterial color="#ed8e5c" /></mesh>
123        <mesh position={[0, 0.36, 0]}><sphereGeometry args={[0.13, 12, 8]} /><meshStandardMaterial color="#fff3db" /></mesh>
124      </group>}
125    </group>;
126  }

```

### components/island/CharacterPopovers.tsx

Label overview dan tombol POV saat fokus.

SHA-256: c932dd58dda17ef5b7c5554c89f92ee042302dd8cbefe4f69c0822180f637e6a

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
012    const followedId = useIslandStore((state) => state.followedCharacterId);
013    const pov = useIslandStore((state) => state.characterPov);
014    const togglePov = useIslandStore((state) => state.toggleCharacterPov);
015    return <div className="pointer-events-none absolute inset-0 overflow-hidden" aria-label="Character poses">
016      {islandConfig.characters.filter((character) => !followedId || character.id === followedId).map((character) => <div
017        key={character.id}
018        ref={(element) => { labelRefs.current[character.id] = element; }}
019        className="invisible absolute top-0 left-0 will-change-transform"
020      >
021        <div className="relative -translate-x-1/2 -translate-y-full rounded-xl border border-white bg-white/95 px-3 py-2 text-center shadow-lg">
022          {!followedId && <>
023            <p className="m-0 text-sm leading-tight font-bold text-[#173d39]">{character.name}</p>
024            <p className="m-0 mt-1 text-xs leading-tight text-[#328d7d]">{staticPoses[character.id] ? "Static" : "Walking"}</p>
025          </>}
026          {followedId === character.id && <button
027            type="button"
028            onClick={(event) => { event.stopPropagation(); togglePov(); }}
029            aria-label={`Switch to ${pov === "front" ? "back" : "front"} view of ${character.name}`}
030            className="pointer-events-auto cursor-pointer rounded-lg bg-[#edf5f2] px-3 py-2 text-xs font-semibold whitespace-nowrap text-[#173d39] transition-colors hover:bg-[#d7eae3] focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-[#238d82]"
031          >Switch to {pov === "front" ? "back" : "front"} view ↻</button>}
032          <span aria-hidden="true" className="absolute -bottom-1 left-1/2 size-2 -translate-x-1/2 rotate-45 bg-white" />
033        </div>
034      </div>)}
035    </div>;
036  }

```

### components/island/CharacterFollowPanel.tsx

Back/Escape dan status POV di bawah.

SHA-256: 52402020d4eedd925280a6fbf7ce0205c157320149f803ddd5a30cb6fbae1dda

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
012    const button = useRef<HTMLButtonElement>(null);
013    const character = islandConfig.characters.find((item) => item.id === id);
014    useEffect(() => {
015      button.current?.focus();
016      const escape = (event: KeyboardEvent) => { if (event.key === "Escape") followCharacter(null); };
017      window.addEventListener("keydown", escape);
018      return () => window.removeEventListener("keydown", escape);
019    }, [followCharacter]);
020    if (!character) return null;
021    return <>
022      <button ref={button} type="button" onClick={() => followCharacter(null)} className="absolute top-[100px] left-3 z-20 cursor-pointer rounded-xl border border-white bg-white/95 px-5 py-3 text-sm font-semibold text-[#173d39] shadow-lg hover:bg-white focus-visible:outline-2 focus-visible:outline-offset-4 focus-visible:outline-[#238d82] min-[601px]:left-6">Back to island</button>
023      <section aria-label="Following character" className="pointer-events-none absolute bottom-6 left-1/2 -translate-x-1/2 rounded-2xl border border-white bg-white/95 px-6 py-4 text-center shadow-lg">
024        <h2 className="text-lg font-bold text-[#173d39]">Following {character.name}</h2>
025        <p className="mt-1 text-sm text-[#328d7d]">{staticPose ? "Static" : "Walking"} · {pov === "front" ? "Front" : "Back"} view</p>
026      </section>
027    </>;
028  }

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
