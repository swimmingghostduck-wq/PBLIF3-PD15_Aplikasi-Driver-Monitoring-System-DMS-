@extends('layouts.driver')
@section('title', 'Profil Pengemudi — DriveSafe')

@section('content')
<div class="space-y-8 ds-enter">
    <!-- Page Header -->
    <div class="flex flex-col sm:flex-row sm:items-end justify-between pb-5 border-b gap-4" style="border-color: var(--p-line);">
        <div>
            <p class="text-xs font-semibold uppercase tracking-wider mb-1.5" style="color: var(--p-muted);">Akun &amp; Kendaraan</p>
            <h1 class="text-2xl sm:text-3xl font-semibold tracking-[-0.03em]" style="color: var(--p-ink);">
                Profil saya
            </h1>
            <p class="text-sm mt-1" style="color: var(--p-muted);">
                Kelola informasi akun pengemudi dan detail kendaraan Anda.
            </p>
        </div>

        <button type="button" onclick="openEditProfile()" class="ds-btn ds-btn-primary self-start sm:self-auto">
            <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24" stroke-width="2" aria-hidden="true">
                <path stroke-linecap="round" stroke-linejoin="round" d="M11 5H6a2 2 0 00-2 2v11a2 2 0 002 2h11a2 2 0 002-2v-5M18.5 2.5a2.121 2.121 0 013 3L12 15l-4 1 1-4 9.5-9.5z"/>
            </svg>
            <span>Edit Profil</span>
        </button>
    </div>

    @if($errors->any())
        <div class="p-4 rounded-[12px] bg-red-50 border border-red-200 text-red-700 text-sm">
            <ul class="list-disc list-inside space-y-1">
                @foreach($errors->all() as $error)
                    <li>{{ $error }}</li>
                @endforeach
            </ul>
        </div>
    @endif

    <!-- 2-Column Balanced Grid -->
    <div class="grid grid-cols-1 lg:grid-cols-12 gap-6 items-start">
        <!-- Left Column (7 cols): Identity & Vehicle -->
        <div class="lg:col-span-7 space-y-6">
            <!-- Profile Identity Card -->
            <section class="ds-card overflow-hidden">
                <div class="p-6 border-b flex items-center gap-4" style="border-color: var(--p-line);">
                    <div class="w-14 h-14 rounded-full text-white flex items-center justify-center text-xl font-semibold shrink-0"
                         style="background-color: var(--p-action);">
                        {{ strtoupper(substr($user->full_name, 0, 1)) }}
                    </div>
                    <div class="min-w-0">
                        <h2 class="text-lg font-semibold truncate" style="color: var(--p-ink);">
                            {{ $user->full_name }}
                        </h2>
                        <div class="flex items-center gap-2 mt-0.5 text-xs font-semibold" style="color: var(--p-muted);">
                            <span>Pengemudi</span>
                            <span>&middot;</span>
                            <span>{{ $user->username }}</span>
                        </div>
                    </div>
                </div>

                <dl class="p-6 grid grid-cols-1 sm:grid-cols-2 gap-x-6 gap-y-5 text-sm">
                    <div>
                        <dt class="text-xs font-semibold uppercase tracking-wider" style="color: var(--p-muted);">Nama Lengkap</dt>
                        <dd class="mt-1 font-medium" style="color: var(--p-ink);">{{ $user->full_name }}</dd>
                    </div>

                    <div>
                        <dt class="text-xs font-semibold uppercase tracking-wider" style="color: var(--p-muted);">Username</dt>
                        <dd class="mt-1 font-semibold" style="color: var(--p-ink);">{{ $user->username }}</dd>
                    </div>

                    <div>
                        <dt class="text-xs font-semibold uppercase tracking-wider" style="color: var(--p-muted);">Email</dt>
                        <dd class="mt-1" style="color: var(--p-ink);">{{ $user->email ?: '-' }}</dd>
                    </div>

                    <div>
                        <dt class="text-xs font-semibold uppercase tracking-wider" style="color: var(--p-muted);">NIM / NIK</dt>
                        <dd class="mt-1 font-semibold" style="color: var(--p-ink);">{{ $user->nim_nik ?: '-' }}</dd>
                    </div>

                    <div class="sm:col-span-2 pt-3 border-t" style="border-color: var(--p-line);">
                        <dt class="text-xs font-semibold uppercase tracking-wider" style="color: var(--p-muted);">Bergabung Sejak</dt>
                        <dd class="mt-1 font-semibold" style="color: var(--p-ink);">{{ $user->created_at ? $user->created_at->format('d/m/Y') : '-' }}</dd>
                    </div>
                </dl>
            </section>

            <!-- Vehicle Details Card -->
            <section class="ds-card overflow-hidden">
                <div class="px-6 py-4 border-b flex items-center justify-between gap-4" style="border-color: var(--p-line); background-color: var(--p-bg);">
                    <div class="flex items-center gap-3">
                        <svg class="w-5 h-5" style="color: var(--p-action);" fill="none" stroke="currentColor" viewBox="0 0 24 24" stroke-width="1.8" aria-hidden="true">
                            <path stroke-linecap="round" stroke-linejoin="round" d="M8 17h8M6 17h.01M18 17h.01M5 17H3a1 1 0 01-1-1v-3a1 1 0 011-1h1l2-5a2 2 0 011.9-1.2h8.2A2 2 0 0118 7l2 5h1a1 1 0 011 1v3a1 1 0 01-1 1h-2M6 12h12"/>
                        </svg>
                        <div>
                            <h2 class="text-base font-semibold" style="color: var(--p-ink);">Detail kendaraan</h2>
                            <p class="text-xs" style="color: var(--p-muted);">Kendaraan yang digunakan saat berkendara</p>
                        </div>
                    </div>
                    <button type="button" onclick="openEditProfile()" class="text-xs font-semibold hover:underline cursor-pointer" style="color: var(--p-action);">
                        Ubah
                    </button>
                </div>

                <div class="p-6">
                    @if($user->vehicle_brand || $user->vehicle_model || $user->vehicle_plate)
                        <div class="grid grid-cols-1 sm:grid-cols-2 gap-4">
                            <div class="rounded-[12px] border p-4" style="background-color: var(--p-bg); border-color: var(--p-line);">
                                <div class="text-xs font-semibold uppercase tracking-wider" style="color: var(--p-muted);">Jenis Kendaraan</div>
                                <div class="mt-1.5 text-sm font-semibold" style="color: var(--p-ink);">{{ $user->vehicle_type ?: '-' }}</div>
                            </div>

                            <div class="rounded-[12px] border p-4" style="background-color: var(--p-bg); border-color: var(--p-line);">
                                <div class="text-xs font-semibold uppercase tracking-wider" style="color: var(--p-muted);">Merek</div>
                                <div class="mt-1.5 text-sm font-semibold" style="color: var(--p-ink);">{{ $user->vehicle_brand ?: '-' }}</div>
                            </div>

                            <div class="rounded-[12px] border p-4" style="background-color: var(--p-bg); border-color: var(--p-line);">
                                <div class="text-xs font-semibold uppercase tracking-wider" style="color: var(--p-muted);">Model</div>
                                <div class="mt-1.5 text-sm font-semibold" style="color: var(--p-ink);">{{ $user->vehicle_model ?: '-' }}</div>
                            </div>

                            <div class="rounded-[12px] border p-4" style="background-color: var(--p-bg); border-color: var(--p-line);">
                                <div class="text-xs font-semibold uppercase tracking-wider" style="color: var(--p-muted);">Nomor Polisi</div>
                                <div class="mt-1.5 text-sm font-bold font-semibold uppercase" style="color: var(--p-ink);">{{ $user->vehicle_plate ?: '-' }}</div>
                            </div>

                            <div class="rounded-[12px] border p-4 sm:col-span-2" style="background-color: var(--p-bg); border-color: var(--p-line);">
                                <div class="text-xs font-semibold uppercase tracking-wider" style="color: var(--p-muted);">Tahun Kendaraan</div>
                                <div class="mt-1.5 text-sm font-semibold font-semibold tabular-nums" style="color: var(--p-ink);">{{ $user->vehicle_year ?: '-' }}</div>
                            </div>
                        </div>
                    @else
                        <div class="text-center py-8 space-y-3">
                            <svg class="w-8 h-8 mx-auto" style="color: var(--p-muted);" fill="none" stroke="currentColor" viewBox="0 0 24 24" stroke-width="1.5" aria-hidden="true">
                                <path stroke-linecap="round" stroke-linejoin="round" d="M8 17h8M6 17h.01M18 17h.01M5 17H3a1 1 0 01-1-1v-3a1 1 0 011-1h1l2-5a2 2 0 011.9-1.2h8.2A2 2 0 0118 7l2 5h1a1 1 0 011 1v3a1 1 0 01-1 1h-2"/>
                            </svg>
                            <div>
                                <p class="text-sm font-semibold" style="color: var(--p-ink);">Belum ada data kendaraan</p>
                                <p class="text-xs mt-1" style="color: var(--p-muted);">Tambahkan informasi kendaraan Anda melalui tombol di bawah.</p>
                            </div>
                            <button type="button" onclick="openEditProfile()" class="ds-btn ds-btn-primary ds-btn-sm">
                                Tambah Kendaraan
                            </button>
                        </div>
                    @endif
                </div>
            </section>
        </div>

        <!-- Right Column (5 cols): Monitoring Summary & Session -->
        <div class="lg:col-span-5 space-y-6">
            <section class="ds-card p-6">
                <div class="flex items-center justify-between pb-4 border-b" style="border-color: var(--p-line);">
                    <h2 class="text-base font-semibold" style="color: var(--p-ink);">Ringkasan pemantauan</h2>
                    <a href="{{ route('driver.dashboard') }}" class="text-xs font-semibold hover:underline" style="color: var(--p-action);">
                        Lihat Riwayat &rarr;
                    </a>
                </div>

                <div class="mt-5 grid grid-cols-2 gap-3.5">
                    <div class="rounded-[12px] border p-4" style="background-color: var(--p-bg); border-color: var(--p-line);">
                        <div class="text-xs font-semibold" style="color: var(--p-muted);">Total Sesi</div>
                        <div class="text-2xl font-semibold font-semibold tabular-nums mt-1.5" style="color: var(--p-ink);">{{ $total_sesi ?? 0 }}</div>
                    </div>

                    <div class="rounded-[12px] border p-4" style="background-color: var(--p-bg); border-color: var(--p-line);">
                        <div class="text-xs font-semibold" style="color: var(--p-muted);">Mengantuk</div>
                        <div class="text-2xl font-semibold font-semibold tabular-nums mt-1.5 text-red-600">{{ $total_kantuk ?? 0 }}</div>
                    </div>

                    <div class="rounded-[12px] border p-4" style="background-color: var(--p-bg); border-color: var(--p-line);">
                        <div class="text-xs font-semibold" style="color: var(--p-muted);">Tidak Fokus</div>
                        <div class="text-2xl font-semibold font-semibold tabular-nums mt-1.5 text-amber-600">{{ $total_distraksi ?? 0 }}</div>
                    </div>

                    <div class="rounded-[12px] border p-4" style="background-color: var(--p-bg); border-color: var(--p-line);">
                        <div class="text-xs font-semibold" style="color: var(--p-muted);">Menguap</div>
                        <div class="text-2xl font-semibold font-semibold tabular-nums mt-1.5" style="color: var(--p-action);">{{ $total_menguap ?? 0 }}</div>
                    </div>
                </div>
            </section>

            <section class="ds-card p-6 flex items-center justify-between gap-4">
                <div>
                    <h2 class="text-sm font-semibold" style="color: var(--p-ink);">Sesi akun</h2>
                    <p class="text-xs mt-0.5" style="color: var(--p-muted);">Keluar dari perangkat ini setelah selesai berkendara.</p>
                </div>
                <form action="{{ route('logout') }}" method="POST" class="shrink-0">
                    @csrf
                    <button type="submit" class="ds-btn ds-btn-danger-soft ds-btn-sm">
                        Keluar
                    </button>
                </form>
            </section>
        </div>
    </div>
</div>

<!-- Edit Profile Modal -->
<div id="editProfileModal"
     class="hidden fixed inset-0 z-50 bg-black/55 items-center justify-center p-4"
     role="dialog" aria-modal="true" aria-labelledby="editProfileTitle">
    <div class="ds-card w-full max-w-2xl max-h-[90vh] overflow-y-auto shadow-2xl">
        <div class="px-6 py-5 border-b flex items-center justify-between" style="border-color: var(--p-line);">
            <div>
                <h2 id="editProfileTitle" class="text-lg font-semibold" style="color: var(--p-ink);">
                    Edit profil
                </h2>
                <p class="text-xs mt-0.5" style="color: var(--p-muted);">
                    Perbarui informasi akun dan kendaraan Anda.
                </p>
            </div>

            <button type="button" onclick="closeEditProfile()" aria-label="Tutup modal"
                    class="w-10 h-10 rounded-[10px] border flex items-center justify-center text-xl leading-none cursor-pointer"
                    style="border-color: var(--p-line); color: var(--p-ink);">
                &times;
            </button>
        </div>

        <form method="POST" action="{{ route('driver.update_profile') }}" class="p-6 space-y-6">
            @csrf

            <!-- Account -->
            <div>
                <h3 class="text-xs font-semibold uppercase tracking-wider mb-4" style="color: var(--p-muted);">
                    Informasi Akun
                </h3>

                <div class="grid grid-cols-1 sm:grid-cols-2 gap-4">
                    <div class="sm:col-span-2">
                        <label for="pf_full_name" class="block text-xs font-semibold mb-1.5" style="color: var(--p-ink);">
                            Nama Lengkap
                        </label>
                        <input id="pf_full_name" type="text" name="full_name" value="{{ old('full_name', $user->full_name) }}" required
                               class="w-full h-11 px-3.5 rounded-[10px] border text-sm focus:outline-none"
                               style="background-color: var(--p-bg); border-color: var(--p-line); color: var(--p-ink);">
                    </div>

                    <div>
                        <label for="pf_username" class="block text-xs font-semibold mb-1.5" style="color: var(--p-ink);">
                            Username
                        </label>
                        <input id="pf_username" type="text" name="username" value="{{ old('username', $user->username) }}" required
                               class="w-full h-11 px-3.5 rounded-[10px] border text-sm font-semibold focus:outline-none"
                               style="background-color: var(--p-bg); border-color: var(--p-line); color: var(--p-ink);">
                    </div>

                    <div>
                        <label for="pf_nim_nik" class="block text-xs font-semibold mb-1.5" style="color: var(--p-ink);">
                            NIM / NIK
                        </label>
                        <input id="pf_nim_nik" type="text" name="nim_nik" value="{{ old('nim_nik', $user->nim_nik) }}"
                               class="w-full h-11 px-3.5 rounded-[10px] border text-sm font-mono focus:outline-none"
                               style="background-color: var(--p-bg); border-color: var(--p-line); color: var(--p-ink);">
                    </div>

                    <div class="sm:col-span-2">
                        <label for="pf_email" class="block text-xs font-semibold mb-1.5" style="color: var(--p-ink);">
                            Email
                        </label>
                        <input id="pf_email" type="email" name="email" value="{{ old('email', $user->email) }}"
                               class="w-full h-11 px-3.5 rounded-[10px] border text-sm focus:outline-none"
                               style="background-color: var(--p-bg); border-color: var(--p-line); color: var(--p-ink);">
                    </div>
                </div>
            </div>

            <!-- Vehicle -->
            <div class="pt-5 border-t" style="border-color: var(--p-line);">
                <h3 class="text-xs font-mono uppercase tracking-wider mb-4" style="color: var(--p-muted);">
                    Detail Kendaraan
                </h3>

                <div class="grid grid-cols-1 sm:grid-cols-2 gap-4">
                    <div>
                        <label for="pf_vehicle_type" class="block text-xs font-semibold mb-1.5" style="color: var(--p-ink);">
                            Jenis Kendaraan
                        </label>
                        <select id="pf_vehicle_type" name="vehicle_type"
                                class="w-full h-11 px-3.5 rounded-[10px] border text-sm focus:outline-none"
                                style="background-color: var(--p-bg); border-color: var(--p-line); color: var(--p-ink);">
                            <option value="">Pilih jenis</option>
                            <option value="Mobil" {{ old('vehicle_type', $user->vehicle_type) == 'Mobil' ? 'selected' : '' }}>Mobil</option>
                            <option value="Motor" {{ old('vehicle_type', $user->vehicle_type) == 'Motor' ? 'selected' : '' }}>Motor</option>
                            <option value="Truk" {{ old('vehicle_type', $user->vehicle_type) == 'Truk' ? 'selected' : '' }}>Truk</option>
                            <option value="Bus" {{ old('vehicle_type', $user->vehicle_type) == 'Bus' ? 'selected' : '' }}>Bus</option>
                        </select>
                    </div>

                    <div>
                        <label for="pf_vehicle_brand" class="block text-xs font-semibold mb-1.5" style="color: var(--p-ink);">
                            Merek
                        </label>
                        <input id="pf_vehicle_brand" type="text" name="vehicle_brand" value="{{ old('vehicle_brand', $user->vehicle_brand) }}" placeholder="Contoh: Toyota"
                               class="w-full h-11 px-3.5 rounded-[10px] border text-sm focus:outline-none"
                               style="background-color: var(--p-bg); border-color: var(--p-line); color: var(--p-ink);">
                    </div>

                    <div>
                        <label for="pf_vehicle_model" class="block text-xs font-semibold mb-1.5" style="color: var(--p-ink);">
                            Model
                        </label>
                        <input id="pf_vehicle_model" type="text" name="vehicle_model" value="{{ old('vehicle_model', $user->vehicle_model) }}" placeholder="Contoh: Avanza"
                               class="w-full h-11 px-3.5 rounded-[10px] border text-sm focus:outline-none"
                               style="background-color: var(--p-bg); border-color: var(--p-line); color: var(--p-ink);">
                    </div>

                    <div>
                        <label for="pf_vehicle_plate" class="block text-xs font-semibold mb-1.5" style="color: var(--p-ink);">
                            Nomor Polisi
                        </label>
                        <input id="pf_vehicle_plate" type="text" name="vehicle_plate" value="{{ old('vehicle_plate', $user->vehicle_plate) }}" placeholder="Contoh: BP 1234 XX"
                               class="w-full h-11 px-3.5 rounded-[10px] border text-sm font-mono uppercase focus:outline-none"
                               style="background-color: var(--p-bg); border-color: var(--p-line); color: var(--p-ink);">
                    </div>

                    <div>
                        <label for="pf_vehicle_year" class="block text-xs font-semibold mb-1.5" style="color: var(--p-ink);">
                            Tahun Kendaraan
                        </label>
                        <input id="pf_vehicle_year" type="number" name="vehicle_year" value="{{ old('vehicle_year', $user->vehicle_year) }}" min="1900" max="{{ date('Y') }}" placeholder="{{ date('Y') }}"
                               class="w-full h-11 px-3.5 rounded-[10px] border text-sm font-mono focus:outline-none"
                               style="background-color: var(--p-bg); border-color: var(--p-line); color: var(--p-ink);">
                    </div>
                </div>
            </div>

            <!-- Buttons -->
            <div class="flex justify-end gap-3 pt-4 border-t" style="border-color: var(--p-line);">
                <button type="button" onclick="closeEditProfile()" class="ds-btn ds-btn-secondary">
                    Batal
                </button>
                <button type="submit" class="ds-btn ds-btn-primary">
                    Simpan Perubahan
                </button>
            </div>
        </form>
    </div>
</div>

<script>
function openEditProfile() {
    const modal = document.getElementById('editProfileModal');
    modal.classList.remove('hidden');
    modal.classList.add('flex');
    document.body.classList.add('overflow-hidden');
}

function closeEditProfile() {
    const modal = document.getElementById('editProfileModal');
    modal.classList.add('hidden');
    modal.classList.remove('flex');
    document.body.classList.remove('overflow-hidden');
}

document.getElementById('editProfileModal').addEventListener('click', function(event) {
    if (event.target === this) {
        closeEditProfile();
    }
});

document.addEventListener('keydown', function(event) {
    if (event.key === 'Escape') {
        closeEditProfile();
    }
});
</script>
@endsection
