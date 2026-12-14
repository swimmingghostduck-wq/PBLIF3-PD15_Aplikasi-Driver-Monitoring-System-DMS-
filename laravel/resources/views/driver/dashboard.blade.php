@extends('layouts.driver')
@section('title', 'Riwayat Peringatan — DriveSafe')

@section('content')
<div class="space-y-8 ds-enter">
    <!-- Page Header -->
    <div class="flex flex-col sm:flex-row sm:items-end justify-between pb-5 border-b gap-4" style="border-color: var(--p-line);">
        <div>
            <p class="text-xs font-semibold uppercase tracking-wider mb-1.5" style="color: var(--p-muted);">Telemetri Keselamatan Kabin</p>
            <h1 class="text-2xl sm:text-3xl font-bold font-heading tracking-tight" style="color: var(--p-ink);">
                Riwayat peringatan saya
            </h1>
            <p class="text-sm mt-1" style="color: var(--p-muted);">
                Rekaman insiden untuk pengemudi <strong style="color: var(--p-ink);">{{ Auth::user()->full_name }}</strong>
            </p>
        </div>
        <a href="{{ route('driver.monitor') }}" class="ds-btn ds-btn-primary self-start sm:self-auto">
            <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24" stroke-width="2" aria-hidden="true">
                <path stroke-linecap="round" stroke-linejoin="round" d="M15 10l4.553-2.276A1 1 0 0121 8.618v6.764a1 1 0 01-1.447.894L15 14M5 18h8a2 2 0 002-2V8a2 2 0 00-2-2H5a2 2 0 00-2 2v8a2 2 0 002 2z"></path>
            </svg>
            <span>Buka Kamera Monitoring</span>
        </a>
    </div>

    <!-- Metric Strip (3-Column Hairline Grid) -->
    <section class="ds-card overflow-hidden grid grid-cols-1 sm:grid-cols-3 divide-y sm:divide-y-0 sm:divide-x" style="border-color: var(--p-line);" aria-label="Ringkasan insiden">
        <!-- 1. Total Kantuk -->
        <div class="p-5 sm:p-6">
            <div class="flex items-center justify-between">
                <span class="text-xs font-semibold uppercase tracking-wider" style="color: var(--p-muted);">Total Kantuk (EAR)</span>
                <span class="w-2.5 h-2.5 rounded-full bg-red-600" aria-hidden="true"></span>
            </div>
            <div class="mt-3 flex items-baseline gap-2">
                <span class="text-3xl sm:text-4xl font-bold font-heading tabular-nums tracking-tight" style="color: var(--p-ink);">{{ $total_kantuk ?? 0 }}</span>
                <span class="text-xs font-medium" style="color: var(--p-muted);">insiden</span>
            </div>
            <p class="text-xs mt-2" style="color: var(--p-muted);">Mata terpejam &gt; 1.2 detik</p>
        </div>

        <!-- 2. Total Distraksi -->
        <div class="p-5 sm:p-6">
            <div class="flex items-center justify-between">
                <span class="text-xs font-semibold uppercase tracking-wider" style="color: var(--p-muted);">Total Tidak Fokus</span>
                <span class="w-2.5 h-2.5 rounded-full bg-amber-500" aria-hidden="true"></span>
            </div>
            <div class="mt-3 flex items-baseline gap-2">
                <span class="text-3xl sm:text-4xl font-bold font-heading tabular-nums tracking-tight" style="color: var(--p-ink);">{{ $total_distraksi ?? 0 }}</span>
                <span class="text-xs font-medium" style="color: var(--p-muted);">insiden</span>
            </div>
            <p class="text-xs mt-2" style="color: var(--p-muted);">Menoleh / menunduk &gt; 2.5 detik</p>
        </div>

        <!-- 3. Total Menguap -->
        <div class="p-5 sm:p-6">
            <div class="flex items-center justify-between">
                <span class="text-xs font-semibold uppercase tracking-wider" style="color: var(--p-muted);">Total Menguap</span>
                <span class="w-2.5 h-2.5 rounded-full" style="background-color: var(--p-action);" aria-hidden="true"></span>
            </div>
            <div class="mt-3 flex items-baseline gap-2">
                <span class="text-3xl sm:text-4xl font-bold font-heading tabular-nums tracking-tight" style="color: var(--p-ink);">{{ $total_menguap ?? 0 }}</span>
                <span class="text-xs font-medium" style="color: var(--p-muted);">insiden</span>
            </div>
            <p class="text-xs mt-2" style="color: var(--p-muted);">Bukaan mulut terindikasi lelah</p>
        </div>
    </section>

    <!-- Tabel Riwayat Insiden -->
    <section class="ds-card overflow-hidden">
        <div class="px-5 sm:px-6 py-4 border-b flex items-center justify-between gap-4" style="border-color: var(--p-line); background-color: var(--p-bg);">
            <h2 class="text-base font-bold font-heading tracking-tight" style="color: var(--p-ink);">Daftar insiden tersimpan</h2>
            <span class="text-xs font-medium" style="color: var(--p-muted);">
                <strong class="tabular-nums" style="color: var(--p-ink);">{{ method_exists($alerts, 'total') ? $alerts->total() : count($alerts) }}</strong> rekaman
            </span>
        </div>

        <div class="overflow-x-auto">
            <table class="w-full text-left text-sm">
                <thead class="text-xs uppercase font-semibold border-b tracking-wider" style="border-color: var(--p-line); background-color: var(--p-bg); color: var(--p-muted);">
                    <tr>
                        <th class="px-5 py-3.5 whitespace-nowrap">Waktu Insiden</th>
                        <th class="px-5 py-3.5 whitespace-nowrap">Klasifikasi</th>
                        <th class="px-5 py-3.5 whitespace-nowrap">Tingkat</th>
                        <th class="px-5 py-3.5 text-center whitespace-nowrap">Durasi</th>
                        <th class="px-5 py-3.5">Keterangan</th>
                        <th class="px-5 py-3.5 text-center whitespace-nowrap">Bukti Foto</th>
                    </tr>
                </thead>
                <tbody class="divide-y" style="border-color: var(--p-line);">
                    @forelse($alerts as $item)
                    <tr class="hover:bg-slate-50/70 transition-colors">
                        <!-- Waktu Insiden -->
                        <td class="px-5 py-3.5 whitespace-nowrap tabular-nums text-xs" style="color: var(--p-muted);">
                            {{ \Carbon\Carbon::parse($item->timestamp)->format('d/m/Y H:i:s') }}
                        </td>

                        <!-- Klasifikasi Insiden -->
                        <td class="px-5 py-3.5 whitespace-nowrap">
                            @if($item->alert_type == 'kantuk')
                                <span class="inline-flex items-center gap-2 font-medium text-sm" style="color: var(--p-ink);">
                                    <span class="w-2 h-2 rounded-full bg-red-600 shrink-0"></span>
                                    <span>Mengantuk (EAR)</span>
                                </span>
                            @elseif($item->alert_type == 'tidak_fokus')
                                <span class="inline-flex items-center gap-2 font-medium text-sm" style="color: var(--p-ink);">
                                    <span class="w-2 h-2 rounded-full bg-amber-500 shrink-0"></span>
                                    <span>Tidak Fokus (Pose)</span>
                                </span>
                            @elseif($item->alert_type == 'menguap')
                                <span class="inline-flex items-center gap-2 font-medium text-sm" style="color: var(--p-ink);">
                                    <span class="w-2 h-2 rounded-full shrink-0" style="background-color: var(--p-action);"></span>
                                    <span>Menguap (MAR)</span>
                                </span>
                            @else
                                <span class="text-sm font-medium" style="color: var(--p-ink);">{{ $item->alert_type }}</span>
                            @endif
                        </td>

                        <!-- Tingkat Bahaya -->
                        <td class="px-5 py-3.5 whitespace-nowrap">
                            @if($item->severity == 'BAHAYA')
                                <span class="inline-block px-2.5 py-0.5 rounded-md text-xs font-bold bg-red-50 text-red-700 border border-red-200 tracking-wider">
                                    BAHAYA
                                </span>
                            @else
                                <span class="inline-block px-2.5 py-0.5 rounded-md text-xs font-bold bg-amber-50 text-amber-700 border border-amber-200 tracking-wider">
                                    {{ $item->severity }}
                                </span>
                            @endif
                        </td>

                        <!-- Estimasi Durasi -->
                        <td class="px-5 py-3.5 text-center text-xs tabular-nums whitespace-nowrap" style="color: var(--p-muted);">
                            {{ number_format($item->duration_seconds ?? 0, 1) }}s
                        </td>

                        <!-- Keterangan Insiden -->
                        <td class="px-5 py-3.5 max-w-xs truncate text-xs" style="color: var(--p-ink);" title="{{ $item->notes ?? '' }}">
                            {{ $item->clean_notes ?? ($item->notes ?? '-') }}
                        </td>

                        <!-- Bukti Foto -->
                        <td class="px-5 py-3.5 text-center whitespace-nowrap">
                            @if($item->snapshot_path)
                                <a href="{{ asset('snapshots/' . $item->snapshot_path) }}" target="_blank"
                                   class="ds-btn ds-btn-secondary ds-btn-sm !min-h-[34px] !px-3 !text-xs">
                                    <svg class="w-3.5 h-3.5" style="color: var(--p-muted);" fill="none" stroke="currentColor" viewBox="0 0 24 24" stroke-width="2" aria-hidden="true">
                                        <path stroke-linecap="round" stroke-linejoin="round" d="M3 9a2 2 0 012-2h.93a2 2 0 001.664-.89l.812-1.22A2 2 0 0110.07 4h3.86a2 2 0 011.664.89l.812 1.22A2 2 0 0018.07 7H19a2 2 0 012 2v9a2 2 0 01-2 2H5a2 2 0 01-2-2V9z"></path>
                                        <path stroke-linecap="round" stroke-linejoin="round" d="M15 13a3 3 0 11-6 0 3 3 0 016 0z"></path>
                                    </svg>
                                    <span>Lihat Foto</span>
                                </a>
                            @else
                                <span class="text-xs" style="color: var(--p-muted);">-</span>
                            @endif
                        </td>
                    </tr>
                    @empty
                    <tr>
                        <td colspan="6" class="py-14 text-center">
                            <div class="max-w-xs mx-auto space-y-2">
                                <svg class="w-9 h-9 mx-auto" style="color: var(--p-muted);" fill="none" stroke="currentColor" viewBox="0 0 24 24" stroke-width="1.5" aria-hidden="true">
                                    <path stroke-linecap="round" stroke-linejoin="round" d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z"></path>
                                </svg>
                                <p class="text-sm font-semibold" style="color: var(--p-ink);">Belum ada riwayat peringatan</p>
                                <p class="text-xs" style="color: var(--p-muted);">Pertahankan konsentrasi dan keselamatan berkendara Anda.</p>
                            </div>
                        </td>
                    </tr>
                    @endforelse
                </tbody>
            </table>
        </div>

        @if(method_exists($alerts, 'links'))
            <div class="px-5 sm:px-6 py-3.5 border-t" style="border-color: var(--p-line);">
                {{ $alerts->links() }}
            </div>
        @endif
    </section>
</div>
@endsection
