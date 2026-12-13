# Tech Island

Dokumentasi lengkap Chapter 1 (Bahasa Indonesia + English, Markdown + PDF): [docs/README.md](docs/README.md).

Fondasi Next.js App Router + TypeScript untuk map 3D interaktif. Scene memakai map `jujutsu_shenanigans_map.glb` dan karakter `pinguin_boby.glb` dengan clip `Walking.004` (loop, 1,67 detik, time scale 1).

Duckey memakai `duck_walk_free.glb` dengan clip `walk` (loop, 0,79 detik). Daftar karakter ada di `islandConfig.characters`; tiap karakter memiliki asset, titik awal, kecepatan, riwayat rute dan toggle pose sendiri. Boby mulai di persimpangan barat, Duckey di timur. Tombol pause/resume mengontrol keduanya. Klik salah satu hanya mengubah pose karakter itu, tanpa menghentikan perjalanan.

Popover nama dan motion (`Walking` / `Static`) mengikuti posisi masing-masing karakter di layar, termasuk ketika kamera dirotasi atau di-zoom. Pose tersimpan per ID di Zustand. Popover memakai DOM biasa di luar Canvas agar tidak membuat root Html tambahan; styling memakai Tailwind, sedangkan koordinat layar diproyeksikan dari posisi 3D setiap frame. Label tidak menangkap klik/drag. `asset.labelHeight` dapat mengatur tinggi anchor di atas karakter (default 0,8 world unit).

Map diskalakan menjadi 24 world unit dan jalan ditempatkan di Y = 0. Boby menjelajahi jaringan jalan secara acak: lingkar luar, lingkar dalam, lingkar taman dan penghubungnya. Di setiap persimpangan ia memilih jalan dengan jumlah kunjungan paling sedikit, dengan pilihan acak jika seimbang. Ia menghindari putar balik jika ada cabang lain. Kontrol pause/resume menghentikan/melanjutkan gerakan dan animation clip tanpa mengubah posisi atau rute yang sedang ditempuh.

Klik Boby untuk toggle `Walking.004` ↔ Static Pose. Static Pose adalah pose asli model saat action dihentikan, bukan nama clip tambahan. Pose terpisah dari gerakan: Boby tetap berpindah mengikuti jalan pada kedua mode. Pause/resume tetap berlaku terpisah; klik pose saat paused tidak melanjutkan perjalanan. Drag kamera tidak memicu toggle pose.

## Menjalankan

Node.js 22 LTS direkomendasikan. Gunakan Yarn 1.22.22 dan commit `yarn.lock`.

```sh
yarn install
yarn dev --port 3002
```

Buka http://localhost:3002. Validasi: `yarn lint`, `yarn typecheck`, `yarn build`.

Tailwind hanya memindai `app/` dan `components/` agar file GLB besar dalam `public/` tidak ikut diproses sebagai sumber class CSS. Jika menambah folder UI baru, tambahkan `@source` di `app/globals.css`.

Seluruh styling UI menggunakan utility Tailwind di komponen, termasuk responsive breakpoint 601px, warna, tipografi, hover, dan focus keyboard. `app/globals.css` hanya berisi import Tailwind dan direktif `@source`; tidak ada selector CSS custom. Styling canvas/material 3D tetap memakai properti Three.js.

## Stack

Dependency mengikuti interactive-gallery: Next.js, React, Three.js, React Three Fiber, Drei, GSAP, Zustand, Tailwind CSS, TypeScript. GSAP tersedia untuk transisi berikutnya; gerakan karakter saat ini menggunakan useFrame dengan delta dalam detik.

## Komponen reusable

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
