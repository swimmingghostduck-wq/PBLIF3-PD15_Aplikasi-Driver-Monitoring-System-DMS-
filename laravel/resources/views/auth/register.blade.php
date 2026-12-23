<!DOCTYPE html>
<html lang="id" data-radius="soft" data-buttons="solid" data-motion="on">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
    <meta name="theme-color" content="#eef0f3">
    <title>Pendaftaran Pengemudi — DriveSafe</title>
    <link rel="icon" type="image/svg+xml" href="{{ asset('logo.svg') }}">

    <!-- Google Fonts: Poppins (Heading) & Inter (Body) -->
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Poppins:wght@600;700;800&display=swap" rel="stylesheet">

    <!-- Theme & Accent Loader (runs before paint to prevent flash) -->
    <script>
    (function () {
        var KEY = 'dsTheme';
        var VALID_ACCENTS = { blue: 1, emerald: 1, teal: 1, rose: 1, orange: 1 };
        function read() {
            try { return JSON.parse(localStorage.getItem(KEY) || '{}'); }
            catch (e) { return {}; }
        }
        window.dsReadTheme = function () {
            var t = read();
            var accent = VALID_ACCENTS[t.accent] ? t.accent : 'blue';
            return { mode: t.mode || 'light', accent: accent };
        };
        window.dsApplyTheme = function (mode, accent) {
            var t = window.dsReadTheme();
            mode = mode || t.mode;
            accent = VALID_ACCENTS[accent] ? accent : t.accent;
            var dark = window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches;
            var resolved = mode === 'auto' ? (dark ? 'dark' : 'light') : mode;
            var h = document.documentElement;
            h.setAttribute('data-theme', resolved);
            h.setAttribute('data-accent', accent);
            var metaTheme = document.querySelector('meta[name="theme-color"]');
            if (metaTheme) metaTheme.setAttribute('content', resolved === 'dark' ? '#0b0c0e' : '#eef0f3');
        };
        window.dsApplyTheme();
    })();
    </script>

    <!-- Tailwind CSS CDN -->
    <script src="https://cdn.tailwindcss.com"></script>
    <script>
        tailwind.config = {
            theme: {
                extend: {
                    fontFamily: {
                        sans: ['Inter', 'ui-sans-serif', 'system-ui', 'sans-serif'],
                        heading: ['Poppins', 'Inter', 'ui-sans-serif', 'sans-serif']
                    },
                    colors: {
                        primary: '#1f2de6',
                        danger: '#dc2626',
                        warning: '#d97706',
                        success: '#059669'
                    }
                }
            }
        }
    </script>

    <style>
        :root {
            --p-bg: #eef0f3;
            --p-surface: #e2e5ea;
            --p-card: #ffffff;
            --p-ink: #0b0c0e;
            --p-muted: #5d6470;
            --p-line: rgba(11, 12, 14, 0.12);
            --p-action: #1f2de6;
            --p-action-hover: #1723bf;
            --p-action-ink: #ffffff;
            --p-action-soft: rgba(31, 45, 230, 0.08);
            --p-action-rgb: 31, 45, 230;

            --r-md: 12px;
            --r-lg: 18px;
            --r-btn: 10px;
            --ease: cubic-bezier(.2, .8, .2, 1);
            --ease-enter: cubic-bezier(.22, 1, .36, 1);
        }

        html[data-accent="emerald"] { --p-action: #059669; --p-action-hover: #047857; --p-action-soft: rgba(5, 150, 105, 0.09); --p-action-rgb: 5, 150, 105; }
        html[data-accent="teal"]    { --p-action: #0f766e; --p-action-hover: #115e59; --p-action-soft: rgba(15, 118, 110, 0.09); --p-action-rgb: 15, 118, 110; }
        html[data-accent="rose"]    { --p-action: #e11d48; --p-action-hover: #be123c; --p-action-soft: rgba(225, 29, 72, 0.09); --p-action-rgb: 225, 29, 72; }
        html[data-accent="orange"]  { --p-action: #ea580c; --p-action-hover: #c2410c; --p-action-soft: rgba(234, 88, 12, 0.09); --p-action-rgb: 234, 88, 12; }

        html[data-theme="dark"] {
            color-scheme: dark;
            --p-bg: #0b0c0e;
            --p-surface: #14161a;
            --p-card: #121418;
            --p-ink: #eef0f3;
            --p-muted: #8e94a0;
            --p-line: rgba(238, 240, 243, 0.13);
            --p-action-soft: rgba(var(--p-action-rgb), 0.16);
        }

        html[data-theme="dark"] .bg-red-50 { background-color: rgba(220, 38, 38, 0.15) !important; }
        html[data-theme="dark"] .text-red-800,
        html[data-theme="dark"] .text-red-700 { color: #fca5a5 !important; }
        html[data-theme="dark"] .border-red-200 { border-color: rgba(220, 38, 38, 0.35) !important; }

        * { box-sizing: border-box; }
        html, body { margin: 0; }
        body {
            background-color: var(--p-bg);
            color: var(--p-ink);
            font-family: 'Inter', ui-sans-serif, system-ui, sans-serif;
            -webkit-font-smoothing: antialiased;
        }
        h1, h2, h3, .font-heading {
            font-family: 'Poppins', 'Inter', ui-sans-serif, system-ui, sans-serif;
        }
        ::selection {
            background-color: var(--p-action);
            color: var(--p-action-ink);
        }

        .skip-link {
            position: fixed;
            left: -9999px;
            top: 12px;
            z-index: 100;
            padding: 10px 16px;
            border-radius: var(--r-btn);
            background: var(--p-ink);
            color: var(--p-card);
            font-size: 13px;
            font-weight: 600;
            text-decoration: none;
        }
        .skip-link:focus {
            left: 16px;
            outline: 2px solid var(--p-action);
            outline-offset: 2px;
        }

        a:focus-visible,
        button:focus-visible,
        input:focus-visible {
            outline: 2px solid var(--p-action);
            outline-offset: 2px;
        }

        .ds-card {
            background-color: var(--p-card);
            border: 1px solid var(--p-line);
            border-radius: var(--r-lg);
        }

        .ds-input {
            width: 100%;
            height: 44px;
            padding: 0 14px;
            border-radius: var(--r-btn);
            border: 1px solid var(--p-line);
            background-color: var(--p-card);
            color: var(--p-ink);
            font-size: 14px;
            transition: border-color 150ms var(--ease), box-shadow 150ms var(--ease);
        }
        .ds-input::placeholder {
            color: var(--p-muted);
            opacity: 0.78;
        }
        .ds-input:focus {
            outline: none;
            border-color: var(--p-action);
            box-shadow: 0 0 0 3px var(--p-action-soft);
        }
        .ds-input-error {
            border-color: #dc2626;
        }
        .ds-input-error:focus {
            border-color: #dc2626;
            box-shadow: 0 0 0 3px rgba(220, 38, 38, 0.14);
        }
        html[data-theme="dark"] .ds-input {
            background-color: var(--p-surface);
        }

        .ds-btn {
            display: inline-flex;
            align-items: center;
            justify-content: center;
            gap: 8px;
            min-height: 44px;
            padding: 0 20px;
            border-radius: var(--r-btn);
            font-size: 14px;
            font-weight: 600;
            line-height: 1;
            cursor: pointer;
            text-decoration: none;
            transition: background-color 150ms var(--ease), border-color 150ms var(--ease), color 150ms var(--ease), transform 150ms var(--ease);
            white-space: nowrap;
        }
        .ds-btn-sm {
            min-height: 40px;
            padding: 0 14px;
            font-size: 13px;
        }
        .ds-btn-primary {
            background-color: var(--p-action);
            color: var(--p-action-ink);
            border: 1px solid var(--p-action);
        }
        .ds-btn-secondary {
            background-color: var(--p-card);
            color: var(--p-ink);
            border: 1px solid var(--p-line);
        }
        @media (hover: hover) and (pointer: fine) {
            .ds-btn-primary:hover {
                background-color: var(--p-action-hover);
                border-color: var(--p-action-hover);
                transform: translateY(-1px);
            }
            .ds-btn-secondary:hover {
                background-color: var(--p-surface);
                border-color: var(--p-ink);
                transform: translateY(-1px);
            }
            .ds-cover-panel:hover .ds-cover-img {
                transform: scale(1.025);
            }
        }
        .ds-btn:active {
            transform: translateY(1px) scale(0.985);
            transition-duration: 90ms;
        }

        .ds-cover-img {
            transition: transform 500ms var(--ease);
        }

        @keyframes dsEnterUp {
            from { opacity: 0; transform: translateY(10px); }
            to { opacity: 1; transform: translateY(0); }
        }
        .ds-enter {
            animation: dsEnterUp 420ms var(--ease-enter) both;
        }
        @media (prefers-reduced-motion: reduce) {
            .ds-enter { animation: none !important; }
            .ds-btn, .ds-btn:hover, .ds-btn:active, .ds-cover-img { transition: none !important; transform: none !important; }
        }
    </style>
</head>
<body class="min-h-screen flex flex-col">
    <a class="skip-link" href="#main-content">Lewati ke formulir</a>

    <!-- Header Konsisten dengan Driver Layout -->
    <header class="sticky top-0 z-40 border-b" style="background-color: var(--p-card); border-color: var(--p-line);">
        <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between gap-4">
            <a href="/" class="flex items-center gap-2.5 no-underline shrink-0" aria-label="DriveSafe — Beranda">
                <img src="{{ asset('logo.svg') }}" alt="DriveSafe" class="w-8 h-8 shrink-0">
                <div class="leading-tight">
                    <span class="font-heading font-semibold text-[16px] tracking-tight block" style="color: var(--p-ink);">DriveSafe</span>
                    <span class="text-[11px] hidden sm:block" style="color: var(--p-muted);">Driver Monitoring</span>
                </div>
            </a>

            <a href="{{ route('login') }}" class="ds-btn ds-btn-secondary ds-btn-sm">
                Masuk
            </a>
        </div>
    </header>

    <!-- Konten Utama: Split Card Dua Kolom -->
    <main id="main-content" class="flex-grow flex items-center justify-center px-4 sm:px-6 py-8 sm:py-12">
        <div class="w-full max-w-[960px] ds-card overflow-hidden grid grid-cols-1 md:grid-cols-2 ds-enter">

            <!-- Kolom Kiri: Formulir Pendaftaran -->
            <div class="p-6 sm:p-8 lg:p-10 flex flex-col justify-between order-2 md:order-1">
                <div>
                    <div class="mb-5">
                        <h1 class="text-2xl sm:text-[1.65rem] font-bold font-heading tracking-tight" style="color: var(--p-ink);">
                            Daftar Akun Pengemudi
                        </h1>
                        <p class="text-sm mt-1.5 leading-relaxed" style="color: var(--p-muted);">
                            Lengkapi data diri Anda untuk mengaktifkan pemantauan keselamatan kabin.
                        </p>
                    </div>

                    <!-- Notifikasi Status / Error -->
                    @if (session('danger') || session('error'))
                    <div role="alert" class="mb-5 p-3.5 rounded-[12px] bg-red-50 border border-red-200 text-red-800 text-xs flex items-start justify-between gap-3">
                        <div class="flex items-start gap-2.5">
                            <svg class="w-4 h-4 shrink-0 mt-0.5" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2" aria-hidden="true">
                                <path stroke-linecap="round" stroke-linejoin="round" d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" />
                            </svg>
                            <div class="leading-relaxed">
                                <span class="font-semibold block">Pendaftaran Gagal</span>
                                <span>{{ session('danger') ?? session('error') }}</span>
                            </div>
                        </div>
                        <button type="button" onclick="this.closest('[role=alert]').remove()" class="opacity-70 hover:opacity-100 p-0.5 rounded cursor-pointer leading-none font-bold text-base" aria-label="Tutup pemberitahuan">&times;</button>
                    </div>
                    @endif

                    @if ($errors->any())
                    <div role="alert" class="mb-5 p-3.5 rounded-[12px] bg-red-50 border border-red-200 text-red-800 text-xs flex items-start justify-between gap-3">
                        <div class="flex items-start gap-2.5">
                            <svg class="w-4 h-4 shrink-0 mt-0.5" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2" aria-hidden="true">
                                <path stroke-linecap="round" stroke-linejoin="round" d="M12 8v4m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
                            </svg>
                            <div class="leading-relaxed">
                                <span class="font-semibold block mb-1">Periksa Formulir Pendaftaran:</span>
                                <ul class="list-disc list-inside space-y-0.5">
                                    @foreach ($errors->all() as $error)
                                        <li>{{ $error }}</li>
                                    @endforeach
                                </ul>
                            </div>
                        </div>
                        <button type="button" onclick="this.closest('[role=alert]').remove()" class="opacity-70 hover:opacity-100 p-0.5 rounded cursor-pointer leading-none font-bold text-base" aria-label="Tutup pemberitahuan">&times;</button>
                    </div>
                    @endif

                    <!-- Formulir Registrasi -->
                    <form method="POST" action="{{ route('register') }}" class="space-y-4">
                        @csrf

                        <div>
                            <label for="full_name" class="block text-[13px] font-medium mb-1.5" style="color: var(--p-ink);">
                                Nama Lengkap
                            </label>
                            <input type="text"
                                   id="full_name"
                                   name="full_name"
                                   value="{{ old('full_name') }}"
                                   autocomplete="name"
                                   required
                                   autofocus
                                   placeholder="Masukkan nama lengkap"
                                   class="ds-input {{ $errors->has('full_name') ? 'ds-input-error' : '' }}">
                        </div>

                        <div class="grid grid-cols-1 sm:grid-cols-2 gap-4">
                            <div>
                                <label for="username" class="block text-[13px] font-medium mb-1.5" style="color: var(--p-ink);">
                                    Username
                                </label>
                                <input type="text"
                                       id="username"
                                       name="username"
                                       value="{{ old('username') }}"
                                       autocomplete="username"
                                       required
                                       placeholder="Pilih username"
                                       class="ds-input {{ $errors->has('username') ? 'ds-input-error' : '' }}">
                            </div>

                            <div>
                                <label for="nim_nik" class="block text-[13px] font-medium mb-1.5" style="color: var(--p-ink);">
                                    NIK <span class="font-normal" style="color: var(--p-muted);">(opsional)</span>
                                </label>
                                <input type="text"
                                       id="nim_nik"
                                       name="nim_nik"
                                       value="{{ old('nim_nik') }}"
                                       inputmode="numeric"
                                       placeholder="16 digit NIK"
                                       class="ds-input {{ $errors->has('nim_nik') ? 'ds-input-error' : '' }}">
                            </div>
                        </div>

                        <div class="grid grid-cols-1 sm:grid-cols-2 gap-4">
                            <div>
                                <label for="password" class="block text-[13px] font-medium mb-1.5" style="color: var(--p-ink);">
                                    Kata Sandi
                                </label>
                                <div class="relative">
                                    <input type="password"
                                           id="password"
                                           name="password"
                                           autocomplete="new-password"
                                           required
                                           placeholder="Min. 6 karakter"
                                           class="ds-input pr-11 {{ $errors->has('password') ? 'ds-input-error' : '' }}">
                                    <button type="button"
                                            onclick="togglePasswordVisibility('password', this)"
                                            class="absolute right-1.5 top-1/2 -translate-y-1/2 w-9 h-9 flex items-center justify-center rounded-lg transition cursor-pointer"
                                            style="color: var(--p-muted);"
                                            aria-label="Tampilkan atau sembunyikan kata sandi">
                                        <svg class="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2" aria-hidden="true">
                                            <path stroke-linecap="round" stroke-linejoin="round" d="M15 12a3 3 0 11-6 0 3 3 0 016 0z" />
                                            <path stroke-linecap="round" stroke-linejoin="round" d="M2.458 12C3.732 7.943 7.523 5 12 5c4.478 0 8.268 2.943 9.542 7-1.274 4.057-5.064 7-9.542 7-4.477 0-8.268-2.943-9.542-7z" />
                                        </svg>
                                    </button>
                                </div>
                            </div>

                            <div>
                                <label for="password_confirmation" class="block text-[13px] font-medium mb-1.5" style="color: var(--p-ink);">
                                    Konfirmasi Sandi
                                </label>
                                <div class="relative">
                                    <input type="password"
                                           id="password_confirmation"
                                           name="password_confirmation"
                                           autocomplete="new-password"
                                           required
                                           placeholder="Ulangi kata sandi"
                                           class="ds-input pr-11 {{ $errors->has('password_confirmation') ? 'ds-input-error' : '' }}">
                                    <button type="button"
                                            onclick="togglePasswordVisibility('password_confirmation', this)"
                                            class="absolute right-1.5 top-1/2 -translate-y-1/2 w-9 h-9 flex items-center justify-center rounded-lg transition cursor-pointer"
                                            style="color: var(--p-muted);"
                                            aria-label="Tampilkan atau sembunyikan konfirmasi kata sandi">
                                        <svg class="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2" aria-hidden="true">
                                            <path stroke-linecap="round" stroke-linejoin="round" d="M15 12a3 3 0 11-6 0 3 3 0 016 0z" />
                                            <path stroke-linecap="round" stroke-linejoin="round" d="M2.458 12C3.732 7.943 7.523 5 12 5c4.478 0 8.268 2.943 9.542 7-1.274 4.057-5.064 7-9.542 7-4.477 0-8.268-2.943-9.542-7z" />
                                        </svg>
                                    </button>
                                </div>
                            </div>
                        </div>

                        <button type="submit" class="ds-btn ds-btn-primary w-full mt-2">
                            <span>Daftar Akun Pengemudi</span>
                            <svg class="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2" aria-hidden="true">
                                <path stroke-linecap="round" stroke-linejoin="round" d="M14 5l7 7m0 0l-7 7m7-7H3" />
                            </svg>
                        </button>
                    </form>
                </div>

                <!-- Tautan Masuk -->
                <div class="mt-6 pt-5 border-t text-center" style="border-color: var(--p-line);">
                    <p class="text-[13px]" style="color: var(--p-muted);">
                        Sudah memiliki akun pengemudi?
                        <a href="{{ route('login') }}" class="font-semibold hover:underline underline-offset-4" style="color: var(--p-action);">
                            Masuk di sini
                        </a>
                    </p>
                </div>
            </div>

            <!-- Kolom Kanan: Ilustrasi Kartun Mengemudi & Ringkasan Fitur -->
            <div class="ds-cover-panel relative h-56 sm:h-64 md:h-auto md:min-h-[560px] w-full bg-slate-900 overflow-hidden order-1 md:order-2 flex flex-col justify-between p-6 sm:p-8 select-none">
                <img src="{{ asset('images/register-cover.svg') }}"
                     alt="Ilustrasi pengemudi bersama kendaraan operasional"
                     class="ds-cover-img absolute inset-0 w-full h-full object-cover object-center">

                <!-- Scrim Bawah untuk Kontras Teks -->
                <div class="absolute inset-0 bg-gradient-to-t from-slate-950/95 via-slate-950/45 to-slate-950/15"></div>

                <!-- Status Ringkas di Sudut Atas -->
                <div class="relative z-10 flex items-center justify-between">
                    <span class="inline-flex items-center gap-2 px-3 py-1.5 rounded-full bg-slate-950/65 backdrop-blur-sm border border-white/15 text-xs font-medium text-white">
                        <span class="w-2 h-2 rounded-full bg-emerald-400 animate-pulse" aria-hidden="true"></span>
                        Siap Terhubung ke Kamera Kabin
                    </span>
                </div>

                <!-- Konten Teks & Manfaat Inti di Area Bawah -->
                <div class="relative z-10 text-white">
                    <h2 class="text-lg sm:text-2xl font-bold font-heading leading-snug tracking-tight text-white">
                        Perjalanan Terlindungi, Fokus Terjaga
                    </h2>
                    <p class="hidden sm:block text-xs sm:text-sm text-slate-200 mt-2 leading-relaxed">
                        Pantau kondisi kewaspadaan saat berkendara dan simpan riwayat peringatan secara otomatis.
                    </p>

                    <div class="hidden md:grid grid-cols-3 gap-2.5 mt-5 pt-4 border-t border-white/15">
                        <div class="rounded-[10px] bg-white/10 backdrop-blur-sm border border-white/10 px-3 py-2">
                            <span class="text-[11px] text-slate-200 block">Kamera</span>
                            <span class="text-xs font-semibold text-white">Webcam Standar</span>
                        </div>
                        <div class="rounded-[10px] bg-white/10 backdrop-blur-sm border border-white/10 px-3 py-2">
                            <span class="text-[11px] text-slate-200 block">Alarm</span>
                            <span class="text-xs font-semibold text-white">Audio &amp; Visual</span>
                        </div>
                        <div class="rounded-[10px] bg-white/10 backdrop-blur-sm border border-white/10 px-3 py-2">
                            <span class="text-[11px] text-slate-200 block">Riwayat</span>
                            <span class="text-xs font-semibold text-white">Tersimpan Rapi</span>
                        </div>
                    </div>
                </div>
            </div>

        </div>
    </main>

    <!-- Footer Konsisten dengan Driver Layout -->
    <footer class="border-t py-5 mt-auto" style="background-color: var(--p-card); border-color: var(--p-line);">
        <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 flex flex-col sm:flex-row items-center justify-between gap-2 text-[13px]" style="color: var(--p-muted);">
            <span>&copy; 2026 Tim PBL IF3-PD15 &mdash; Politeknik Negeri Batam</span>
            <span class="text-[12px]">DriveSafe Driver Monitoring System</span>
        </div>
    </footer>

    <script>
        function togglePasswordVisibility(fieldId, btn) {
            var field = document.getElementById(fieldId);
            if (!field) return;
            if (field.type === 'password') {
                field.type = 'text';
                btn.style.color = 'var(--p-action)';
                btn.innerHTML = '<svg class="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2" aria-hidden="true"><path stroke-linecap="round" stroke-linejoin="round" d="M13.875 18.825A10.05 10.05 0 0112 19c-4.478 0-8.268-2.943-9.543-7a9.97 9.97 0 011.563-3.029m5.858.908a3 3 0 114.243 4.243M9.878 9.878l4.242 4.242M9.88 9.88l-3.29-3.29m7.532 7.532l3.29 3.29M3 3l18 18" /></svg>';
            } else {
                field.type = 'password';
                btn.style.color = 'var(--p-muted)';
                btn.innerHTML = '<svg class="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2" aria-hidden="true"><path stroke-linecap="round" stroke-linejoin="round" d="M15 12a3 3 0 11-6 0 3 3 0 016 0z" /><path stroke-linecap="round" stroke-linejoin="round" d="M2.458 12C3.732 7.943 7.523 5 12 5c4.478 0 8.268 2.943 9.542 7-1.274 4.057-5.064 7-9.542 7-4.477 0-8.268-2.943-9.542-7z" /></svg>';
            }
        }
    </script>
</body>
</html>
