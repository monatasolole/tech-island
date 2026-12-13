# Tech Island
## Chapter 1 - Fondasi dan dunia interaktif

Versi dokumentasi: 1.0 | 11 December 2026 | Bahasa Indonesia

Dokumen ini adalah snapshot akhir Chapter 1, bukan dokumentasi project interactive-gallery. Penjelasan didasarkan pada source lokal; lampiran menyertakan seluruh source aplikasi dan konfigurasi yang ditulis tangan, lengkap dengan nomor baris dan SHA-256. Nomor baris berlaku untuk snapshot ini.

## Daftar isi

1. Hasil dan batasan
2. Setup step by step
3. Library dan tanggung jawab
4. Arsitektur dan diagram
5. Gerakan, pose dan state
6. Konfigurasi aktual
7. Panduan perubahan
8. Penjelasan tiap file
9. Verifikasi dan troubleshooting
10. Riwayat Chapter 1
11. Lampiran source lengkap

## 1. Hasil dan batasan

Website satu halaman dengan map GLB, Boby dan Duckey. Keduanya menjelajah jaringan jalan secara independen, memakai animasi loop dan toggle Static Pose saat diklik. Popover mengikuti posisi karakter. Kamera orthographic mendukung orbit, pan, zoom, reset dan auto-rotate perlahan ke kanan. UI berbahasa Inggris dan memakai utility Tailwind.

Belum ada navmesh, pathfinding ke tujuan, collision avoidance, pencegahan karakter saling menembus, backend, penyimpanan state permanen, atau deploy. Graph manual tidak otomatis membaca jalan dari GLB. Label bisa terlihat di depan gedung karena tidak ada occlusion. Map asli sekitar 29 MiB dan 13.589 mesh belum dioptimasi. Tidak ada batas FPS 60 eksplisit dalam tech-island; rAF mengikuti browser/perangkat.

## 2. Setup step by step

1. Gunakan Node.js 22 LTS dan Yarn Classic 1.22.22. Versi ini diperlukan untuk script pemeriksaan TypeScript via type stripping.
2. Buka terminal pada direktori tech-island (bukan direktori induk).
3. Install dari yarn.lock. Jangan membuat lockfile npm baru.
4. Pastikan tiga asset berada di lokasi public di bawah.
5. Jalankan dev server dan buka localhost:3002.
6. Tunggu asset selesai dimuat, lalu cek interaksi manual.

```sh
cd /Users/rezalukman/Project/project/tech-island
node --version
yarn --version
yarn install --frozen-lockfile
yarn dev --port 3002
```

```text
public/models/maps/jujutsu_shenanigans_map.glb
public/models/characters/pinguin_boby.glb
public/models/characters/duck_walk_free.glb
```

URL runtime menghilangkan prefix public: /models/characters/duck_walk_free.glb. yarn dev menggunakan Turbopack; yarn build menggunakan webpack; yarn start memerlukan build yang berhasil. package-lock.npm-backup.json adalah backup migrasi yang diabaikan Git dan tidak dipakai Yarn. next-env.d.ts dan folder .next dibuat Next, tidak diedit manual.

## 3. Library dan tanggung jawab

| Library | Peran |
| --- | --- |
| Next.js 16.5.1 | App Router, client/server boundary, dev/build/server. |
| React / React DOM 19.2.8 | Komponen, hooks, DOM UI; React DOM mengelola root website. |
| Three.js ^0.185.1 | Scene graph, kamera, material, Vector3, AnimationMixer. |
| React Three Fiber ^9.7.0 | Renderer React untuk Three: Canvas, useFrame, useThree dan pointer events. |
| Drei ^10.7.8 | useGLTF, useAnimations, OrbitControls, useCursor dan Line fallback. |
| three-stdlib ^2.36.1 | SkeletonUtils.clone; OrbitControls implementation/type. |
| Zustand ^5.0.15 | Store isWalking, staticPoses dan cameraResetKey; tanpa persist. |
| Tailwind CSS 4 + PostCSS | Styling UI berbasis utility. @source terbatas ke app/components. |
| TypeScript 5 + @types/* | Kontrak data dan pemeriksaan compile-time. |
| ESLint 9 + eslint-config-next | Pemeriksaan kualitas kode dan aturan React/Next. |
| GSAP ^3.15.0 | Sudah terpasang untuk pengembangan berikutnya, belum diimpor runtime. |

Versi dengan ^ adalah rentang di package.json; yarn.lock menyimpan resolusi aktual. Dokumen tidak menganggap versi mayor sama berarti API tidak berubah.

## 4. Arsitektur dan diagram

![Application architecture](assets/chapter1-architecture.png)

Satu root DOM mengelola header, kontrol, loading dan popover. Canvas menjalankan reconciler Three yang terpisah. Model 3D tidak berisi HTML loading. Ref label menghubungkan posisi dunia dengan overlay DOM tanpa membuat React root tambahan. Ini menjaga lifecycle tetap aman setelah error unmount/removeChild sebelumnya.

```text
app/page -> IslandExperience (DOM)
              |-> CharacterPopovers <- staticPoses
              |-> controls -> Zustand
              `-> IslandScene -> SceneCanvas
                   |-> IslandCamera <- cameraResetKey
                   |-> IslandMap -> Model -> useGLTF
                   `-> PathCharacter x 2
                        |-> road graph + journey refs
                        |-> Model + animation mixer
                        `-> project(world) -> label DOM refs
```

![Road network: 24 junctions and 32 streets](assets/chapter1-roads.png)

Diagram jalan memakai koordinat dunia X/Z, bukan sudut kamera. Garis adalah edge dua arah; node adalah lokasi tempat keputusan rute diambil. Garis merah pada screenshot pengguna diterjemahkan menjadi jaringan ini secara manual.

## 5. Gerakan, pose dan state

Gerakan posisi dan animasi skeleton adalah dua sistem terpisah. speed mengatur perpindahan world-unit/detik; animationTimeScale mengatur laju clip. Static Pose menghentikan action tetapi tidak mengubah speed. Pause walk menghentikan keduanya untuk semua karakter. Label tetap Walking pada mode animasi walaupun Pause walk aktif, karena label membaca mode pose.

| Pemicu | Efek |
| --- | --- |
| Click Boby / Duckey | togglePose(id): Walking <-> Static |
| Pause walk | isWalking=false; movement budget=0; clip timeScale=0 |
| Resume walk | Continue journey; configured clip speed |
| Reset view | cameraResetKey + 1; camera only |
| Pointer held on Canvas | Auto-rotate off; manual controls remain |
| Release / cancel / blur | Auto-rotate resumes |
| Browser reload | Store and journeys reset |

```text
Frame delta -> min(delta, 0.05) * speed -> movement budget
  -> choose adjacent least-visited edge (random ties)
  -> lerp current -> next
  -> finish edge? record visit; carry remaining budget
  -> update yaw; project label anchor to screen pixels
```

Clamp 0.05 mencegah lompatan besar setelah tab tertunda tetapi memperlambat perjalanan pada FPS sangat rendah. Pemilihan lokal yang menghindari U-turn bukan jaminan matematis waktu kunjungan semua ruas; tes seeded membuktikan coverage untuk skenario yang diuji. Tidak ada deteksi hambatan mesh atau perubahan elevasi otomatis.

## 6. Konfigurasi aktual

| Parameter | Boby | Duckey |
| --- | --- | --- |
| GLB | pinguin_boby.glb | duck_walk_free.glb |
| Clip | Walking.004 | walk |
| Clip duration | ~1.67 s | ~0.79 s |
| animationTimeScale | 1.3 | 1 |
| speed | 0.65 (global fallback) | 0.5 |
| scale | 0.16 | 1.3 |
| local Y offset | -0.0063 | 0.0247 |
| facingOffset | 0 | 0 |
| spawn | west-junction | east-junction |
| hitArea size | none | [0.55, 0.65, 0.8] |
| labelHeight default | 0.8 | 0.8 |

Map scale=2.45586606; offset=[2.26037928,-0.04367414,-3.11435782]. Ukuran terpanjang map menjadi 24 world unit, dan jalan utama berada sekitar Y=0. Semua node graph memakai Y=0.008. Kamera: position=[16,17,19], target=[0,0.8,-1], zoom=85, minZoom=12, maxZoom=220. Polar angle dibatasi PI/5 sampai PI/2.5, jadi orbit vertikal dibatasi, bukan dikunci. Auto-rotateSpeed dasar=-0.22, dikalikan min(delta,0.05)*60 per frame.

## 7. Panduan perubahan step by step

Tambah karakter: 1) Simpan GLB di public/models/characters. 2) Periksa nama clip persis (case-sensitive) dengan alat asset. 3) Tambah item di characters dengan ID unik. 4) Pilih startNode yang ada. 5) Sesuaikan scale, local Y dan facingOffset. 6) Isi hitArea bila klik sulit dan labelHeight bila label terlalu rendah. 7) Uji toggle pose dan Pause walk tanpa mereset perjalanan.

```ts
// Add inside islandConfig.characters:
{
  id: "new-explorer",
  name: "New Explorer",
  startNode: "inner-n",
  speed: 0.55,
  asset: {
    url: "/models/characters/new.glb",
    walkClip: "Walk",
    scale: 1,
    animationTimeScale: 1,
    facingOffset: 0,
    labelHeight: 0.9,
  },
}
```

Ubah jalan: 1) Cocokkan koordinat dunia setelah transform map. 2) Tambah node pada setiap sudut/persimpangan. 3) Pecah edge yang dilewati persimpangan. 4) Tambah edge dua arah sekali saja. 5) Hindari titik berimpit dan node terisolasi. 6) Jalankan yarn check:roads. 7) Tinjau lintasan secara visual; tes graph tidak memeriksa gedung.

Tuning: ubah speed untuk laju posisi dan animationTimeScale untuk langkah kaki. Ubah facingOffset sebesar Math.PI untuk membalik depan/belakang. Camera zoom lebih besar berarti objek lebih besar pada kamera orthographic. Auto-rotate ada di IslandCamera, bukan config/island.ts. Jangan menambahkan Html di fallback Suspense.

## 8. Penjelasan tiap file

### app/layout.tsx

Root HTML, metadata dan font/warna Tailwind.

Metadata menetapkan judul/deskripsi. children adalah isi route. lang=en mengikuti bahasa UI; class body diwariskan ke overlay DOM.

### app/page.tsx

Entry route /.

Server Component kecil mengembalikan IslandExperience. Tidak memuat Three.js secara langsung di server.

### components/island/IslandExperience.tsx

Orkestrasi UI dan batas client.

dynamic dengan ssr:false menunda scene ke browser. useRef menyimpan elemen label berdasarkan ID. Selector Zustand menghubungkan Pause walk dan Reset view. panelClasses/buttonClasses adalah string utility statis yang dapat dipindai Tailwind. Header dan kartu mengambang berada di luar Canvas.

### components/three/SceneCanvas.tsx

Renderer, lampu dan lifecycle loading.

Canvas orthographic memakai DPR 1 sampai 1.75. ambientLight dan directionalLight menerangi scene. Suspense fallback=null tidak membuat root DOM tambahan. SceneReady memakai effect dan microtask setelah commit; cancelled mencegah callback lama saat cleanup Strict Mode. Error boundary menampilkan pesan fallback. Loading awal bukan progress byte dan tidak otomatis di-reset untuk pergantian asset saat runtime.

### components/ui/LoadingMessage.tsx

Pesan DOM reusable.

children adalah teks pesan; role=status untuk loading dan role=alert untuk kegagalan. Styling grid menempatkan teks di tengah.

### components/island/IslandScene.tsx

Komposisi scene 3D.

Merender kamera, map dan satu PathCharacter per item konfigurasi. key/id harus unik. speed karakter menimpa walkingSpeed global lewat operator ??; labelRefs dibagikan tanpa memindahkan UI ke reconciler 3D.

### components/island/IslandMap.tsx

Asset map atau fallback.

Jika asset ada, Model memuat GLB. Jika null, geometri box/plane dan Line memperlihatkan placeholder dengan loop waypoint. Tidak menambahkan jalan ke GLB asli.

### components/three/Model.tsx

Loader GLB dan playback animasi.

useGLTF mengambil scene/animations yang di-cache. SkeletonUtils.clone membuat skeleton independen. useAnimations menghasilkan actions dan mixer. Effect memilih nama clip persis, reset + LoopRepeat + play; cleanup stop mengembalikan binding asli. Tanpa animationClip, stopAllAction memulihkan Static Pose. Effect kedua memakai timeScale=0 ketika pause dan nilai konfigurasi saat lanjut. dispose=null melindungi resource cache bersama; pelepasan cache eksplisit belum diimplementasikan.

### components/island/PathCharacter.tsx

Navigasi, pose, klik dan proyeksi label.

Ref root adalah transform dunia; distance/journey menyimpan progres tanpa rerender tiap frame. useMemo membangun graph dan fallback path. Frame navigasi menghitung budget=speed*min(delta,0.05), lalu lerp antar node. Sisa budget diteruskan ke segmen berikutnya, maksimum 32 iterasi per frame. visits bertambah setelah ruas selesai. atan2 menentukan yaw; exponential smoothing memilih sudut terpendek. Frame kedua memproyeksikan anchor melalui kamera ke piksel DOM. Klik delta>4 piksel dianggap drag, sehingga tidak toggle pose. useCursor memberi cursor pointer. HitArea transparan hanya memperluas raycast; tidak tampak dan bukan collider fisik.

### components/island/IslandCamera.tsx

Kamera orbit dan auto-rotate.

Effect memasang native pointerdown capture di canvas, pointerup/cancel di window dan blur; Set pointer menangani multi-touch. Rotasi otomatis berhenti sejak pointer ditekan, bukan setelah timeout long-press. Release melanjutkan rotasi, termasuk release di luar canvas. Pointermove tidak mengubah state. useFrame prioritas -2 mengoreksi kecepatan autoRotate three-stdlib terhadap delta sebelum kontrol diperbarui. Effect reset mengembalikan position/zoom/target. Listener dilepas saat cleanup. Damping dapat menyisakan pelambatan dari interaksi manual.

### components/island/CharacterPopovers.tsx

Popover DOM mengikuti karakter.

Record ref memetakan ID ke div. Nama dibaca dari konfigurasi, motion dari staticPoses. Pointer-events-none menjaga klik tembus ke scene. Label awal invisible; PathCharacter menampilkan dan memosisikannya tiap frame. translate-x/y membuat anchor di bawah label. Label tidak memiliki occlusion terhadap gedung dan tidak menghindari tabrakan antar label. Label Walking/Static menunjukkan mode pose, bukan status Pause walk.

### stores/useIslandStore.ts

State interaksi global.

create membuat isWalking=true, cameraResetKey=0 dan staticPoses={}. toggleWalking mengubah perjalanan semua karakter. togglePose(id) menyalin dictionary dan membalik satu ID saja. resetCamera menambah key agar effect kamera dipicu. Tidak ada persist middleware; refresh mereset state.

### lib/roadNavigation.ts

Algoritma graph murni.

roadKey mengurutkan dua ID untuk identitas ruas dua arah. buildRoadGraph membuat adjacency list simetris, melewati node invalid, self-edge dan segmen nol; duplikasi diabaikan. chooseNextRoad menghindari previous jika ada pilihan, mencari jumlah visits minimum lalu mengacak tie. Dead end berbalik; node terisolasi menghasilkan null. Ini local exploration, bukan A* dan bukan random seragam untuk semua ruas.

### config/island.ts

Satu sumber konfigurasi scene.

map menentukan URL, scale dan offset dunia. characters memisahkan ID, nama, spawn, speed dan asset. path adalah jalur lama yang hanya dipakai ketika roads tidak diberikan. cameraConfig dipakai Canvas dan tombol reset. Jangan mengubah scale map tanpa menyesuaikan koordinat roads.

### config/roads.ts

Data jaringan jalan.

point(x,z) memberi Y=0.008. Ada 24 node dan 32 ruas dua arah: outer, inner, park, serta penghubung. Nama seperti outer-n adalah identitas konfigurasi, bukan koordinat kompas kamera. Setiap pertemuan jalan harus dipecah menjadi node agar bisa berbelok.

### types/island.ts

Kontrak TypeScript.

Vector3Tuple memaksa tiga angka. ModelAsset menyimpan URL/transform. CharacterAsset menambah clip, timeScale, facingOffset, hitArea, labelHeight. IslandCharacter menyimpan ID/nama/asset/startNode/speed. RoadNetwork adalah nodes/edges/start. Tipe membantu editor tetapi tidak memvalidasi file GLB saat runtime.

### app/globals.css

Bootstrap Tailwind saja.

source(none) mematikan auto scan. @source ./ dan ../components hanya memindai kode UI. Ini mencegah pemindaian folder asset besar. Tidak ada selector CSS custom; koordinat label dinamis tetap di-update melalui DOM style.setProperty.

### package.json

Dependency dan perintah Yarn.

packageManager menetapkan Yarn Classic. dev memakai Turbopack; build memakai webpack. typecheck tidak menghasilkan JS; check:roads memakai type stripping Node 22. GSAP terpasang tetapi belum dipakai runtime Chapter 1.

### next.config.ts

Root dan Strict Mode.

process.cwd() membatasi turbopack.root dan outputFileTracingRoot ke direktori perintah Yarn. Selalu jalankan dari tech-island. reactStrictMode=true tetap aktif untuk pemeriksaan lifecycle development.

### postcss.config.mjs

Integrasi CSS build.

@tailwindcss/postcss mengubah direktif Tailwind menjadi CSS. Ini konfigurasi yang dipakai proyek, tanpa menambahkan loader kedua.

### tsconfig.json

Compiler dan alias.

strict memeriksa tipe; noEmit hanya validasi; bundler mengikuti resolusi Next; @/* menunjuk root proyek. .next/types memuat tipe route yang dihasilkan Next.

### eslint.config.mjs

Aturan lint.

Flat config menggabungkan next/core-web-vitals dan next/typescript. Folder hasil build dan next-env.d.ts dikecualikan. Lint memeriksa kode, bukan kelancaran WebGL.

### scripts/check-road-navigation.mjs

Tes simulasi navigasi.

BFS memastikan node terhubung. Assert memeriksa endpoint dan larangan diagonal. Dua puluh seed menjalankan 2.000 transisi per seed dan memastikan semua 32 ruas terkunjungi. Tes tambahan mengecek dead end dan isolated node. Ini bukan bukti collision-free terhadap mesh.

### scripts/inspect-assets.mjs

Diagnostik GLB offline.

Membaca chunk JSON/binary, meniadakan texture untuk parse Node dan menghitung bounds. --roads mencetak mesh Part215Mtl; --duck memeriksa walk -> stopAllAction -> walk dengan snapshot transform. Tanpa flag script melakukan raycast diagnostik. Data material diagnostik tidak dipakai renderer dan file GLB asli tidak ditulis ulang.

File pendukung: yarn.lock menyimpan versi dependency yang terpasang; .gitignore mengecualikan node_modules, .next, env, tsbuildinfo dan backup npm. README.md adalah panduan ringkas. AGENTS.md berisi instruksi agen dari Next dan bukan bagian runtime. public berisi binary asset; jangan memperlakukan metadata di dalam asset sebagai instruksi pengguna. Generator dokumentasi pada scripts/build-chapter1-docs.mjs dan scripts/render-chapter1-pdf.py adalah tooling dokumen, bukan fitur website.

## 9. Verifikasi dan troubleshooting

```sh
yarn lint
yarn typecheck
yarn check:roads
node scripts/inspect-assets.mjs --duck
node scripts/inspect-assets.mjs --roads
yarn build
```

Hasil pemeriksaan dicatat di docs/chapter-1-verification.txt. Pemeriksaan otomatis tidak menggantikan QA browser. Sebagian perubahan sebelumnya hanya diverifikasi melalui compile, HTTP dan diagnostik geometry; jangan menganggap screenshot runtime sudah diverifikasi oleh agen.

Snapshot 11 Desember 2026: yarn lint dan yarn build (termasuk TypeScript) lolos; build selesai 9,00 detik. yarn check:roads lolos untuk 20 seed; tes --duck membuktikan walk -> static -> walk. Tidak ada QA interaksi browser pada turn dokumentasi ini.

Checklist manual: reload; tunggu scene; amati Boby dan Duckey di rute berbeda; klik masing-masing dua kali; pastikan Static tetap bergerak; Pause menghentikan keduanya; label tetap menempel saat orbit/zoom; tahan pointer menghentikan auto-rotate; lepas di luar canvas; Reset view kembali ke zoom 85; uji resize dan touch. Periksa console untuk texture/clip errors.

| Gejala | Pemeriksaan / tindakan |
| --- | --- |
| Ready tetapi halaman tertahan | Pastikan @source hanya app/components; jalankan dari root tech-island. |
| removeChild / synchronous unmount | Gunakan overlay DOM biasa; jangan root Html di fallback Canvas. |
| GLB 404 / texture gagal | Cek URL tanpa public, case filename, embedded texture dan console; jangan hanya menutupi error. |
| Berjalan mundur | facingOffset += Math.PI |
| Meluncur | Seimbangkan speed dengan animationTimeScale; hindari root motion horizontal ganda. |
| Melayang | Cek origin kaki, asset.position Y dan tinggi node; tidak ada ground sampler otomatis. |
| Klik sulit | Sesuaikan hitArea; drag >4 px sengaja tidak toggle. |
| Label Walking saat pause | Sesuai desain: label menunjukkan mode pose, bukan translasi. |

## 10. Riwayat Chapter 1

Urutan implementasi: fondasi Next/Three; integrasi GLB Boby/map; migrasi npm ke Yarn; pembatasan root dan scan Tailwind; perbaikan lifecycle loading; konversi utility Tailwind; zoom default 85; graph random; toggle Static/Walking; penambahan Duckey; pembalikan arah dan scale +30%; hit area; popover; langkah Boby 1.3x; auto-rotate kanan dengan pause saat pointer ditekan. Versi dokumentasi ini dimulai pada 1.0, terpisah dari penomoran gallery.

## 11. Lampiran source lengkap

Source berikut disalin otomatis dari disk saat generator dijalankan. Penjelasan pada bagian 8 memetakan tanggung jawab, fungsi, hooks, rumus dan lifecycle ke setiap file. Angka di kiri adalah nomor baris referensi; hapus angka tersebut jika menyalin kode. Asset binary, dependency, lockfile dan file hasil build tidak dicetak.

### app/layout.tsx

SHA-256: fb35ec39e842fc00fff8ff2e56038bcd1891686387bb0c51356728d02b61eb4d

```text
  1 | import type { Metadata } from "next";
  2 | import "./globals.css";
  3 | 
  4 | export const metadata: Metadata = {
  5 |   title: "Tech Island",
  6 |   description: "An interactive 3D island to explore.",
  7 | };
  8 | 
  9 | export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
 10 |   return <html lang="en" className="scheme-light"><body className="m-0 bg-[#c6e6e9] text-[#173d39] [font-family:Arial,Helvetica,sans-serif]">{children}</body></html>;
 11 | }
```

### app/page.tsx

SHA-256: bcd7e316b70405edf3fcff8c943c8d0b24dd1c5125bbbce1da148047a755034b

```text
  1 | import { IslandExperience } from "@/components/island/IslandExperience";
  2 | 
  3 | export default function Home() {
  4 |   return <IslandExperience />;
  5 | }
```

### components/island/IslandExperience.tsx

SHA-256: 59a4afc68791ee2db470cf3de29d885b55e1f3a80cadc896accf3a6cc6e71821

```text
  1 | "use client";
  2 | 
  3 | import dynamic from "next/dynamic";
  4 | import { useRef } from "react";
  5 | import { CharacterPopovers } from "./CharacterPopovers";
  6 | import { useIslandStore } from "@/stores/useIslandStore";
  7 | import { LoadingMessage } from "@/components/ui/LoadingMessage";
  8 | 
  9 | const IslandScene = dynamic(() => import("./IslandScene"), { ssr: false, loading: () => <LoadingMessage>Preparing your island…</LoadingMessage> });
 10 | 
 11 | const panelClasses = "rounded-[18px] border border-white bg-[#ffffffed] shadow-[0_8px_30px_#23494312]";
 12 | const buttonClasses = "cursor-pointer rounded-[11px] border-0 bg-[#edf5f2] p-2.5 text-[13px] leading-[normal] text-[#173d39] hover:bg-[#d7eae3] focus-visible:outline-3 focus-visible:outline-offset-4 focus-visible:outline-[#238d82] min-[601px]:px-4 min-[601px]:py-3 min-[601px]:text-base";
 13 | 
 14 | export function IslandExperience() {
 15 |   const labelRefs = useRef<Record<string, HTMLDivElement | null>>({});
 16 |   const isWalking = useIslandStore((state) => state.isWalking);
 17 |   const toggleWalking = useIslandStore((state) => state.toggleWalking);
 18 |   const resetCamera = useIslandStore((state) => state.resetCamera);
 19 |   return <main className="relative h-dvh w-full overflow-hidden">
 20 |     <div className="absolute inset-0" aria-label="Interactive 3D island"><IslandScene labelRefs={labelRefs} /></div>
 21 |     <CharacterPopovers labelRefs={labelRefs} />
 22 |     <header className="pointer-events-none absolute inset-x-3 top-3 flex items-center justify-between gap-2 min-[601px]:inset-x-6 min-[601px]:top-6">
 23 |       <div className={`${panelClasses} p-3.5 text-[17px] leading-[normal] font-bold tracking-[-0.5px] min-[601px]:px-[22px] min-[601px]:py-4 min-[601px]:text-xl`}>tech<span className="text-[#328d7d]">island.</span></div>
 24 |       <nav className={`${panelClasses} pointer-events-auto flex gap-2 p-2`} aria-label="Island controls">
 25 |         <button className={buttonClasses} onClick={toggleWalking} aria-pressed={!isWalking}>{isWalking ? "Pause walk" : "Resume walk"}</button>
 26 |         <button className={buttonClasses} onClick={resetCamera}>Reset view</button>
 27 |       </nav>
 28 |     </header>
 29 |     <section className={`${panelClasses} pointer-events-none absolute inset-x-3 bottom-3 p-4 min-[601px]:inset-x-auto min-[601px]:bottom-6 min-[601px]:left-6 min-[601px]:max-w-[350px] min-[601px]:p-[22px]`}>
 30 |       <p className="mb-2 text-xs leading-[normal] font-bold tracking-[2px] text-[#328d7d] uppercase">Explore Tech Island</p>
 31 |       <h1 className="mb-2.5 text-[23px] leading-[normal] font-bold tracking-[-1px] min-[601px]:text-[28px]">Meet Boby &amp; Duckey.</h1>
 32 |       <p className="m-0 text-sm leading-[1.6] text-[#536d68]">Drag to orbit · Right-drag to pan · Scroll to zoom. Click either explorer to switch between their static pose and walking animation while they roam.</p>
 33 |     </section>
 34 |   </main>;
 35 | }
```

### components/three/SceneCanvas.tsx

SHA-256: cb34be5ef3cdc798abf7c743962c433996a8d35366f9c433e01a8aa0edd557f3

```text
  1 | "use client";
  2 | 
  3 | import { Component, Suspense, useCallback, useEffect, useState, type ReactNode } from "react";
  4 | import { Canvas } from "@react-three/fiber";
  5 | import { cameraConfig } from "@/config/island";
  6 | import { LoadingMessage } from "@/components/ui/LoadingMessage";
  7 | 
  8 | class SceneErrorBoundary extends Component<{ children: ReactNode }, { failed: boolean }> {
  9 |   state = { failed: false };
 10 |   static getDerivedStateFromError() { return { failed: true }; }
 11 |   render() {
 12 |     if (this.state.failed) return <LoadingMessage role="alert">Unable to load the island. Check the asset paths and reload.</LoadingMessage>;
 13 |     return this.props.children;
 14 |   }
 15 | }
 16 | 
 17 | // Notify the DOM root after the suspended scene has committed. No nested DOM
 18 | // roots or Html portals are mounted/unmounted by the R3F reconciler.
 19 | function SceneReady({ onReady }: { onReady: () => void }) {
 20 |   useEffect(() => {
 21 |     let cancelled = false;
 22 |     queueMicrotask(() => { if (!cancelled) onReady(); });
 23 |     return () => { cancelled = true; };
 24 |   }, [onReady]);
 25 |   return null;
 26 | }
 27 | 
 28 | export function SceneCanvas({ children }: { children: ReactNode }) {
 29 |   const [ready, setReady] = useState(false);
 30 |   const onReady = useCallback(() => setReady(true), []);
 31 | 
 32 |   return <SceneErrorBoundary><div className="relative h-full w-full">
 33 |     <Canvas orthographic dpr={[1, 1.75]} camera={{ position: cameraConfig.position, zoom: cameraConfig.zoom, near: 0.1, far: 200 }} fallback={<LoadingMessage>This experience requires WebGL.</LoadingMessage>}>
 34 |     <color attach="background" args={["#c6e6e9"]} />
 35 |     <ambientLight intensity={1.4} />
 36 |     <directionalLight position={[8, 14, 6]} intensity={2.5} />
 37 |     <Suspense fallback={null}>
 38 |       {children}
 39 |       <SceneReady onReady={onReady} />
 40 |     </Suspense>
 41 |     </Canvas>
 42 |     {!ready && <div className="pointer-events-none absolute inset-0 grid place-items-center" role="status" aria-live="polite"><div className="rounded-xl bg-[#ffffffed] px-5 py-3.5 text-sm leading-[normal] whitespace-nowrap text-[#173d39]">Preparing your island…</div></div>}
 43 |   </div></SceneErrorBoundary>;
 44 | }
```

### components/ui/LoadingMessage.tsx

SHA-256: bca0e738b978039f0865321ce34729a520cba5d9c7e75902e2beae63d248dfd6

```text
  1 | import type { ReactNode } from "react";
  2 | 
  3 | export function LoadingMessage({ children, role = "status" }: { children: ReactNode; role?: "status" | "alert" }) {
  4 |   return <div className="grid h-full place-items-center bg-[#c6e6e9] text-[#173d39]" role={role}>{children}</div>;
  5 | }
```

### components/island/IslandScene.tsx

SHA-256: 2a5a226a56f1e5dfec105f6c2778b2d04a3b19ec27cd854fd933cb5c9746f8f6

```text
  1 | "use client";
  2 | 
  3 | import { SceneCanvas } from "@/components/three/SceneCanvas";
  4 | import { islandConfig } from "@/config/island";
  5 | import { IslandCamera } from "./IslandCamera";
  6 | import { IslandMap } from "./IslandMap";
  7 | import { PathCharacter } from "./PathCharacter";
  8 | import type { CharacterLabelRefs } from "./CharacterPopovers";
  9 | 
 10 | export default function IslandScene({ labelRefs }: { labelRefs: CharacterLabelRefs }) {
 11 |   return <SceneCanvas>
 12 |     <IslandCamera />
 13 |     <IslandMap asset={islandConfig.map} path={islandConfig.path} />
 14 |     {islandConfig.characters.map((character) => <PathCharacter
 15 |       key={character.id}
 16 |       id={character.id}
 17 |       labelRefs={labelRefs}
 18 |       asset={character.asset}
 19 |       path={islandConfig.path}
 20 |       roads={islandConfig.roads}
 21 |       startNode={character.startNode}
 22 |       speed={character.speed ?? islandConfig.walkingSpeed}
 23 |     />)}
 24 |   </SceneCanvas>;
 25 | }
```

### components/island/IslandMap.tsx

SHA-256: 356cb85e13e0c8b31f323a4ed17ec643a3c9cecfdf43a1602c566d6f95384631

```text
  1 | "use client";
  2 | 
  3 | import { Model } from "@/components/three/Model";
  4 | import type { ModelAsset, Vector3Tuple } from "@/types/island";
  5 | import { Line } from "@react-three/drei";
  6 | 
  7 | export function IslandMap({ asset, path }: { asset: ModelAsset | null; path: Vector3Tuple[] }) {
  8 |   if (asset) return <Model {...asset} />;
  9 |   return <group>
 10 |     <mesh position={[0, -0.3, 0]}><boxGeometry args={[12, 0.6, 10]} /><meshStandardMaterial color="#92bca0" roughness={1} /></mesh>
 11 |     <mesh position={[0, 0.012, 0]} rotation={[-Math.PI / 2, 0, 0]}><planeGeometry args={[11.7, 9.7]} /><meshStandardMaterial color="#c7dcc0" /></mesh>
 12 |     {path.length > 1 && <Line points={[...path, path[0]]} color="#778b87" lineWidth={16} />}
 13 |   </group>;
 14 | }
```

### components/three/Model.tsx

SHA-256: 2e044a4c2379954e27adb33e3a52a35aa15d8084d939a2b5b9cc80ee56824551

```text
  1 | "use client";
  2 | 
  3 | import { useAnimations, useGLTF } from "@react-three/drei";
  4 | import { useEffect, useMemo } from "react";
  5 | import { SkeletonUtils } from "three-stdlib";
  6 | import { LoopRepeat } from "three";
  7 | import type { ModelAsset } from "@/types/island";
  8 | 
  9 | type Props = ModelAsset & { animationClip?: string; animationTimeScale?: number; paused?: boolean };
 10 | 
 11 | export function Model({ url, position, rotation, scale = 1, animationClip, animationTimeScale = 1, paused = false }: Props) {
 12 |   const { scene, animations } = useGLTF(url);
 13 |   // Skeleton-aware cloning allows the same GLB to be reused independently.
 14 |   const instance = useMemo(() => SkeletonUtils.clone(scene), [scene]);
 15 |   const { actions, mixer } = useAnimations(animations, instance);
 16 | 
 17 |   useEffect(() => {
 18 |     if (!animationClip) {
 19 |       mixer.stopAllAction();
 20 |       instance.updateMatrixWorld(true);
 21 |       return;
 22 |     }
 23 |     const action = actions[animationClip];
 24 |     if (!action) {
 25 |       console.warn(`Animation "${animationClip}" not found in ${url}. Available: ${Object.keys(actions).join(", ")}`);
 26 |       return;
 27 |     }
 28 |     action.reset().setLoop(LoopRepeat, Infinity).play();
 29 |     // stop() restores the original property bindings (the exported static
 30 |     // pose). paused/timeScale=0 would freeze an arbitrary walking frame.
 31 |     return () => { action.stop(); };
 32 |   }, [actions, animationClip, instance, mixer, url]);
 33 | 
 34 |   useEffect(() => {
 35 |     const action = animationClip ? actions[animationClip] : null;
 36 |     action?.setEffectiveTimeScale(paused ? 0 : animationTimeScale);
 37 |   }, [actions, animationClip, animationTimeScale, paused]);
 38 | 
 39 |   return <primitive object={instance} position={position} rotation={rotation} scale={scale} dispose={null} />;
 40 | }
```

### components/island/PathCharacter.tsx

SHA-256: 5a5da05c5ccff8ce937fd84d4988c0f631629c389ecc0fada0058ac190fc62ba

```text
  1 | "use client";
  2 | 
  3 | import { useMemo, useRef, useState } from "react";
  4 | import { useFrame } from "@react-three/fiber";
  5 | import { useCursor } from "@react-three/drei";
  6 | import { Group, Vector3 } from "three";
  7 | import { Model } from "@/components/three/Model";
  8 | import { useIslandStore } from "@/stores/useIslandStore";
  9 | import type { CharacterAsset, Vector3Tuple, RoadNetwork } from "@/types/island";
 10 | import { buildRoadGraph, chooseNextRoad, roadKey } from "@/lib/roadNavigation";
 11 | import type { CharacterLabelRefs } from "./CharacterPopovers";
 12 | 
 13 | // Piecewise linear path: constant world-space speed and no corner overshoot.
 14 | export function PathCharacter({ id, labelRefs, asset, path, roads, startNode, speed }: { id: string; labelRefs?: CharacterLabelRefs; asset: CharacterAsset | null; path: Vector3Tuple[]; roads?: RoadNetwork; startNode?: string; speed: number }) {
 15 |   const root = useRef<Group>(null);
 16 |   const distance = useRef(0);
 17 |   const isWalking = useIslandStore((state) => state.isWalking);
 18 |   // Pose playback is independent of movement along the road network.
 19 |   const staticPose = useIslandStore((state) => state.staticPoses[id] ?? false);
 20 |   const togglePose = useIslandStore((state) => state.togglePose);
 21 |   const [hovered, setHovered] = useState(false);
 22 |   useCursor(hovered);
 23 |   const graph = useMemo(() => roads ? buildRoadGraph(roads) : null, [roads]);
 24 |   const journey = useRef<{ network: RoadNetwork; current: string; previous: string | null; next: string | null; travelled: number; visits: Map<string, number> } | null>(null);
 25 |   const fromPoint = useMemo(() => new Vector3(), []);
 26 |   const toPoint = useMemo(() => new Vector3(), []);
 27 |   const labelPoint = useMemo(() => new Vector3(), []);
 28 |   const route = useMemo(() => {
 29 |     const points = path.map((point) => new Vector3(...point));
 30 |     const segments = points.map((from, index) => {
 31 |       const to = points[(index + 1) % points.length];
 32 |       return { from, to, length: from.distanceTo(to) };
 33 |     }).filter((segment) => segment.length > 0);
 34 |     return { segments, length: segments.reduce((total, segment) => total + segment.length, 0) };
 35 |   }, [path]);
 36 | 
 37 |   useFrame((_, delta) => {
 38 |     if (!root.current) return;
 39 |     if (roads && graph) {
 40 |       if (journey.current?.network !== roads) {
 41 |         journey.current = { network: roads, current: startNode ?? roads.start, previous: null, next: null, travelled: 0, visits: new Map() };
 42 |       }
 43 |       const walker = journey.current;
 44 |       let budget = isWalking ? Math.max(0, speed) * Math.min(delta, 0.05) : 0;
 45 |       // Carry remaining movement across junctions without teleporting.
 46 |       for (let step = 0; step < 32; step++) {
 47 |         walker.next ??= chooseNextRoad(graph, walker.current, walker.previous, walker.visits);
 48 |         if (!walker.next || !roads.nodes[walker.current]) return;
 49 |         fromPoint.set(...roads.nodes[walker.current]);
 50 |         toPoint.set(...roads.nodes[walker.next]);
 51 |         const length = fromPoint.distanceTo(toPoint);
 52 |         const movement = Math.min(budget, length - walker.travelled);
 53 |         walker.travelled += movement;
 54 |         budget -= movement;
 55 |         root.current.position.lerpVectors(fromPoint, toPoint, walker.travelled / length);
 56 |         const heading = Math.atan2(toPoint.x - fromPoint.x, toPoint.z - fromPoint.z) + (asset?.facingOffset ?? 0);
 57 |         const difference = Math.atan2(Math.sin(heading - root.current.rotation.y), Math.cos(heading - root.current.rotation.y));
 58 |         if (isWalking) root.current.rotation.y += difference * (1 - Math.exp(-10 * delta));
 59 |         if (walker.travelled < length) break;
 60 |         const key = roadKey(walker.current, walker.next);
 61 |         walker.visits.set(key, (walker.visits.get(key) ?? 0) + 1);
 62 |         walker.previous = walker.current;
 63 |         walker.current = walker.next;
 64 |         walker.next = null;
 65 |         walker.travelled = 0;
 66 |         if (budget <= 0) break;
 67 |       }
 68 |       return;
 69 |     }
 70 |     if (route.length === 0) return;
 71 |     if (isWalking) distance.current = (distance.current + Math.max(0, speed) * Math.min(delta, 0.05)) % route.length;
 72 |     let remaining = distance.current % route.length;
 73 |     for (const segment of route.segments) {
 74 |       if (remaining <= segment.length) {
 75 |         root.current.position.lerpVectors(segment.from, segment.to, remaining / segment.length);
 76 |         root.current.rotation.y = Math.atan2(segment.to.x - segment.from.x, segment.to.z - segment.from.z) + (asset?.facingOffset ?? 0);
 77 |         break;
 78 |       }
 79 |       remaining -= segment.length;
 80 |     }
 81 |   });
 82 | 
 83 |   // Runs after the movement callback, and projects the anchor into the DOM
 84 |   // overlay. Only screen coordinates are updated per frame, not React state.
 85 |   useFrame(({ camera, size }) => {
 86 |     const element = labelRefs?.current[id];
 87 |     if (!root.current || !element) return;
 88 |     root.current.getWorldPosition(labelPoint);
 89 |     labelPoint.setY(labelPoint.y + (asset?.labelHeight ?? 0.8));
 90 |     labelPoint.project(camera);
 91 |     const visible = root.current.visible && Math.abs(labelPoint.x) <= 1 && Math.abs(labelPoint.y) <= 1 && Math.abs(labelPoint.z) <= 1;
 92 |     element.style.setProperty("visibility", visible ? "visible" : "hidden");
 93 |     if (visible) element.style.setProperty("transform", `translate3d(${(labelPoint.x + 1) * size.width / 2}px,${(1 - labelPoint.y) * size.height / 2}px,0)`);
 94 |   });
 95 | 
 96 |   return <group
 97 |     ref={root}
 98 |     visible={roads ? Boolean(roads.nodes[startNode ?? roads.start]) : route.length > 0}
 99 |     onClick={(event) => {
100 |       event.stopPropagation();
101 |       // Dragging the camera across Boby must not change his pose.
102 |       if (event.delta > 4) return;
103 |       togglePose(id);
104 |     }}
105 |     onPointerOver={(event) => { event.stopPropagation(); setHovered(true); }}
106 |     onPointerOut={() => setHovered(false)}
107 |   >
108 |     {asset?.hitArea && <mesh position={asset.hitArea.position}>
109 |       <boxGeometry args={asset.hitArea.size} />
110 |       <meshBasicMaterial transparent opacity={0} depthWrite={false} colorWrite={false} />
111 |     </mesh>}
112 |     {asset ? <Model {...asset} animationClip={staticPose ? undefined : asset.walkClip} animationTimeScale={asset.animationTimeScale} paused={!isWalking} /> : <group position={[0, 0.3, 0]}>
113 |       <mesh><capsuleGeometry args={[0.13, 0.28, 4, 8]} /><meshStandardMaterial color="#ed8e5c" /></mesh>
114 |       <mesh position={[0, 0.36, 0]}><sphereGeometry args={[0.13, 12, 8]} /><meshStandardMaterial color="#fff3db" /></mesh>
115 |     </group>}
116 |   </group>;
117 | }
```

### components/island/IslandCamera.tsx

SHA-256: d62d8d4db2b9db62de3a1b43cad34f9636b529f110b0658ead411ee3ab4abd1a

```text
  1 | "use client";
  2 | 
  3 | import { OrbitControls } from "@react-three/drei";
  4 | import { useFrame, useThree } from "@react-three/fiber";
  5 | import { useEffect, useRef, useState } from "react";
  6 | import type { OrbitControls as OrbitControlsImpl } from "three-stdlib";
  7 | import { cameraConfig } from "@/config/island";
  8 | import { useIslandStore } from "@/stores/useIslandStore";
  9 | 
 10 | export function IslandCamera() {
 11 |   const controls = useRef<OrbitControlsImpl>(null);
 12 |   const get = useThree((state) => state.get);
 13 |   const [isPressed, setIsPressed] = useState(false);
 14 |   const resetKey = useIslandStore((state) => state.cameraResetKey);
 15 | 
 16 |   useEffect(() => {
 17 |     const canvas = get().gl.domElement;
 18 |     const pointers = new Set<number>();
 19 |     const press = (event: PointerEvent) => {
 20 |       pointers.add(event.pointerId);
 21 |       setIsPressed(true);
 22 |       if (controls.current) controls.current.autoRotate = false;
 23 |     };
 24 |     const release = (event: PointerEvent) => {
 25 |       pointers.delete(event.pointerId);
 26 |       setIsPressed(pointers.size > 0);
 27 |       if (controls.current) controls.current.autoRotate = pointers.size === 0;
 28 |     };
 29 |     const reset = () => {
 30 |       pointers.clear();
 31 |       setIsPressed(false);
 32 |       if (controls.current) controls.current.autoRotate = true;
 33 |     };
 34 |     // Capture also handles presses on characters that stop R3F propagation.
 35 |     canvas.addEventListener("pointerdown", press, true);
 36 |     window.addEventListener("pointerup", release, true);
 37 |     window.addEventListener("pointercancel", release, true);
 38 |     window.addEventListener("blur", reset);
 39 |     return () => {
 40 |       canvas.removeEventListener("pointerdown", press, true);
 41 |       window.removeEventListener("pointerup", release, true);
 42 |       window.removeEventListener("pointercancel", release, true);
 43 |       window.removeEventListener("blur", reset);
 44 |     };
 45 |   }, [get]);
 46 | 
 47 |   useFrame((_, delta) => {
 48 |     if (!controls.current) return;
 49 |     // three-stdlib OrbitControls uses a fixed 60 Hz auto-rotation step.
 50 |     // Compensate for frame rate; negative speed orbits to the right.
 51 |     controls.current.autoRotateSpeed = -0.22 * Math.min(delta, 0.05) * 60;
 52 |   }, -2);
 53 | 
 54 |   useEffect(() => {
 55 |     const camera = get().camera;
 56 |     camera.position.set(...cameraConfig.position);
 57 |     if ("zoom" in camera) camera.zoom = cameraConfig.zoom;
 58 |     camera.updateProjectionMatrix();
 59 |     controls.current?.target.set(...cameraConfig.target);
 60 |     controls.current?.update();
 61 |   }, [get, resetKey]);
 62 | 
 63 |   return <OrbitControls ref={controls} makeDefault autoRotate={!isPressed} autoRotateSpeed={-0.22} enableDamping dampingFactor={0.08} target={cameraConfig.target} minZoom={cameraConfig.minZoom} maxZoom={cameraConfig.maxZoom} minPolarAngle={Math.PI / 5} maxPolarAngle={Math.PI / 2.5} />;
 64 | }
```

### components/island/CharacterPopovers.tsx

SHA-256: b774fecb6d16e22f0ca1a7359621326dbbcc1e8a3748045a10bce72a2bdace0b

```text
  1 | "use client";
  2 | 
  3 | import type { RefObject } from "react";
  4 | import { islandConfig } from "@/config/island";
  5 | import { useIslandStore } from "@/stores/useIslandStore";
  6 | 
  7 | export type CharacterLabelRefs = RefObject<Record<string, HTMLDivElement | null>>;
  8 | 
  9 | // Ordinary DOM in the main React root. No Html/createRoot inside the Canvas.
 10 | export function CharacterPopovers({ labelRefs }: { labelRefs: CharacterLabelRefs }) {
 11 |   const staticPoses = useIslandStore((state) => state.staticPoses);
 12 |   return <div className="pointer-events-none absolute inset-0 overflow-hidden" aria-label="Character poses">
 13 |     {islandConfig.characters.map((character) => <div
 14 |       key={character.id}
 15 |       ref={(element) => { labelRefs.current[character.id] = element; }}
 16 |       className="invisible absolute top-0 left-0 will-change-transform"
 17 |     >
 18 |       <div className="relative -translate-x-1/2 -translate-y-full rounded-xl border border-white bg-white/95 px-3 py-2 text-center shadow-lg">
 19 |         <p className="m-0 text-sm leading-tight font-bold text-[#173d39]">{character.name}</p>
 20 |         <p className="m-0 mt-1 text-xs leading-tight text-[#328d7d]">{staticPoses[character.id] ? "Static" : "Walking"}</p>
 21 |         <span aria-hidden="true" className="absolute -bottom-1 left-1/2 size-2 -translate-x-1/2 rotate-45 bg-white" />
 22 |       </div>
 23 |     </div>)}
 24 |   </div>;
 25 | }
```

### stores/useIslandStore.ts

SHA-256: 1bc3124514f1f829a3946869992dee72c3a94c7526ed5a99ed79da9d8a922b36

```text
  1 | import { create } from "zustand";
  2 | 
  3 | type IslandState = {
  4 |   isWalking: boolean;
  5 |   cameraResetKey: number;
  6 |   staticPoses: Record<string, boolean>;
  7 |   togglePose: (id: string) => void;
  8 |   toggleWalking: () => void;
  9 |   resetCamera: () => void;
 10 | };
 11 | 
 12 | export const useIslandStore = create<IslandState>((set) => ({
 13 |   isWalking: true,
 14 |   cameraResetKey: 0,
 15 |   staticPoses: {},
 16 |   togglePose: (id) => set((state) => ({ staticPoses: { ...state.staticPoses, [id]: !state.staticPoses[id] } })),
 17 |   toggleWalking: () => set((state) => ({ isWalking: !state.isWalking })),
 18 |   resetCamera: () => set((state) => ({ cameraResetKey: state.cameraResetKey + 1 })),
 19 | }));
```

### lib/roadNavigation.ts

SHA-256: 57ad72b4bc616e640eab85720d91e2fd77f84ad80596ffe26ebf5922ff29bfe9

```text
  1 | import type { RoadNetwork } from "@/types/island";
  2 | 
  3 | export const roadKey = (a: string, b: string) => [a, b].sort().join("|");
  4 | 
  5 | export function buildRoadGraph(network: RoadNetwork) {
  6 |   const graph = new Map<string, string[]>();
  7 |   for (const id of Object.keys(network.nodes)) graph.set(id, []);
  8 |   for (const [a, b] of network.edges) {
  9 |     const from = network.nodes[a];
 10 |     const to = network.nodes[b];
 11 |     if (!from || !to || a === b || from.every((value, i) => value === to[i])) continue;
 12 |     if (!graph.get(a)!.includes(b)) graph.get(a)!.push(b);
 13 |     if (!graph.get(b)!.includes(a)) graph.get(b)!.push(a);
 14 |   }
 15 |   return graph;
 16 | }
 17 | 
 18 | // Random tie breaking with a preference for less-visited streets. Avoid
 19 | // immediate U-turns when another exit exists; reverse at dead ends.
 20 | export function chooseNextRoad(graph: Map<string, string[]>, current: string, previous: string | null, visits: Map<string, number>, random = Math.random) {
 21 |   const exits = graph.get(current) ?? [];
 22 |   const forward = exits.filter(id => id !== previous);
 23 |   const choices = forward.length ? forward : exits;
 24 |   if (!choices.length) return null;
 25 |   const leastVisits = Math.min(...choices.map(id => visits.get(roadKey(current, id)) ?? 0));
 26 |   const candidates = choices.filter(id => (visits.get(roadKey(current, id)) ?? 0) === leastVisits);
 27 |   return candidates[Math.min(candidates.length - 1, Math.floor(random() * candidates.length))];
 28 | }
```

### config/island.ts

SHA-256: 914e7d0fe2306af1864c525568091be911d92d0d84f6a8e3f360315b11a2a70e

```text
  1 | import type { IslandConfig } from "@/types/island";
  2 | import { cityRoads } from "./roads";
  3 | 
  4 | // All coordinates use the same world space as the map.
  5 | export const islandConfig: IslandConfig = {
  6 |   map: {
  7 |     url: "/models/maps/jujutsu_shenanigans_map.glb",
  8 |     // Center the 24-unit map footprint and bring the street to Y = 0.
  9 |     scale: 2.45586606,
 10 |     position: [2.26037928, -0.04367414, -3.11435782],
 11 |   },
 12 |   characters: [
 13 |     {
 14 |       id: "boby",
 15 |       name: "Boby",
 16 |       startNode: "west-junction",
 17 |       asset: {
 18 |         url: "/models/characters/pinguin_boby.glb",
 19 |         walkClip: "Walking.004",
 20 |         animationTimeScale: 1.3,
 21 |         scale: 0.16,
 22 |         position: [0, -0.0063, 0],
 23 |         facingOffset: 0,
 24 |       },
 25 |     },
 26 |     {
 27 |       id: "duckey",
 28 |       name: "Duckey",
 29 |       startNode: "east-junction",
 30 |       speed: 0.5,
 31 |       asset: {
 32 |         url: "/models/characters/duck_walk_free.glb",
 33 |         walkClip: "walk",
 34 |         animationTimeScale: 1,
 35 |         scale: 1.3,
 36 |         position: [0, 0.0247, 0],
 37 |         facingOffset: 0,
 38 |         hitArea: { size: [0.55, 0.65, 0.8], position: [0, 0.32, -0.07] },
 39 |       },
 40 |     },
 41 |   ],
 42 |   // First route: back and forth along the open cross-town street.
 43 |   path: [
 44 |     [-6.5, 0.008, -3],
 45 |     [-2, 0.008, -3],
 46 |     [-1.6, 0.033, -3],
 47 |     [0.6, 0.033, -3],
 48 |     [1.1, 0.008, -3],
 49 |     [6.5, 0.008, -3],
 50 |     // Return along the same street, including its raised crossing.
 51 |     [1.1, 0.008, -3],
 52 |     [0.6, 0.033, -3],
 53 |     [-1.6, 0.033, -3],
 54 |     [-2, 0.008, -3],
 55 |   ],
 56 |   walkingSpeed: 0.65,
 57 |   roads: cityRoads,
 58 | };
 59 | 
 60 | export const cameraConfig = {
 61 |   position: [16, 17, 19] as [number, number, number],
 62 |   target: [0, 0.8, -1] as [number, number, number],
 63 |   zoom: 85,
 64 |   minZoom: 12,
 65 |   maxZoom: 220,
 66 | };
```

### config/roads.ts

SHA-256: e3be8771ea7e34a9703631b5e3b8697c83d10002b38d81bf1572f21792b9c03b

```text
  1 | import type { RoadNetwork, Vector3Tuple } from "@/types/island";
  2 | 
  3 | // Street centerlines measured from the GLB's Part215Mtl road meshes, after
  4 | // the map transform in island.ts. Every crossing is an explicit graph node.
  5 | const point = (x: number, z: number): Vector3Tuple => [x, 0.008, z];
  6 | 
  7 | export const cityRoads: RoadNetwork = {
  8 |   start: "west-junction",
  9 |   nodes: {
 10 |     "outer-nw": point(-7.60, -10.65),
 11 |     "outer-n": point(-0.39, -10.65),
 12 |     "outer-ne": point(7.63, -10.65),
 13 |     "outer-e": point(7.63, -3.07),
 14 |     "outer-se": point(7.63, 4.51),
 15 |     "outer-s": point(-0.39, 4.51),
 16 |     "outer-sw": point(-7.60, 4.51),
 17 |     "outer-w": point(-7.60, -3.07),
 18 |     "inner-nw": point(-5, -7.69),
 19 |     "inner-n": point(-0.39, -7.69),
 20 |     "inner-ne": point(4.22, -7.69),
 21 |     "east-junction": point(4.22, -3.07),
 22 |     "inner-se": point(4.22, 1.54),
 23 |     "inner-s": point(-0.39, 1.54),
 24 |     "inner-sw": point(-5, 1.54),
 25 |     "west-junction": point(-5, -3.07),
 26 |     "park-nw": point(-2.04, -4.72),
 27 |     "park-n": point(-0.39, -4.72),
 28 |     "park-ne": point(1.25, -4.72),
 29 |     "park-e": point(1.25, -3.07),
 30 |     "park-se": point(1.25, -1.42),
 31 |     "park-s": point(-0.39, -1.42),
 32 |     "park-sw": point(-2.04, -1.42),
 33 |     "park-w": point(-2.04, -3.07),
 34 |   },
 35 |   edges: [
 36 |     ["outer-nw", "outer-n"], ["outer-n", "outer-ne"],
 37 |     ["outer-ne", "outer-e"], ["outer-e", "outer-se"],
 38 |     ["outer-se", "outer-s"], ["outer-s", "outer-sw"],
 39 |     ["outer-sw", "outer-w"], ["outer-w", "outer-nw"],
 40 |     ["inner-nw", "inner-n"], ["inner-n", "inner-ne"],
 41 |     ["inner-ne", "east-junction"], ["east-junction", "inner-se"],
 42 |     ["inner-se", "inner-s"], ["inner-s", "inner-sw"],
 43 |     ["inner-sw", "west-junction"], ["west-junction", "inner-nw"],
 44 |     ["park-nw", "park-n"], ["park-n", "park-ne"],
 45 |     ["park-ne", "park-e"], ["park-e", "park-se"],
 46 |     ["park-se", "park-s"], ["park-s", "park-sw"],
 47 |     ["park-sw", "park-w"], ["park-w", "park-nw"],
 48 |     ["outer-n", "inner-n"], ["inner-n", "park-n"],
 49 |     ["outer-e", "east-junction"], ["east-junction", "park-e"],
 50 |     ["outer-s", "inner-s"], ["inner-s", "park-s"],
 51 |     ["outer-w", "west-junction"], ["west-junction", "park-w"],
 52 |   ],
 53 | };
```

### types/island.ts

SHA-256: 42e68a4aefa4c148be3f09adad8e9381ad5b0a8f0e1a920466a97df5961e1b7b

```text
  1 | export type Vector3Tuple = [number, number, number];
  2 | 
  3 | export type ModelAsset = {
  4 |   url: string;
  5 |   position?: Vector3Tuple;
  6 |   rotation?: Vector3Tuple;
  7 |   scale?: number;
  8 | };
  9 | 
 10 | export type CharacterAsset = ModelAsset & {
 11 |   walkClip?: string;
 12 |   animationTimeScale?: number;
 13 |   facingOffset?: number;
 14 |   hitArea?: { size: Vector3Tuple; position: Vector3Tuple };
 15 |   labelHeight?: number;
 16 | };
 17 | 
 18 | export type IslandConfig = {
 19 |   map: ModelAsset | null;
 20 |   characters: IslandCharacter[];
 21 |   path: Vector3Tuple[];
 22 |   roads?: RoadNetwork;
 23 |   walkingSpeed: number;
 24 | };
 25 | 
 26 | export type IslandCharacter = {
 27 |   id: string;
 28 |   name: string;
 29 |   asset: CharacterAsset;
 30 |   startNode?: string;
 31 |   speed?: number;
 32 | };
 33 | 
 34 | export type RoadNetwork = {
 35 |   nodes: Record<string, Vector3Tuple>;
 36 |   edges: [string, string][];
 37 |   start: string;
 38 | };
```

### app/globals.css

SHA-256: be5eb1d3e08177b855b8805afe55a01fcbbdbe2b6499d4b1586bce06f0173675

```text
  1 | @import "tailwindcss" source(none);
  2 | 
  3 | /* Scan source code only. GLB assets can contain huge embedded text buffers. */
  4 | @source "./";
  5 | @source "../components";
```

### package.json

SHA-256: f4868cc3749dc5cca6b6be1ea790eea52138c9b01e1507a27e0300f2a24fcfb0

```text
  1 | {
  2 |   "name": "tech-island",
  3 |   "version": "0.1.0",
  4 |   "private": true,
  5 |   "packageManager": "yarn@1.22.22",
  6 |   "scripts": {
  7 |     "dev": "next dev",
  8 |     "build": "next build --webpack",
  9 |     "start": "next start",
 10 |     "lint": "eslint .",
 11 |     "typecheck": "tsc --noEmit",
 12 |     "check:roads": "node --experimental-strip-types scripts/check-road-navigation.mjs"
 13 |   },
 14 |   "dependencies": {
 15 |     "@react-three/drei": "^10.7.8",
 16 |     "@react-three/fiber": "^9.7.0",
 17 |     "gsap": "^3.15.0",
 18 |     "next": "16.5.1",
 19 |     "react": "19.2.8",
 20 |     "react-dom": "19.2.8",
 21 |     "three": "^0.185.1",
 22 |     "three-stdlib": "^2.36.1",
 23 |     "zustand": "^5.0.15"
 24 |   },
 25 |   "devDependencies": {
 26 |     "@tailwindcss/postcss": "^4",
 27 |     "@types/node": "^22",
 28 |     "@types/react": "^19",
 29 |     "@types/react-dom": "^19",
 30 |     "@types/three": "^0.185.0",
 31 |     "eslint": "^9",
 32 |     "eslint-config-next": "16.5.1",
 33 |     "tailwindcss": "^4",
 34 |     "typescript": "^5"
 35 |   }
 36 | }
```

### next.config.ts

SHA-256: c3eababc25097f5e027a05e0f4916bed6b98f939bfab1c20885074a9033eabdb

```text
  1 | import type { NextConfig } from "next";
  2 | 
  3 | const nextConfig: NextConfig = {
  4 |   reactStrictMode: true,
  5 |   turbopack: { root: process.cwd() },
  6 |   outputFileTracingRoot: process.cwd(),
  7 | };
  8 | export default nextConfig;
```

### postcss.config.mjs

SHA-256: b783348d5618047d0f37e12acd15c5a2c5f02809d8711e0764c9cea52750346c

```text
  1 | const config = { plugins: { "@tailwindcss/postcss": {} } };
  2 | export default config;
```

### tsconfig.json

SHA-256: 0e3d89e6f5bda2b6bc60e6e67174faba8336b087bae9cee271c57943547ea5d9

```text
  1 | {
  2 |   "compilerOptions": {
  3 |     "target": "ES2017",
  4 |     "lib": ["dom", "dom.iterable", "esnext"],
  5 |     "allowJs": true,
  6 |     "skipLibCheck": true,
  7 |     "strict": true,
  8 |     "noEmit": true,
  9 |     "esModuleInterop": true,
 10 |     "module": "esnext",
 11 |     "moduleResolution": "bundler",
 12 |     "resolveJsonModule": true,
 13 |     "isolatedModules": true,
 14 |     "jsx": "react-jsx",
 15 |     "incremental": true,
 16 |     "plugins": [{ "name": "next" }],
 17 |     "paths": { "@/*": ["./*"] }
 18 |   },
 19 |   "include": ["next-env.d.ts", "**/*.ts", "**/*.tsx", ".next/types/**/*.ts", ".next/dev/types/**/*.ts"],
 20 |   "exclude": ["node_modules"]
 21 | }
```

### eslint.config.mjs

SHA-256: e158ab022d25a703e546556f46e3862f4be5f390290f64e0bb353327e2de91c9

```text
  1 | import { defineConfig, globalIgnores } from "eslint/config";
  2 | import nextVitals from "eslint-config-next/core-web-vitals";
  3 | import nextTs from "eslint-config-next/typescript";
  4 | 
  5 | export default defineConfig([
  6 |   ...nextVitals,
  7 |   ...nextTs,
  8 |   globalIgnores([".next/**", "out/**", "next-env.d.ts"]),
  9 | ]);
```

### scripts/check-road-navigation.mjs

SHA-256: 17e1a254088180854b2ec888df1062c02d9db83f57ba4872bbbcab6e5317f0d6

```text
  1 | import assert from 'node:assert/strict';
  2 | import { cityRoads } from '../config/roads.ts';
  3 | import { buildRoadGraph, chooseNextRoad, roadKey } from '../lib/roadNavigation.ts';
  4 | 
  5 | const graph = buildRoadGraph(cityRoads);
  6 | const reachable = new Set([cityRoads.start]);
  7 | const queue = [cityRoads.start];
  8 | for (const node of queue) for (const neighbor of graph.get(node)) {
  9 |   if (!reachable.has(neighbor)) { reachable.add(neighbor); queue.push(neighbor); }
 10 | }
 11 | assert.equal(reachable.size, Object.keys(cityRoads.nodes).length, 'Every street junction must be reachable');
 12 | for (const [a, b] of cityRoads.edges) {
 13 |   const from = cityRoads.nodes[a], to = cityRoads.nodes[b];
 14 |   assert.ok(from && to, 'Edge endpoints must exist');
 15 |   assert.ok(from[0] === to[0] || from[2] === to[2], 'Streets must not cut diagonally across a block');
 16 | }
 17 | for (let seed = 1; seed <= 20; seed++) {
 18 |   let state = seed;
 19 |   const random = () => ((state = (Math.imul(state, 1664525) + 1013904223) >>> 0) / 4294967296);
 20 |   const visits = new Map();
 21 |   let current = cityRoads.start, previous = null;
 22 |   for (let i = 0; i < 2000; i++) {
 23 |     const next = chooseNextRoad(graph, current, previous, visits, random);
 24 |     assert.ok(graph.get(current).includes(next), 'Boby must stay on a connected road');
 25 |     if (graph.get(current).length > 1) assert.notEqual(next, previous, 'No immediate U-turn at a junction');
 26 |     const key = roadKey(current, next);
 27 |     visits.set(key, (visits.get(key) ?? 0) + 1);
 28 |     previous = current; current = next;
 29 |   }
 30 |   assert.equal(visits.size, cityRoads.edges.length, `All streets should be explored (seed ${seed})`);
 31 | }
 32 | const deadEnd = new Map([['a', ['b']], ['b', ['a']], ['isolated', []]]);
 33 | assert.equal(chooseNextRoad(deadEnd, 'b', 'a', new Map()), 'a');
 34 | assert.equal(chooseNextRoad(deadEnd, 'isolated', null, new Map()), null);
 35 | console.log(`Road navigation OK: ${graph.size} junctions, ${cityRoads.edges.length} streets, all covered across 20 seeded walks.`);
```

### scripts/inspect-assets.mjs

SHA-256: 98802ff3289748364198b74a8a31f4ed691847b4d9c2176070faf2892785ce45

```text
  1 | import fs from 'node:fs';
  2 | import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
  3 | import { Box3, Vector3, Raycaster, AnimationMixer } from 'three';
  4 | import assert from 'node:assert/strict';
  5 | globalThis.ProgressEvent ??= class ProgressEvent extends Event { constructor(type, data) { super(type); Object.assign(this, data); } };
  6 | 
  7 | const files = process.argv.includes('--duck') ? ['characters/duck_walk_free.glb'] : ['characters/pinguin_boby.glb', 'maps/jujutsu_shenanigans_map.glb'];
  8 | for (const file of files) {
  9 |   const buffer = fs.readFileSync(new URL('../public/models/' + file, import.meta.url));
 10 |   const jsonSize = buffer.readUInt32LE(12);
 11 |   const json = JSON.parse(buffer.subarray(20, 20 + jsonSize).toString());
 12 |   // Diagnostic geometry load only; skip browser-only texture decoding.
 13 |   json.images = []; json.textures = [];
 14 |   json.materials = (json.materials ?? []).map(m => ({ name: m.name, pbrMetallicRoughness: { baseColorFactor: m.pbrMetallicRoughness?.baseColorFactor } }));
 15 |   const binary = buffer.subarray(20 + jsonSize + 8);
 16 |   json.buffers = [{ byteLength: binary.length, uri: 'data:application/octet-stream;base64,' + binary.toString('base64') }];
 17 |   const gltf = await new GLTFLoader().parseAsync(JSON.stringify(json), '');
 18 |   gltf.scene.updateMatrixWorld(true);
 19 |   const bounds = new Box3().setFromObject(gltf.scene);
 20 |   console.log(file, 'bounds', bounds.min.toArray(), bounds.max.toArray(), 'size', bounds.getSize(new Vector3()).toArray());
 21 |   if (process.argv.includes('--duck')) {
 22 |     const snapshot = () => {
 23 |       const values = [];
 24 |       gltf.scene.traverse(node => values.push(...node.position.toArray(), ...node.quaternion.toArray(), ...node.scale.toArray()));
 25 |       return values;
 26 |     };
 27 |     const original = snapshot();
 28 |     const mixer = new AnimationMixer(gltf.scene);
 29 |     const action = mixer.clipAction(gltf.animations.find(clip => clip.name === 'walk'));
 30 |     action.play(); mixer.update(0.3);
 31 |     assert.notDeepEqual(snapshot(), original, 'Walking must animate the model');
 32 |     mixer.stopAllAction();
 33 |     const restored = snapshot();
 34 |     assert.ok(restored.every((value, i) => Math.abs(value - original[i]) < 0.000001), 'Stopping must restore the exported static pose');
 35 |     action.reset().play(); mixer.update(0.3);
 36 |     assert.notDeepEqual(snapshot(), original, 'Walking must restart after static pose');
 37 |     console.log('Duckey animation toggle verified: walk -> static pose -> walk');
 38 |   }
 39 |   if (file.startsWith('maps')) {
 40 |     const size = bounds.getSize(new Vector3());
 41 |     const scale = 24 / Math.max(size.x, size.z);
 42 |     const center = bounds.getCenter(new Vector3());
 43 |     gltf.scene.scale.setScalar(scale);
 44 |     gltf.scene.position.set(-center.x * scale, -bounds.min.y * scale, -center.z * scale);
 45 |     gltf.scene.updateMatrixWorld(true);
 46 |     if (process.argv.includes('--roads')) {
 47 |       gltf.scene.traverse(child => {
 48 |         if (!child.isMesh) return;
 49 |         const box = new Box3().setFromObject(child);
 50 |         if (child.name.includes('Part215Mtl')) console.log(child.name, box.min.toArray().map(n=>+n.toFixed(3)), box.max.toArray().map(n=>+n.toFixed(3)));
 51 |       });
 52 |       continue;
 53 |     }
 54 |     const ray = new Raycaster();
 55 |     console.log('scale/position', scale, gltf.scene.position.toArray());
 56 |     const heights = new Map();
 57 |     for (let z = -3; z <= -3; z += 1) {
 58 |       let row = '';
 59 |       for(let x = -10; x <= 10; x += 0.5) {
 60 |         ray.set(new Vector3(x, 30, z), new Vector3(0,-1,0));
 61 |         const hit = ray.intersectObject(gltf.scene, true)[0];
 62 |         const y = hit ? Math.round(hit.point.y * 10) / 10 : null;
 63 |         if(y !== null) heights.set(y, (heights.get(y) ?? 0) + 1);
 64 |         if (x >= -6.5 && x <= 6.5) console.log('road sample', x, z, hit?.point.y, hit?.object.name);
 65 |         row += !hit ? ' ' : hit.point.y > 3.5 ? '#' : hit.point.y > 3 ? '+' : '.';
 66 |       }
 67 |       console.log(z.toFixed(1), row);
 68 |     }
 69 |     console.log('heights', [...heights].sort((a,b)=>b[1]-a[1]).slice(0,12));
 70 |   }
 71 | }
```
